//! What Claude Code leaves in `~/.claude`: the running sessions, their
//! subagents, how full each context window is, and the plan's quotas.

use std::collections::HashMap;
use std::fmt;
use std::fs::{self, File};
use std::io::{Read, Seek, SeekFrom};
use std::path::{Path, PathBuf};
use std::time::{Duration, SystemTime, UNIX_EPOCH};

use serde_json::Value;

use crate::art;
use crate::lines::{self, Call, Tail};
use crate::tasks::{Reader, Tasks};

/// A subagent whose transcript has not grown for this long counts as gone.
/// shortcut: older Claude versions never mark a subagent finished, so this
/// is the only end signal for them; a subagent blocked longer on one command
/// (a transcript gets no writes during a tool call) drops out.
const AGENT_QUIET: Duration = Duration::from_secs(2 * 3600);
/// How long an interrupted subagent stays in the graph after its interruption.
pub const INTERRUPTED_KEEP: Duration = Duration::from_secs(120);
/// Bytes read from the end of a subagent's transcript for its last line.
const LAST_LINE: u64 = 4096;
/// Bytes read from the end of a transcript to find its last assistant turn.
const TAIL: u64 = 1 << 20;
/// How long a session stays busy with no turn started before it counts as
/// compacting: a prompt writes its line at once, a `/compact` only once done.
const COMPACT_AFTER: Duration = Duration::from_secs(3);
/// A session file's `waitingFor` while Claude's question dialog is up; other
/// dialogs say it too: an MCP server's form, a choice before a cloud session.
const WAITING_QUESTION: &str = "input needed";
/// The window of a model requested with the `[1m]` suffix.
const ONE_MILLION: u64 = 1_000_000;

/// What started the compaction a session runs.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Compaction {
    /// The user, with `/compact`.
    Manual,
    /// Claude Code itself: mid-turn, or idle for long (its `idleCompaction` setting).
    Auto,
}

/// What a session is doing.
#[derive(Clone, Debug, PartialEq)]
pub enum Status {
    Idle,
    /// No turn runs, but a command left in the background does: its end will start one.
    Shell,
    /// A turn runs.
    Busy,
    /// Its context is being compacted, which its file calls busy too.
    Compacting(Compaction),
    /// It waits on Claude's question dialog, or on one its file calls the same (`WAITING_QUESTION`).
    Question,
    /// It waits on another dialog: what its file says of it, "permission prompt", "dialog open"…
    Waiting(String),
    /// What its file says instead, which this version of cagentmon does not know; empty for nothing.
    Unknown(String),
}

impl Status {
    /// What a session file says alone: a compaction reads as busy.
    fn read(file: &Value) -> Self {
        match file["status"].as_str().unwrap_or("") {
            "idle" => Status::Idle,
            "shell" => Status::Shell,
            "busy" => Status::Busy,
            "waiting" => match file["waitingFor"].as_str().unwrap_or("") {
                WAITING_QUESTION => Status::Question,
                other => Status::Waiting(other.into()),
            },
            other => Status::Unknown(other.into()),
        }
    }

    /// Whether a message typed at the session's prompt now lands there, idle
    /// or busy (a turn or a compaction running: Claude Code holds the message
    /// until it can take it), or why not: a dialog that would take its keys,
    /// an unknown status.
    pub fn takes_messages(&self) -> Result<(), &'static str> {
        match self {
            Status::Idle | Status::Shell | Status::Busy | Status::Compacting(_) => Ok(()),
            // the typed Enter would answer it: approve a permission, pick an option
            Status::Question | Status::Waiting(_) => Err("the session waits on a dialog in its terminal"),
            Status::Unknown(_) => Err("the session's status is unknown"),
        }
    }

    /// Whether text typed at the session's prompt now lands there while it is
    /// idle (no turn, no compaction), or why not.
    pub fn takes_typing(&self) -> Result<(), &'static str> {
        match self {
            Status::Idle | Status::Shell => Ok(()),
            // the typed Enter would answer its question
            Status::Question | Status::Waiting(_) => Err("the session waits for an answer in its terminal"),
            Status::Compacting(_) => Err("the session is compacting"),
            Status::Busy | Status::Unknown(_) => Err("the session is busy: available once it is idle"),
        }
    }

    /// Whether keys typed into the session's terminal now answer its question, or why not.
    pub fn takes_answers(&self) -> Result<(), &'static str> {
        if *self == Status::Question { Ok(()) } else { Err("the session no longer waits on its question") }
    }
}

