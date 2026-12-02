//! What Claude Code leaves in `~/.claude`: the running sessions, their
//! subagents, how full each context window is, and the plan's quotas.

use std::collections::HashMap;
use std::fs::{self, File};
use std::io::{Read, Seek, SeekFrom};
use std::path::{Path, PathBuf};
use std::time::{Duration, SystemTime, UNIX_EPOCH};

use serde_json::Value;

/// A subagent whose transcript has not grown for this long counts as gone.
/// shortcut: older Claude versions never mark a subagent finished, so this
/// is the only end signal for them; a subagent blocked longer on one command
/// (a transcript gets no writes during a tool call) drops out.
const AGENT_QUIET: Duration = Duration::from_secs(2 * 3600);
/// Bytes read from the end of a transcript to find its last assistant turn.
const TAIL: u64 = 1 << 20;
/// The window of a model requested with the `[1m]` suffix.
const ONE_MILLION: u64 = 1_000_000;

/// What `~/.claude/sessions/<pid>.json` says about a running session.
pub struct Session {
    pub id: String,
    pub name: String,
    pub cwd: String,
    pub status: String,
    pub entrypoint: String,
    /// Its transcript, `projects/<project>/<id>.jsonl`, once its project folder is found.
    pub transcript: Option<PathBuf>,
    /// When `status` last changed.
    pub since: SystemTime,
    pub ctx: Option<Context>,
}

/// A subagent still running inside a session's process.
pub struct Agent {
    /// Its transcript's file name, `agent-<hex>`: the same from one sample to the next.
    pub id: String,
    /// Its transcript, `agent-<hex>.jsonl`.
    pub path: PathBuf,
    /// When its transcript was created, in Unix seconds, as a process's start.
    pub started: u64,
    pub kind: String,
    pub description: String,
    pub last_write: SystemTime,
    pub ctx: Option<Context>,
}

/// How full a context window is after the last assistant turn.
pub struct Context {
    /// The model as requested, `[1m]` suffix included.
    pub model: String,
    pub tokens: u64,
    /// The window, once a status line has shown it.
    pub window: Option<u64>,
}

impl Context {
    pub fn percent(&self) -> Option<f32> {
        self.window.map(|w| self.tokens as f32 * 100.0 / w.max(1) as f32)
    }
}

/// One rate-limit window of the plan.
#[derive(Clone)]
pub struct Quota {
    pub label: String,
    pub used: f32,
    pub resets: Option<SystemTime>,
}

#[derive(Default)]
pub struct Claude {
    dir: PathBuf,
    /// The `projects/<project>` folder of each session id seen.
    project_of: HashMap<String, PathBuf>,
    /// Context window size by session id, then by model, from the last status
    /// line seen for each: the same model can run with two window sizes.
    session_windows: HashMap<String, u64>,
    model_windows: HashMap<String, u64>,
    /// The last quotas a status line carried, and when it was drawn.
    quotas: (Vec<Quota>, Option<SystemTime>),
    /// Last context read from each transcript, by its length then.
    tails: HashMap<PathBuf, (u64, Option<(String, u64)>)>,
}

impl Claude {
    pub fn new(dir: PathBuf) -> Self {
        Claude { dir, ..Default::default() }
    }

    /// The quotas of the last status line that carried them, and when it was
    /// drawn, from claude-hud's copy of its input; learns that session's
    /// window size on the way. A status line without quotas, or a failed
    /// read, keeps the previous ones.
    pub fn quotas(&mut self) -> (Vec<Quota>, Option<SystemTime>) {
        if let Some(v) = read_json(&self.dir.join("plugins/claude-hud/heartbeat.json")) {
            let stdin = &v["stdin"];
            if let Some(size) = stdin["context_window"]["context_window_size"].as_u64() {
                if let Some(session) = stdin["session_id"].as_str() {
                    self.session_windows.insert(session.to_string(), size);
                }
                if let Some(model) = stdin["model"]["id"].as_str() {
                    self.model_windows.insert(model.to_string(), size);
                }
            }
            let quotas = parse_quotas(stdin);
            if !quotas.is_empty() {
                self.quotas = (quotas, v["at"].as_u64().and_then(|ms| epoch(Duration::from_millis(ms))));
            }
        }
        self.quotas.clone()
    }

    /// The session files that `is_live` accepts, given their PID and their
    /// process's start in Unix seconds; a file left by a dead session, or
    /// caught mid-write, is skipped.
    pub fn sessions(&mut self, is_live: impl Fn(u32, Option<u64>) -> bool) -> HashMap<u32, Session> {
        let text = |v: &Value, k: &str| v[k].as_str().unwrap_or("").to_string();
        // procStart is a Windows FILETIME: 100 ns steps since 1601
        let start = |v: &Value| {
            let ft: u64 = v["procStart"].as_str()?.parse().ok()?;
            (ft / 10_000_000).checked_sub(11_644_473_600)
        };
        let found: Vec<(u32, Value)> = fs::read_dir(self.dir.join("sessions"))
            .into_iter()
            .flatten()
            .flatten()
            .map(|e| e.path())
            .filter(|p| p.extension().is_some_and(|x| x == "json"))
            // the file is <pid>.json: skip dead PIDs before reading
            .filter(|p| {
                let pid = p.file_stem().and_then(|s| s.to_str()?.parse().ok());
                pid.is_some_and(|pid| is_live(pid, None))
            })
            .filter_map(|p| read_json(&p))
            .filter_map(|v| Some((u32::try_from(v["pid"].as_u64()?).ok()?, v)))
            .filter(|(pid, v)| is_live(*pid, start(v)))
            .collect();
        found
            .into_iter()
            .map(|(pid, v)| {
                let id = text(&v, "sessionId");
                let transcript = self.project(&id).map(|p| p.join(format!("{id}.jsonl")));
                let ctx = transcript.as_ref().and_then(|t| self.context(t, Some(&id)));
                let ms = ["statusUpdatedAt", "updatedAt", "startedAt"].iter().find_map(|k| v[k].as_u64());
                let session = Session {
                    name: text(&v, "name"),
                    cwd: text(&v, "cwd"),
                    status: text(&v, "status"),
                    entrypoint: text(&v, "entrypoint"),
                    transcript,
                    since: ms.and_then(|ms| epoch(Duration::from_millis(ms))).unwrap_or(UNIX_EPOCH),
                    ctx,
                    id,
                };
                (pid, session)
            })
            .collect()
    }

    /// Subagents of a session not marked finished, whose transcript grew
    /// within `AGENT_QUIET`: `projects/<project>/<session>/subagents/`.
    pub fn agents(&mut self, session: &str) -> Vec<Agent> {
        let Some(dir) = self.project(session).map(|p| p.join(session).join("subagents")) else {
            return Vec::new();
        };
        let now = SystemTime::now();
        let mut logs: Vec<(PathBuf, SystemTime, SystemTime)> = fs::read_dir(dir)
            .into_iter()
            .flatten()
            .flatten()
            .map(|e| e.path())
            .filter(|p| p.extension().is_some_and(|x| x == "jsonl"))
            .filter_map(|p| {
                let m = fs::metadata(&p).ok()?;
                let modified = m.modified().ok()?;
                Some((p, modified, m.created().unwrap_or(modified)))
            })
            .filter(|(_, t, _)| now.duration_since(*t).unwrap_or_default() <= AGENT_QUIET)
            .collect();
        // a stable order; the graph orders the boxes by `started`
        logs.sort();
        logs.into_iter()
            .filter_map(|(log, last_write, created)| {
                let meta = read_json(&log.with_extension("meta.json"))?;
                (meta["finished"] != Value::Bool(true)).then(|| Agent {
                    id: log.file_stem().unwrap_or_default().to_string_lossy().into_owned(),
                    path: log.clone(),
                    started: created.duration_since(SystemTime::UNIX_EPOCH).map_or(0, |d| d.as_secs()),
                    kind: meta["agentType"].as_str().unwrap_or("agent").to_string(),
                    description: meta["description"].as_str().unwrap_or("").to_string(),
                    last_write,
                    ctx: self.context(&log, None),
                })
            })
            .collect()
    }