impl fmt::Display for Status {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        f.write_str(match self {
            Status::Idle => "idle",
            Status::Shell => "awaiting a shell",
            Status::Busy => "busy",
            Status::Compacting(_) => "compacting",
            Status::Question | Status::Waiting(_) => "waiting",
            Status::Unknown(status) => status,
        })
    }
}

/// What `~/.claude/sessions/<pid>.json` says about a running session.
pub struct Session {
    pub id: String,
    pub name: String,
    pub cwd: String,
    /// From its file, with the compaction its spinner says, or one inferred:
    /// busy for `COMPACT_AFTER`, since after its transcript's last line, which
    /// ends where no turn runs.
    /// shortcut: Claude Code records no compaction in progress: with no terminal
    /// to read, one mid-turn goes unseen, so does any in a VS Code session with
    /// no Stop hook, and a long `!` shell command or prompt hook may count;
    /// read a session file field instead if one comes.
    pub status: Status,
    pub entrypoint: String,
    /// "interactive" for a session at its prompt; "bg", "daemon" or
    /// "daemon-worker" for one nobody types into; empty in older versions.
    pub kind: String,
    /// The Claude Code version it runs.
    pub version: String,
    /// Its transcript, `projects/<project>/<id>.jsonl`, once its project folder is found.
    pub transcript: Option<PathBuf>,
    /// When its file's status last changed.
    pub since: SystemTime,
    pub ctx: Option<Context>,
    /// The verb of its spinner, "Caramelizing", one of `STATUSES` or a todo's words, read off its
    /// terminal while busy: no file records it.
    pub verb: Option<String>,
    /// That verb or, without a spinner, the last one it showed, or the `past_verb` of one awaiting a shell;
    /// never one of `STATUSES` or a todo.
    pub last_verb: Option<String>,
    /// What its spinner says Claude is at beside the verb, one of `STATES`.
    pub state: Option<&'static str>,
    /// Its last tool call, since its last prompt.
    pub call: Option<Call>,
    /// What it runs and ran in the background.
    pub tasks: Tasks,
}

impl Session {
    /// Whether it has a prompt in a terminal to type into, idle or not, or why not.
    pub fn has_prompt(&self) -> Result<(), &'static str> {
        // the VS Code extension talks to its claude.exe through pipes: no console to type into
        if self.entrypoint != "cli" {
            return Err("only a session started in a terminal takes typed input");
        }
        if !matches!(self.kind.as_str(), "interactive" | "") {
            return Err("a background session has no prompt to type into");
        }
        Ok(())
    }

    /// Whether it has a prompt in a terminal, and its status lets a message go there now, or why not.
    pub fn takes_messages(&self) -> Result<(), &'static str> {
        self.has_prompt()?;
        self.status.takes_messages()
    }

    /// Whether it has a prompt in a terminal, and is idle there, or why not.
    pub fn takes_typing(&self) -> Result<(), &'static str> {
        self.has_prompt()?;
        self.status.takes_typing()
    }

    /// What its illustration is named after: its spinner's verb, or `/compact`
    /// while that runs, where the spinner says the same as for an automatic one.
    pub fn art(&self) -> Option<&str> {
        let verb = self.verb.as_deref()?;
        let b_manual = verb == COMPACTING && self.status == Status::Compacting(Compaction::Manual);
        Some(if b_manual { "/compact" } else { verb })
    }

    /// What its spinner says, as text: "Caramelizing… still thinking".
    pub fn spinner_text(&self) -> Option<String> {
        // "thought for" goes without its time, which is not kept
        let state = self.state.map_or(String::new(), |s| format!(" {}", s.trim_end_matches(" for")));
        Some(format!("{}…{state}", self.verb.as_ref()?))
    }
}