    /// The `projects/<project>` folder holding a session's transcript.
    fn project(&mut self, session: &str) -> Option<PathBuf> {
        if session.is_empty() {
            return None;
        }
        if !self.project_of.contains_key(session) {
            let file = format!("{session}.jsonl");
            let found = fs::read_dir(self.dir.join("projects"))
                .ok()?
                .flatten()
                .map(|e| e.path())
                .find(|p| p.join(&file).is_file())?;
            self.project_of.insert(session.to_string(), found);
        }
        self.project_of.get(session).cloned()
    }

    /// Context after a transcript's last assistant turn, read again only once
    /// the file has grown. `session` names the session whose main transcript
    /// this is; None for a subagent's.
    fn context(&mut self, log: &Path, session: Option<&str>) -> Option<Context> {
        let len = fs::metadata(log).ok()?.len();
        let cached = self.tails.get(log).filter(|(l, _)| *l == len).map(|(_, c)| c.clone());
        let last = match cached {
            Some(c) => c,
            None => {
                let c = last_turn(log, len, session.is_some());
                self.tails.insert(log.to_path_buf(), (len, c.clone()));
                c
            }
        };
        let (model, tokens) = last?;
        let window = session
            .and_then(|s| self.session_windows.get(s).copied())
            .or_else(|| model.ends_with("[1m]").then_some(ONE_MILLION))
            .or_else(|| self.model_windows.get(&model).copied());
        Some(Context { model, tokens, window })
    }
}

/// The last assistant turn within the transcript's final `TAIL` bytes; after
/// a `/compact`, with the tokens the compaction left.
fn last_turn(log: &Path, len: u64, b_main_chain: bool) -> Option<(String, u64)> {
    let mut f = File::open(log).ok()?;
    f.seek(SeekFrom::Start(len.saturating_sub(TAIL))).ok()?;
    let mut buf = Vec::new();
    f.read_to_end(&mut buf).ok()?;
    let mut compacted = None;
    for line in String::from_utf8_lossy(&buf).lines().rev() {
        if compacted.is_none() {
            compacted = parse_compaction(line);
        }
        if let Some((model, tokens)) = parse_turn(line, b_main_chain) {
            return Some((model, compacted.unwrap_or(tokens)));
        }
    }
    None
}

/// Model and context tokens of an assistant transcript line: what it was sent
/// (input, cache writes and cache reads), and the model as requested. The
/// main transcript skips the sidechain lines of subagents; a subagent's own
/// transcript is all sidechain. A line with no tokens (an API error, an
/// interrupt) is not a turn.
pub fn parse_turn(line: &str, b_main_chain: bool) -> Option<(String, u64)> {
    if !line.contains("\"usage\"") {
        return None;
    }
    let v: Value = serde_json::from_str(line).ok()?;
    if v["type"] != "assistant" || (b_main_chain && v["isSidechain"] == Value::Bool(true)) {
        return None;
    }
    let u = &v["message"]["usage"];
    let keys = ["input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"];
    let tokens: u64 = keys.iter().map(|k| u[k].as_u64().unwrap_or(0)).sum();
    let model = v["requestedModel"].as_str().or(v["message"]["model"].as_str())?;
    (tokens > 0).then(|| (model.to_string(), tokens))
}

/// Tokens left in context by a `/compact`, from its boundary line.
fn parse_compaction(line: &str) -> Option<u64> {
    if !line.contains("compact_boundary") {
        return None;
    }
    // parsed, not matched: a user message can hold the word
    let v: Value = serde_json::from_str(line).ok()?;
    if v["subtype"] != "compact_boundary" {
        return None;
    }
    v["compactMetadata"]["postTokens"].as_u64()
}

/// Every window of the status line's `rate_limits`, so a new one (a
/// per-model weekly quota) shows up without a change here.
pub fn parse_quotas(stdin: &Value) -> Vec<Quota> {
    let Some(limits) = stdin["rate_limits"].as_object() else {
        return Vec::new();
    };
    limits
        .iter()
        .filter_map(|(key, w)| {
            let label = match key.as_str() {
                "five_hour" => "Session (5 h)".to_string(),
                "seven_day" => "Weekly (7 d)".to_string(),
                other => other.replace('_', " "),
            };
            Some(Quota {
                label,
                used: w["used_percentage"].as_f64()? as f32,
                resets: w["resets_at"].as_u64().and_then(|s| epoch(Duration::from_secs(s))),
            })
        })
        .collect()
}

fn read_json(path: &Path) -> Option<Value> {
    serde_json::from_slice(&fs::read(path).ok()?).ok()
}

/// A time read from a file; None past what `SystemTime` holds, which a plain
/// `UNIX_EPOCH +` would turn into a panic of the sampler.
fn epoch(since: Duration) -> Option<SystemTime> {
    UNIX_EPOCH.checked_add(since)
}

#[cfg(test)]
mod tests {
    use super::*;

    const TURN: &str = r#"{"type":"assistant","isSidechain":true,"message":{"model":"m","usage":{"input_tokens":2,"cache_creation_input_tokens":40,"cache_read_input_tokens":900,"output_tokens":7}}}"#;

    #[test]
    fn a_turn_counts_input_and_both_cache_figures() {
        assert_eq!(parse_turn(TURN, false), Some(("m".to_string(), 942)));
        assert_eq!(parse_turn(TURN, true), None, "a sidechain line is not the main context");
        assert_eq!(parse_turn(r#"{"type":"user","message":{"usage":{}}}"#, false), None);
    }

    #[test]
    fn a_turn_names_the_requested_model_and_skips_empty_turns() {
        let one_m = r#"{"type":"assistant","requestedModel":"m[1m]","message":{"model":"m","usage":{"input_tokens":5}}}"#;
        assert_eq!(parse_turn(one_m, true), Some(("m[1m]".to_string(), 5)));
        let error = r#"{"type":"assistant","message":{"model":"<synthetic>","usage":{"input_tokens":0}}}"#;
        assert_eq!(parse_turn(error, true), None);
    }

    #[test]
    fn a_compaction_gives_the_tokens_it_left() {
        let boundary = r#"{"type":"system","subtype":"compact_boundary","compactMetadata":{"preTokens":196166,"postTokens":21568}}"#;
        assert_eq!(parse_compaction(boundary), Some(21568));
        assert_eq!(parse_compaction(r#"{"type":"user","message":"what is compact_boundary?"}"#), None);
    }

    #[test]
    fn quotas_keep_every_window_with_a_figure() {
        let stdin: Value = serde_json::from_str(
            r#"{"rate_limits":{"five_hour":{"used_percentage":37,"resets_at":1796131200},
                "seven_day":{"used_percentage":28},"seven_day_fable":{"used_percentage":5.5},
                "broken":{}}}"#,
        )
        .unwrap();
        let q = parse_quotas(&stdin);
        let labels: Vec<_> = q.iter().map(|q| (q.label.as_str(), q.used)).collect();
        assert_eq!(labels, [("Session (5 h)", 37.0), ("Weekly (7 d)", 28.0), ("seven day fable", 5.5)]);
        assert_eq!(q[0].resets, Some(UNIX_EPOCH + Duration::from_secs(1796131200)));
    }
}