/// What started the compaction the spinner shows on a terminal's `lines`: the
/// user when what stands right above it, a prompt (`❯`), a message (`●`) or an
/// output (`⎿`), is the `/compact` typed.
fn compaction(lines: &[String]) -> Compaction {
    let spinner = lines.iter().rposition(|l| l.contains(COMPACTING)).unwrap_or(0);
    let above = lines[..spinner].iter().rev().map(|l| l.trim_start()).find(|l| l.starts_with(['❯', '●', '⎿']));
    if above.is_some_and(|l| l.starts_with("❯ /compact")) { Compaction::Manual } else { Compaction::Auto }
}

/// What Claude Code's spinner line starts with in place of a verb while the API does not answer,
/// as in `✻ Waiting for API response · will retry in 9s`, and while it compacts.
const STATUSES: [&str; 2] = ["Waiting for API response", COMPACTING];
const COMPACTING: &str = "Compacting conversation";
/// The marks the spinner turns through.
const MARKS: &str = "·✢✳*✶✻✽";
/// What the end of the spinner's parentheses can say Claude is at, before an effort or a time, as in
/// `(1m 8s · ↓ 4.7k tokens · still thinking with xhigh effort)`; last, the one others start with.
pub const STATES: [&str; 9] = [
    "still thinking",
    "thinking more",
    "thinking some more",
    "deep in thought",
    "thought for",
    "picking the thought back up",
    "running tool for",
    "ran tool for",
    "thinking",
];

/// The verb of Claude Code's spinner on a terminal's `lines`, as in
/// `✽ Caramelizing… (1m 57s · ↓ 12.1k tokens)`: the lowest line of a mark,
/// a space, one capitalized word and an ellipsis ending it or before " (".
/// One of `STATUSES` may take the verb's place, or several words: a todo in
/// progress, or a status not known yet. All are returned as a verb.
pub fn spinner_verb(lines: &[String]) -> Option<String> {
    spinner(lines).map(|(verb, _)| verb.to_owned())
}

/// What the spinner on a terminal's `lines` says Claude is at beside its verb.
fn spinner_state(lines: &[String]) -> Option<&'static str> {
    let (_, after) = spinner(lines)?;
    after.split(['(', '·']).find_map(|part| STATES.into_iter().find(|s| part.trim_start().starts_with(s)))
}

/// The verb Claude Code sums up the last turn with on a terminal's `lines`, as its spinner would say it:
/// "Working" for `✻ Worked for 8m 58s · done 16:03 · 1 shell still running`.
fn past_verb(lines: &[String]) -> Option<String> {
    lines.iter().rev().find_map(|line| {
        let text = line.trim_start().strip_prefix(|c: char| MARKS.contains(c))?.strip_prefix(' ')?;
        Some(format!("{}ing", text.split_once(" for ")?.0.strip_suffix("ed")?))
    })
}

/// The verb of `spinner_verb` and what follows its ellipsis, nothing for one of `STATUSES`.
fn spinner(lines: &[String]) -> Option<(&str, &str)> {
    lines.iter().rev().find_map(|line| {
        let mut chars = line.trim_start().chars();
        let mark = chars.next()?;
        let text = chars.as_str().strip_prefix(' ')?;
        // not typed at the prompt
        if !mark.is_alphanumeric()
            && mark != '❯'
            && let Some(status) = STATUSES.iter().find(|s| text.starts_with(**s))
        {
            return Some((*status, ""));
        }
        let (word, after) = text.split_once('…')?;
        // several words only after a mark of the spinner's: a message's ● comes before "Reading 3 files…" too
        let b_verb = word.starts_with(char::is_uppercase)
            && (MARKS.contains(mark) || word.chars().all(|c| c.is_alphabetic() || matches!(c, '-' | '\'')));
        (!mark.is_alphanumeric() && b_verb && (after.is_empty() || after.starts_with(" ("))).then_some((word, after))
    })
}

/// A subagent still running inside a session's process.
pub struct Agent {
    /// The PID of its session's claude.exe.
    pub session: u32,
    /// Its transcript's file name, `agent-<hex>`: the same from one sample to the next.
    pub id: String,
    /// Its transcript, `agent-<hex>.jsonl`.
    pub path: PathBuf,
    /// When its transcript was created, in Unix seconds, as a process's start.
    pub started: u64,
    pub kind: String,
    pub description: String,
    pub last_write: SystemTime,
    /// Its transcript ends on an interruption: it stopped mid-turn, at `last_write`.
    pub b_interrupted: bool,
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
    /// What the end of each transcript said, by its length then.
    tails: HashMap<PathBuf, (u64, Tail)>,
    /// The last verb each session's spinner showed, by its id.
    verbs: HashMap<String, String>,
    tasks: Reader,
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
    /// caught mid-write, is skipped. `screen` reads the lines of a session's
    /// terminal (`terminal::screen`): called for one busy or awaiting a shell that has a prompt.
    pub fn sessions(
        &mut self,
        is_live: impl Fn(u32, Option<u64>) -> bool,
        screen: impl Fn(u32) -> Result<Vec<String>, String>,
    ) -> HashMap<u32, Session> {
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
                let tail = transcript.as_ref().and_then(|t| self.tail(t, true));
                let ctx = tail.as_ref().and_then(|t| self.context(t, Some(&id)));
                let ms = ["statusUpdatedAt", "updatedAt", "startedAt"].iter().find_map(|k| v[k].as_u64());
                let since = ms.and_then(|ms| epoch(Duration::from_millis(ms))).unwrap_or(UNIX_EPOCH);
                let run = v["startedAt"].as_u64().and_then(|ms| epoch(Duration::from_millis(ms))).unwrap_or(UNIX_EPOCH);
                let tasks = transcript.as_deref().map(|t| self.tasks.tasks(t, run)).unwrap_or_default();
                let status = Status::read(&v);
                let b_busy = status == Status::Busy;
                // busy since after that line: a background agent keeps a closed turn busy since its start
                let b_inferred = b_busy
                    && tail.as_ref().and_then(|t| t.turn_over_at).is_some_and(|at| since > at)
                    && SystemTime::now().duration_since(since).unwrap_or_default() >= COMPACT_AFTER;
                let mut session = Session {
                    name: text(&v, "name"),
                    cwd: text(&v, "cwd"),
                    status: if b_inferred { Status::Compacting(Compaction::Manual) } else { status },
                    entrypoint: text(&v, "entrypoint"),
                    kind: text(&v, "kind"),
                    version: text(&v, "version"),
                    transcript,
                    since,
                    ctx,
                    id,
                    verb: None,
                    last_verb: None,
                    state: None,
                    call: tail.and_then(|t| t.call),
                    tasks,
                };
                if (b_busy || session.status == Status::Shell)
                    && session.has_prompt().is_ok()
                    && let Ok(lines) = screen(pid)
                {
                    if b_busy {
                        session.verb = spinner_verb(&lines);
                        session.state = spinner_state(&lines);
                    } else {
                        session.last_verb = past_verb(&lines);
                    }
                    if session.verb.as_deref() == Some(COMPACTING) {
                        session.status = Status::Compacting(compaction(&lines));
                    }
                }
                // a todo has no illustration, and a status is no verb
                let b_verb = |v: &&String| !STATUSES.contains(&v.as_str()) && art::illustration(v).is_some();
                if let Some(verb) = session.verb.as_ref().or(session.last_verb.as_ref()).filter(b_verb) {
                    self.verbs.insert(session.id.clone(), verb.clone());
                }
                session.last_verb = self.verbs.get(&session.id).cloned();
                (pid, session)
            })
            .collect()
    }

    /// The subagents running in `sessions`, given by PID.
    pub fn agents(&mut self, sessions: &HashMap<u32, Session>) -> Vec<Agent> {
        sessions.iter().flat_map(|(&pid, s)| self.agents_of(pid, &s.id)).collect()
    }

    /// Subagents of a session not marked finished, whose transcript grew
    /// within `AGENT_QUIET`, or within `INTERRUPTED_KEEP` for one that ends
    /// on an interruption: `projects/<project>/<session>/subagents/`.
    fn agents_of(&mut self, pid: u32, session: &str) -> Vec<Agent> {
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
                if meta["finished"] == Value::Bool(true) {
                    return None;
                }
                let b_interrupted = last_line(&log).is_some_and(|l| lines::is_interrupt(&l));
                if b_interrupted && now.duration_since(last_write).unwrap_or_default() > INTERRUPTED_KEEP {
                    return None;
                }
                Some(Agent {
                    session: pid,
                    id: log.file_stem().unwrap_or_default().to_string_lossy().into_owned(),
                    path: log.clone(),
                    started: created.duration_since(SystemTime::UNIX_EPOCH).map_or(0, |d| d.as_secs()),
                    kind: meta["agentType"].as_str().unwrap_or("agent").to_string(),
                    description: meta["description"].as_str().unwrap_or("").to_string(),
                    last_write,
                    b_interrupted,
                    ctx: self.tail(&log, false).and_then(|t| self.context(&t, None)),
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

    /// The end of a transcript, read again only once the file has grown.
    /// `b_main_chain`: a session's own transcript, not a subagent's.
    fn tail(&mut self, log: &Path, b_main_chain: bool) -> Option<Tail> {
        let len = fs::metadata(log).ok()?.len();
        if let Some((l, t)) = self.tails.get(log)
            && *l == len
        {
            return Some(t.clone());
        }
        let t = read_tail(log, len, b_main_chain);
        self.tails.insert(log.to_path_buf(), (len, t.clone()));
        Some(t)
    }

    /// Context after a transcript's last assistant turn. `session` names the
    /// session whose main transcript this is; None for a subagent's.
    fn context(&self, tail: &Tail, session: Option<&str>) -> Option<Context> {
        let (model, tokens) = tail.turn.clone()?;
        let window = session
            .and_then(|s| self.session_windows.get(s).copied())
            .or_else(|| model.ends_with("[1m]").then_some(ONE_MILLION))
            .or_else(|| self.model_windows.get(&model).copied());
        Some(Context { model, tokens, window })
    }
}

/// What a session file says now, `~/.claude/sessions/<pid>.json`, read again
/// rather than from the last sample; a compaction reads as busy.
pub fn status_now(pid: u32) -> Option<Status> {
    let file = std::env::home_dir()?.join(".claude").join("sessions").join(format!("{pid}.json"));
    let v = read_json(&file)?;
    v["status"].is_string().then(|| Status::read(&v))
}

/// Whether a subagent's transcript says it finished: its `.meta.json` beside it.
pub fn is_finished(log: &Path) -> bool {
    read_json(&log.with_extension("meta.json")).is_some_and(|m| m["finished"] == Value::Bool(true))
}

/// The last whole line of a transcript, when it fits in its last `LAST_LINE`
/// bytes: an interruption line always does.
fn last_line(log: &Path) -> Option<String> {
    let mut f = File::open(log).ok()?;
    let len = f.metadata().ok()?.len();
    f.seek(SeekFrom::Start(len.saturating_sub(LAST_LINE))).ok()?;
    let mut buf = Vec::new();
    f.read_to_end(&mut buf).ok()?;
    let text = String::from_utf8_lossy(&buf);
    let body = text.trim_end_matches(['\n', '\r']);
    match body.rfind('\n') {
        Some(at) => Some(body[at + 1..].to_string()),
        // no line break: the whole file, or a line cut by the read's start
        None => (len <= LAST_LINE).then(|| body.to_string()),
    }
}

/// What the final `TAIL` bytes of a transcript say; an unreadable file, nothing.
fn read_tail(log: &Path, len: u64, b_main_chain: bool) -> Tail {
    let read = || {
        let mut f = File::open(log).ok()?;
        f.seek(SeekFrom::Start(len.saturating_sub(TAIL))).ok()?;
        let mut buf = Vec::new();
        f.read_to_end(&mut buf).ok()?;
        Some(buf)
    };
    lines::tail(&String::from_utf8_lossy(&read().unwrap_or_default()), b_main_chain)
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
impl Session {
    /// A session at a terminal's prompt, for tests.
    pub fn sample(status: Status) -> Self {
        Session {
            id: String::new(),
            name: String::new(),
            cwd: String::new(),
            status,
            entrypoint: "cli".into(),
            kind: "interactive".into(),
            version: String::new(),
            transcript: None,
            since: UNIX_EPOCH,
            ctx: None,
            verb: None,
            last_verb: None,
            state: None,
            call: None,
            tasks: Tasks::default(),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn last_line_is_the_last_whole_line() {
        let path = std::env::temp_dir().join(format!("cagentmon-last-{}.jsonl", std::process::id()));
        fs::write(&path, "one\ntwo\n").unwrap();
        assert_eq!(last_line(&path).as_deref(), Some("two"));
        // one line longer than the read: cut, so none
        fs::write(&path, format!("{}\n", "x".repeat(LAST_LINE as usize + 10))).unwrap();
        assert_eq!(last_line(&path), None);
        fs::write(&path, format!("{}\nend\n", "x".repeat(LAST_LINE as usize + 10))).unwrap();
        assert_eq!(last_line(&path).as_deref(), Some("end"));
        fs::remove_file(&path).unwrap();
    }

    #[test]
    fn the_spinner_verb_is_its_lowest_line_of_a_mark_and_words() {
        let verb = |screen: &str| spinner_verb(&screen.lines().map(String::from).collect::<Vec<_>>());
        // as read off a session's console, under a command cut short and above a tip
        let screen =
            "     public static class Con {…\n\n✽ Caramelizing… (1m 57s · ↓ 12.1k tokens)\n  ⎿ \u{a0}Tip: Use /btw…";
        assert_eq!(verb(screen).as_deref(), Some("Caramelizing"));
        assert_eq!(verb("· Beboppin'…\n✻ Flambéing…").as_deref(), Some("Flambéing"));
        assert_eq!(verb("✢ Dilly-dallying… (3s)").as_deref(), Some("Dilly-dallying"));
        // the API not answering, in place of the verb
        let waiting = "✻ Waiting for API response · will retry in 9s · check your network";
        assert_eq!(verb(waiting).as_deref(), Some("Waiting for API response"));
        assert_eq!(verb("✢ Compacting conversation… (1s · ↓ 64 tokens)").as_deref(), Some("Compacting conversation"));
        // a verb again below what an earlier message says of it
        assert_eq!(verb("● Waiting for API response is shown\n✻ Baking…").as_deref(), Some("Baking"));
        assert_eq!(verb("❯ Waiting for API response"), None);
        // a todo in progress, or a status not known yet
        assert_eq!(verb("✶ Running 2 tests… (2s)").as_deref(), Some("Running 2 tests"));
        // a message, a subagent still running, typed text, an idle screen
        for screen in ["● Reading 3 files… (ctrl+o to expand)", "  ⎿  Running…", "❯ Wait… what", "❯ ", ""]
        {
            assert_eq!(verb(screen), None, "{screen}");
        }
    }

    #[test]
    fn a_turn_that_is_over_leaves_its_verb_in_the_past() {
        let verb = |line: &str| past_verb(&["✻ Baked for 1s · done 0:17".into(), line.into(), "❯ ".into()]);
        // the 8 of Claude Code 2.1.358
        for past in ["Baked", "Brewed", "Churned", "Cogitated", "Cooked", "Crunched", "Sautéed", "Worked"] {
            // as read off a session's console
            let ing = verb(&format!("✻ {past} for 8m 58s · done 16:03 · 1 shell still running")).unwrap();
            assert!(art::illustration(&ing).is_some(), "{ing}");
        }
        assert_eq!(verb("✻ Worked for 9s · 1 shell still running").as_deref(), Some("Working"));
        // a message, typed text
        for line in ["● Worked for 9s", "❯ Worked for 9s"] {
            assert_eq!(verb(line).as_deref(), Some("Baking"), "{line}");
        }
    }

    #[test]
    fn the_spinner_state_is_read_before_an_effort_or_a_time() {
        let state = |after: &str| spinner_state(&[format!("✽ Propagating… {after}")]);
        // as read off a session's console through one stretch of thinking
        assert_eq!(state("(57s · ↓ 3.7k tokens · thinking with xhigh effort)"), Some("thinking"));
        assert_eq!(state("(1m 8s · ↓ 4.7k tokens · still thinking with xhigh effort)"), Some("still thinking"));
        assert_eq!(state("(1m 18s · ↓ 5.8k tokens · thinking more with xhigh effort)"), Some("thinking more"));
        assert_eq!(
            state("(1m 28s · ↓ 6.9k tokens · thinking some more with xhigh effort)"),
            Some("thinking some more")
        );
        assert_eq!(state("(1m 43s · ↓ 8.4k tokens · deep in thought with xhigh effort)"), Some("deep in thought"));
        assert_eq!(state("(1m 43s · ↓ 8.5k tokens · thought for 46s)"), Some("thought for"));
        assert_eq!(state("(thinking)"), Some("thinking"));
        assert_eq!(state("(1m 45s · ↓ 8.9k tokens)"), None);
        assert_eq!(state(""), None);
        // a status has none
        assert_eq!(spinner_state(&["✢ Compacting conversation… (1s · thinking)".to_string()]), None);
    }

    #[test]
    fn a_terminal_session_takes_typing_when_idle_and_messages_outside_a_dialog() {
        let session = |entrypoint: &str, kind: &str, status: Status| Session {
            entrypoint: entrypoint.into(),
            kind: kind.into(),
            ..Session::sample(status)
        };
        let at_prompt = Session::sample;
        let compacting = || Status::Compacting(Compaction::Manual);
        assert_eq!(at_prompt(Status::Idle).takes_typing(), Ok(()));
        assert_eq!(at_prompt(Status::Shell).takes_typing(), Ok(()));
        assert_eq!(session("cli", "", Status::Idle).takes_typing(), Ok(()));
        let why = |s: Session| s.takes_typing().unwrap_err();
        assert!(why(session("claude-vscode", "interactive", Status::Idle)).contains("terminal"));
        assert!(why(session("cli", "bg", Status::Idle)).contains("background"));
        assert!(why(at_prompt(Status::Question)).contains("answer"));
        assert!(why(at_prompt(compacting())).contains("compacting"));
        assert!(why(at_prompt(Status::Busy)).contains("busy"));
        // a busy terminal session still has a prompt to queue for
        assert_eq!(at_prompt(Status::Busy).has_prompt(), Ok(()));
        assert!(session("claude-vscode", "interactive", Status::Idle).has_prompt().is_err());
        // a message goes mid-turn, compacting included, never into a dialog
        for status in [Status::Busy, compacting(), Status::Idle, Status::Shell] {
            assert_eq!(at_prompt(status).takes_messages(), Ok(()));
        }
        let why = |s: Session| s.takes_messages().unwrap_err();
        assert!(why(at_prompt(Status::Question)).contains("dialog"));
        assert!(why(at_prompt(Status::Waiting("permission prompt".into()))).contains("dialog"));
        assert!(why(at_prompt(Status::Unknown("new".into()))).contains("unknown"));
        assert!(why(session("claude-vscode", "interactive", Status::Busy)).contains("terminal"));
        // what its box says of its spinner
        let text = |verb: Option<&str>, state| {
            let busy = at_prompt(Status::Busy);
            Session { verb: verb.map(String::from), state, ..busy }.spinner_text()
        };
        assert_eq!(text(Some("Baking"), Some("still thinking")).as_deref(), Some("Baking… still thinking"));
        assert_eq!(text(Some("Baking"), Some("thought for")).as_deref(), Some("Baking… thought"));
        assert_eq!(text(Some("Running tests"), None).as_deref(), Some("Running tests…"));
        assert_eq!(text(None, None), None);
    }

    #[test]
    fn a_session_s_status_comes_from_its_file_its_transcript_and_its_spinner() {
        let dir = std::env::temp_dir().join(format!("cagentmon-status-{}", std::process::id()));
        let project = dir.join("projects/p");
        fs::create_dir_all(dir.join("sessions")).unwrap();
        fs::create_dir_all(&project).unwrap();
        // two transcripts: one ends on a closed turn, one on a prompt, a second before the status changed
        let turn = r#"{"type":"assistant","message":{"model":"m[1m]","usage":{"input_tokens":942}}}"#;
        let closed = r#"{"type":"system","subtype":"turn_duration","timestamp":"2026-12-02T08:14:00.000Z"}"#;
        let prompt = r#"{"type":"user","message":{"content":"go"},"timestamp":"2026-12-02T08:14:00.000Z"}"#;
        fs::write(project.join("closed.jsonl"), format!("{turn}\n{closed}\n")).unwrap();
        fs::write(project.join("open.jsonl"), format!("{prompt}\n")).unwrap();
        // what the terminal of each busy session shows
        let screens = ["", "✽ Baking… (3s · thinking)", "❯ /compact\n✢ Compacting conversation… (1s)"];
        let auto = "● ok\n✢ Compacting conversation… (1s)";
        let (manual, auto_run) = (Status::Compacting(Compaction::Manual), Status::Compacting(Compaction::Auto));
        // status, waitingFor, entrypoint, transcript, screen: the status shown, and the spinner's verb
        let cases = [
            ("idle", "", "cli", "closed", screens[1], Status::Idle, None),
            ("busy", "", "cli", "open", screens[0], Status::Busy, None),
            ("busy", "", "cli", "open", screens[1], Status::Busy, Some("Baking")),
            ("busy", "", "cli", "open", screens[2], manual.clone(), Some(COMPACTING)),
            ("busy", "", "cli", "open", auto, auto_run.clone(), Some(COMPACTING)),
            // no turn started since: inferred, then corrected by the spinner
            ("busy", "", "claude-vscode", "closed", auto, manual.clone(), None),
            ("busy", "", "cli", "closed", auto, auto_run, Some(COMPACTING)),
            ("waiting", "input needed", "cli", "open", screens[1], Status::Question, None),
            ("waiting", "permission prompt", "cli", "open", "", Status::Waiting("permission prompt".into()), None),
            ("waiting", "", "cli", "open", "", Status::Waiting(String::new()), None),
            ("paused", "", "cli", "closed", screens[1], Status::Unknown("paused".into()), None),
            ("shell", "", "cli", "over", "✻ Worked for 9s · 1 shell still running", Status::Shell, None),
        ];
        let since = 1_796_199_241_000_u64;
        for (pid, c) in cases.iter().enumerate() {
            let file = serde_json::json!({"pid": pid, "sessionId": c.3, "status": c.0, "waitingFor": c.1,
                "entrypoint": c.2, "kind": "interactive", "statusUpdatedAt": since});
            fs::write(dir.join(format!("sessions/{pid}.json")), file.to_string()).unwrap();
        }
        let screen = |pid: u32| Ok(cases[pid as usize].4.lines().map(String::from).collect());
        let mut claude = Claude::new(dir.clone());
        let found = claude.sessions(|_, _| true, screen);
        for (pid, c) in cases.iter().enumerate() {
            let s = &found[&(pid as u32)];
            assert_eq!((&s.status, s.verb.as_deref()), (&c.5, c.6), "case {pid}");
        }
        assert_eq!(found[&11].last_verb.as_deref(), Some("Working"));
        // the verb outlives its spinner, for its session only; a compaction is none
        let found_later = claude.sessions(|_, _| true, |_| Ok(vec![]));
        let last = |pid: u32| (found_later[&pid].verb.as_deref(), found_later[&pid].last_verb.as_deref());
        assert_eq!([last(2), last(0)], [(None, Some("Baking")), (None, None)]);
        // the context, from the same transcript
        let ctx = found[&0].ctx.as_ref().map(|c| (c.tokens, c.window));
        assert_eq!((ctx, found[&1].ctx.is_none()), (Some((942, Some(ONE_MILLION))), true));
        // a terminal that cannot be read: what the file and the transcript say
        let found = Claude::new(dir.clone()).sessions(|_, _| true, |_| Err("gone".into()));
        assert_eq!([&found[&3].status, &found[&6].status], [&Status::Busy, &manual]);
        fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn a_compaction_is_manual_right_under_the_compact_typed() {
        let by = |screen: &str| compaction(&screen.lines().map(String::from).collect::<Vec<_>>());
        let spinner = "\n\n✢ Compacting conversation… (1s · ↓ 64 tokens)\n\n❯ ";
        // as read off a session's console, then with instructions over two lines
        assert_eq!(by(&format!("● ok\n\n✻ Baked for 1s · done 0:17\n\n❯ /compact{spinner}")), Compaction::Manual);
        assert_eq!(by(&format!("❯ /compact keep the plan\n  and the names{spinner}")), Compaction::Manual);
        // mid-turn, idle since a reply, and mid-turn with an earlier /compact still in sight
        assert_eq!(by(&format!("❯ go\n\n● Read(a.rs)\n  ⎿  Read 9 lines{spinner}")), Compaction::Auto);
        assert_eq!(by(&format!("❯ go\n\n● ok\n\n✻ Baked for 1s · done 0:17{spinner}")), Compaction::Auto);
        assert_eq!(by(&format!("❯ /compact\n  ⎿  Compacted{spinner}")), Compaction::Auto);
        assert_eq!(by(&format!("{spinner}/compact")), Compaction::Auto, "typed below, not run yet");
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
