//! The lines of a transcript, the `.jsonl` file a session or a subagent
//! writes its conversation to, read into what they say. Only this module
//! knows their format, as Claude Code 2.1.334 writes it.

use std::fmt;
use std::path::PathBuf;
use std::time::{Duration, SystemTime, UNIX_EPOCH};

use serde_json::Value;

use crate::redact;

/// How Claude Code's own line starts when a turn is cut short: by Esc, or by the
/// parent agent stopping a subagent. It leaves the subagent unmarked finished.
const INTERRUPT: &str = "[Request interrupted by user";
/// The system lines after which no turn runs: a completed turn closes on
/// `turn_duration` in a terminal, on the Stop hooks' `stop_hook_summary` in
/// VS Code, written only when a Stop hook ran; an idle session may add an
/// `away_summary`; VS Code writes a slash command and its output as `local_command`.
const TURN_ENDS: [&str; 4] = ["turn_duration", "stop_hook_summary", "away_summary", "local_command"];
/// How a terminal session's slash command output starts, in a user line.
const LOCAL_OUTPUT: &str = "<local-command-stdout>";
/// Characters kept of a tool call's or result's line; a message stays whole.
const LINE_MAX: usize = 200;

/// One thing a followed transcript shows.
#[derive(Debug, PartialEq)]
pub enum Entry {
    /// A message of the user's, as written, and what it is made of.
    User { raw: String, parts: Vec<(Part, String)> },
    /// A message of the assistant's, in Markdown.
    Assistant(String),
    /// A tool call: `[tool]` and what it does.
    Tool(String),
    /// The first line of a tool's result.
    Result(String),
    /// A turn cut short: Claude Code's own line, not the user's words.
    Interrupted,
    /// The change an edit made, under its result, its secrets hidden.
    Diff(String),
}

/// What a part of a user's message is: their words, or what Claude Code wrote in tags.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Part {
    Said,
    /// A slash or `!` command, or a background task that completed.
    Call,
    /// What a command or a task printed, or a reminder Claude Code added.
    Output,
    /// A background task that failed, or what a command wrote to stderr.
    Failed,
    /// A background task stopped or killed.
    Stopped,
}

/// What one line says.
#[derive(Default)]
pub struct Line {
    /// Empty for a bookkeeping line (API requests, modes, snapshots).
    pub entries: Vec<Entry>,
    /// The whole text of the user's message it holds.
    pub said: Option<String>,
    /// Its message took the images pasted into the prompt.
    pub b_images: bool,
    /// The AskUserQuestion call it holds: its id and its input.
    pub question: Option<(String, Value)>,
    /// The ids of the calls it holds the results of: answered, cancelled or refused.
    pub results: Vec<String>,
}

/// Reads one line; none when it is not JSON.
pub fn read(line: &str) -> Option<Line> {
    let v: Value = serde_json::from_str(line).ok()?;
    let entries = entries(&v);
    let b_said = entries.iter().any(|e| matches!(e, Entry::User { .. }));
    let blocks = || v["message"]["content"].as_array().into_iter().flatten();
    let question = blocks().find(|b| b["type"] == "tool_use" && b["name"] == "AskUserQuestion");
    let results = blocks().filter(|b| b["type"] == "tool_result").filter_map(|b| b["tool_use_id"].as_str());
    Some(Line {
        said: message(&v).filter(|_| b_said).map(|(_, content)| text(content)),
        b_images: v["imagePasteIds"].as_array().is_some_and(|ids| !ids.is_empty()),
        question: question.and_then(|b| Some((b["id"].as_str()?.to_string(), b["input"].clone()))),
        results: results.map(String::from).collect(),
        entries,
    })
}

/// What the end of a transcript says.
#[derive(Clone, Default)]
pub struct Tail {
    /// The model and context tokens of its last assistant turn; after a
    /// `/compact`, the tokens it left.
    pub turn: Option<(String, u64)>,
    /// When its last line of the conversation was written, if no turn runs after it.
    pub turn_over_at: Option<SystemTime>,
    /// Its `last_call`; none for a subagent's.
    pub call: Option<Call>,
}

/// A tool call.
#[derive(Clone, Debug, PartialEq)]
pub struct Call {
    /// The tool's name: "Bash", "mcp__server__tool".
    pub tool: String,
    /// When it was made.
    pub at: SystemTime,
    /// When the last result of its message came, once it has its own.
    pub done_at: Option<SystemTime>,
}

/// Reads the end of a transcript, from its last line up to its last assistant
/// turn. `b_main_chain`: a session's own transcript, not a subagent's.
pub fn tail(end: &str, b_main_chain: bool) -> Tail {
    let (mut compacted, mut over) = (None, None);
    let mut turn = None;
    for line in end.lines().rev() {
        if over.is_none() {
            over = turn_over(line, b_main_chain);
        }
        if compacted.is_none() {
            compacted = compaction(line);
        }
        if let Some((model, tokens)) = assistant_turn(line, b_main_chain) {
            turn = Some((model, compacted.unwrap_or(tokens)));
            break;
        }
    }
    let call = if b_main_chain { last_call(end) } else { None };
    Tail { turn, turn_over_at: over.flatten(), call }
}

/// The call that says what a session is at: of the last message that made any,
/// the last one still without a result, or else the last one; none since a prompt.
fn last_call(end: &str) -> Option<Call> {
    let mut answered: Vec<String> = Vec::new();
    let mut done_at = None;
    // the last call answered, and its message's id
    let mut last: Option<(Value, Call)> = None;
    for line in end.lines().rev() {
        let Ok(v) = serde_json::from_str::<Value>(line) else { continue };
        let Some(at) = v["timestamp"].as_str().and_then(parse_utc) else { continue };
        if v["isSidechain"] == Value::Bool(true) {
            continue;
        }
        let blocks = v["message"]["content"].as_array().into_iter().flatten();
        match v["type"].as_str() {
            Some("user") => {
                // a call before a prompt is over, even left without a result by a session that was killed
                if entries(&v).iter().any(|e| matches!(e, Entry::User { .. })) {
                    break;
                }
                let before = answered.len();
                answered.extend(blocks.filter_map(|b| b["tool_use_id"].as_str()).map(String::from));
                if answered.len() > before {
                    done_at = done_at.or(Some(at));
                }
            }
            // one line per block, all with their message's id
            Some("assistant") => {
                let id = &v["message"]["id"];
                if last.as_ref().is_some_and(|(of, _)| of != id) {
                    break;
                }
                for b in blocks.filter(|b| b["type"] == "tool_use").rev() {
                    let tool = b["name"].as_str().unwrap_or_default().to_string();
                    if !answered.iter().any(|a| b["id"] == a.as_str()) {
                        return Some(Call { tool, at, done_at: None });
                    }
                    last.get_or_insert_with(|| (id.clone(), Call { tool, at, done_at }));
                }
            }
            _ => {}
        }
    }
    last.map(|(_, call)| call)
}

/// What a line of a session's transcript says of its calls and its background tasks.
pub struct Background {
    /// When it was written.
    pub at: SystemTime,
    /// The calls it makes: their ids, and what each does.
    pub calls: Vec<(String, Doing)>,
    /// The ids of the calls it holds the results of.
    pub results: Vec<String>,
    /// The task that its result left in the background: its id, and a command's output file.
    pub started: Option<(String, Option<PathBuf>)>,
    /// The tasks it says ended, by id.
    pub ended: Vec<(String, End)>,
}

/// A call's tool, and what it does in the words of its description, or else its command, file...
pub struct Doing {
    pub tool: String,
    pub what: String,
}

impl fmt::Display for Doing {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "[{}] {}", self.tool, self.what)
    }
}

/// How a background task ended.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum End {
    Completed,
    Failed,
    /// By Claude, by the user, or with its session.
    Stopped,
}

/// Reads what a line says of the background; none for a line that says nothing of it.
pub fn background(line: &str) -> Option<Background> {
    // most of a transcript's weight is in other lines
    if !["\"tool_use\"", "\"tool_result\"", "<task-notification>"].iter().any(|mark| line.contains(mark)) {
        return None;
    }
    let v: Value = serde_json::from_str(line).ok()?;
    let at = v["timestamp"].as_str().and_then(parse_utc).filter(|_| v["isSidechain"] != Value::Bool(true))?;
    let mut said = Background { at, calls: Vec::new(), results: Vec::new(), started: None, ended: Vec::new() };
    let blocks = v["message"]["content"].as_array().into_iter().flatten();
    let string = |v: &Value| v.as_str().map(String::from);
    match v["type"].as_str()? {
        "assistant" => said.calls.extend(blocks.filter(|b| b["type"] == "tool_use").filter_map(|b| {
            Some((string(&b["id"])?, Doing { tool: string(&b["name"])?, what: first_line(summary(&b["input"])) }))
        })),
        "user" => {
            said.results.extend(blocks.filter_map(|b| string(&b["tool_use_id"])));
            let r = &v["toolUseResult"];
            // an agent's call, or a skill's, that did not wait for its end
            let b_left = r["isAsync"] == Value::Bool(true) || r["background"] == Value::Bool(true);
            let id = string(&r["backgroundTaskId"]).or_else(|| string(&r["agentId"]).filter(|_| b_left));
            said.started = id.map(|id| (id, r["backgroundOutputPath"].as_str().map(PathBuf::from)));
            // TaskStop's, not always followed by a notification
            said.ended.extend(string(&r["task_id"]).map(|id| (id, End::Stopped)));
        }
        "queue-operation" if v["operation"] == "enqueue" => {
            let text = v["content"].as_str().filter(|s| s.starts_with("<task-notification>"))?;
            let tags = |name: &str| {
                let (open, close) = (format!("<{name}>"), format!("</{name}>"));
                text.split(&open).skip(1).filter_map(|s| Some(s.split_once(&close)?.0.to_string())).collect::<Vec<_>>()
            };
            let end = match tags("status").first().map(String::as_str) {
                Some("completed") => End::Completed,
                Some("failed") => End::Failed,
                _ => End::Stopped,
            };
            said.ended.extend(tags("task-id").into_iter().map(|id| (id, end)));
        }
        _ => return None,
    }
    Some(said)
}

/// Whether a transcript line is Claude Code's mark of a turn cut short.
pub fn is_interrupt(line: &str) -> bool {
    line.contains(INTERRUPT) && serde_json::from_str::<Value>(line).is_ok_and(|v| user_says(&v, INTERRUPT))
}

/// For a line of the conversation, when it was written if no turn runs after
/// it (it closes a turn, cuts one short, or is a slash command's output), else
/// None inside. None for the lines around the conversation (file snapshots,
/// API requests, settings) and, in a main transcript, for a subagent's.
fn turn_over(line: &str, b_main_chain: bool) -> Option<Option<SystemTime>> {
    let v: Value = serde_json::from_str(line).ok()?;
    if b_main_chain && v["isSidechain"] == Value::Bool(true) {
        return None;
    }
    let b_over = match v["type"].as_str()? {
        "system" => v["subtype"].as_str().is_some_and(|s| TURN_ENDS.contains(&s)),
        "user" => user_says(&v, INTERRUPT) || user_says(&v, LOCAL_OUTPUT),
        "assistant" => false,
        _ => return None,
    };
    Some(v["timestamp"].as_str().and_then(parse_utc).filter(|_| b_over))
}

/// A transcript's `timestamp`, `2026-12-02T11:33:42.123Z`, as a time; None
/// for any other form.
fn parse_utc(s: &str) -> Option<SystemTime> {
    let num = |at: usize, len: usize| s.get(at..at + len)?.parse::<i64>().ok();
    let (y, mo, d) = (num(0, 4)?, num(5, 2)?, num(8, 2)?);
    let (h, mi, sec) = (num(11, 2)?, num(14, 2)?, num(17, 2)?);
    let ms = match s.get(19..)? {
        "Z" => 0,
        rest => rest.strip_prefix('.')?.strip_suffix('Z')?.get(..3)?.parse().ok()?,
    };
    // days since 1970-01-01: Howard Hinnant's days_from_civil, years starting in March
    let y = if mo <= 2 { y - 1 } else { y };
    let (era, yoe) = (y.div_euclid(400), y.rem_euclid(400));
    let doy = (153 * (mo + if mo > 2 { -3 } else { 9 }) + 2) / 5 + d - 1;
    let days = era * 146_097 + yoe * 365 + yoe / 4 - yoe / 100 + doy - 719_468;
    let secs = u64::try_from(days * 86_400 + h * 3600 + mi * 60 + sec).ok()?;
    // None past what SystemTime holds, which `+` would turn into a panic
    UNIX_EPOCH.checked_add(Duration::from_millis(secs * 1000 + ms))
}

/// Whether a user line's text starts with `prefix`: the whole message, or one of its text blocks.
fn user_says(v: &Value, prefix: &str) -> bool {
    let starts = |s: &str| s.starts_with(prefix);
    let content = &v["message"]["content"];
    v["type"] == "user"
        && (content.as_str().is_some_and(starts)
            || content.as_array().is_some_and(|a| a.iter().any(|b| b["text"].as_str().is_some_and(starts))))
}

/// Model and context tokens of an assistant transcript line: what it was sent
/// (input, cache writes and cache reads), and the model as requested. The
/// main transcript skips the sidechain lines of subagents; a subagent's own
/// transcript is all sidechain. A line with no tokens (an API error, an
/// interrupt) is not a turn.
fn assistant_turn(line: &str, b_main_chain: bool) -> Option<(String, u64)> {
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
fn compaction(line: &str) -> Option<u64> {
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

/// Whether a transcript line's message is the user's or the assistant's,
/// and its content; none for bookkeeping lines.
fn message(v: &Value) -> Option<(bool, &Value)> {
    match v["type"].as_str()? {
        "user" => Some((true, &v["message"]["content"])),
        "assistant" => Some((false, &v["message"]["content"])),
        // a message typed during a turn that Claude Code hands over at the turn's
        // next step: no user line follows (2.1.334); a task notification queues
        // the same way, with another origin
        "attachment" if v["attachment"]["type"] == "queued_command" && v["attachment"]["origin"]["kind"] == "human" => {
            Some((true, &v["attachment"]["prompt"]))
        }
        _ => None,
    }
}

/// What a line shows: the messages of the user and of the assistant, the tool
/// calls and the first line of their results.
fn entries(v: &Value) -> Vec<Entry> {
    let Some((b_user, content)) = message(v) else {
        return Vec::new();
    };
    // text Claude Code injects, never shown in its own window either
    if v["isMeta"].as_bool() == Some(true) {
        return Vec::new();
    }
    let said = |s: &str| match s.trim() {
        "" => None,
        s if b_user && s.starts_with(INTERRUPT) => Some(Entry::Interrupted),
        s if b_user => Some(Entry::User { raw: s.to_string(), parts: parts(s) }),
        s => Some(Entry::Assistant(s.to_string())),
    };
    if let Some(s) = content.as_str() {
        return said(s).into_iter().collect();
    }
    let mut entries: Vec<_> = content
        .as_array()
        .into_iter()
        .flatten()
        .filter_map(|b| match b["type"].as_str()? {
            "text" => said(b["text"].as_str()?),
            "tool_use" => {
                let name = b["name"].as_str()?;
                Some(Entry::Tool(format!("[{name}] {}", first_line(summary(&b["input"])))))
            }
            "tool_result" => Some(Entry::Result(format!("  -> {}", first_line(&text(&b["content"]))))),
            _ => None,
        })
        .collect();
    entries.extend(patch(v).map(Entry::Diff));
    entries
}

/// The change an edit (or a write over a file) made, as Claude Code records it
/// beside its result (`toolUseResult.structuredPatch`): each hunk's `@@` line,
/// then its lines marked ` `, `-` or `+`, what looks like a secret hidden; none
/// for another line.
fn patch(v: &Value) -> Option<String> {
    let hunks = v["toolUseResult"]["structuredPatch"].as_array().filter(|h| !h.is_empty())?;
    let mut lines = Vec::new();
    for h in hunks {
        lines.push(format!("@@ -{},{} +{},{} @@", h["oldStart"], h["oldLines"], h["newStart"], h["newLines"]));
        lines.extend(redact::diff(h["lines"].as_array().into_iter().flatten().filter_map(Value::as_str)));
    }
    Some(lines.join("\n"))
}

/// The input field that says what a tool call does.
fn summary(input: &Value) -> &str {
    ["description", "command", "file_path", "pattern", "url", "query", "skill", "prompt"]
        .iter()
        .find_map(|k| input[k].as_str())
        .unwrap_or("")
}

/// What a user's message is made of: what Claude Code wrote in tags, or the
/// user's words, around the reminders it added to them.
fn parts(text: &str) -> Vec<(Part, String)> {
    tagged(text).or_else(|| reminders(text)).unwrap_or_else(|| vec![(Part::Said, text.to_string())])
}

/// A user message split around the `<system-reminder>` blocks Claude Code adds
/// to it (the tools used before a compaction's summary), each shown as
/// `[reminder]` and its text; none without a whole block.
fn reminders(text: &str) -> Option<Vec<(Part, String)>> {
    const OPEN: &str = "<system-reminder>";
    const CLOSE: &str = "</system-reminder>";
    let mut parts = Vec::new();
    let mut rest = text;
    while let Some(start) = rest.find(OPEN)
        && let Some(end) = rest[start..].find(CLOSE).map(|e| start + e)
    {
        parts.push((Part::Said, rest[..start].trim().to_string()));
        parts.push((Part::Output, format!("[reminder] {}", labeled(rest[start + OPEN.len()..end].trim()))));
        rest = &rest[end + CLOSE.len()..];
    }
    parts.push((Part::Said, rest.trim().to_string()));
    (parts.len() > 1).then(|| parts.into_iter().filter(|p| !p.1.is_empty()).collect())
}

/// `s` with its tags as labels: `<a>x</a>` reads `a: x`; a `<` that starts no
/// tag stays.
fn labeled(s: &str) -> String {
    /// A tag's name and the text after its `>`, at the start of `p`.
    fn tag(p: &str) -> Option<(&str, &str)> {
        p.split_once('>')
            .filter(|(n, _)| !n.is_empty() && n.chars().all(|c| c.is_ascii_alphanumeric() || "-_".contains(c)))
    }
    let mut pieces = s.split('<');
    let mut out = pieces.next().unwrap_or_default().to_string();
    for piece in pieces {
        match (piece.strip_prefix('/').and_then(tag), tag(piece)) {
            (Some((_, after)), _) => out.push_str(after),
            (None, Some((name, after))) => out.push_str(&format!("{name}: {after}")),
            (None, None) => out.push_str(&format!("<{piece}")),
        }
    }
    out
}

/// The text of a message's or a tool result's content: a string, or the
/// text blocks of a list.
fn text(content: &Value) -> String {
    match content {
        Value::String(s) => s.clone(),
        Value::Array(blocks) => blocks.iter().filter_map(|b| b["text"].as_str()).collect::<Vec<_>>().join("\n"),
        _ => String::new(),
    }
}

/// What Claude Code wrote in tags as a user message, as lines to show like a
/// tool call and its result; none for another message, or one without the tag
/// it needs:
/// - a background task's end: `[task]` and its `<summary>`, then the first
///   line of an agent's `<result>`;
/// - a `!` command: `! <bash-input>`, then, in the next message, its output
///   and what it wrote to stderr; an empty one gives no line;
/// - a slash command: its `<command-name>` and `<command-args>`, then, in the
///   next message, its output.
fn tagged(text: &str) -> Option<Vec<(Part, String)>> {
    // the first one: an agent's result and a `!` command's output have their < and >
    // escaped (&lt;), so a tag they quote is no tag, and the <bash-stderr> after the
    // output is the real one
    let tag = |name: &str| {
        let start = text.find(&format!("<{name}>"))? + name.len() + 2;
        let end = start + text[start..].find(&format!("</{name}>"))?;
        Some(&text[start..end])
    };
    // Claude Code escapes <, > and & in a `!` command's output and a task's
    // summary and result, not in a command's input or a slash command's output
    let unescape = |s: &str| s.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&");
    let output = |name: &str| tag(name).map(|s| plain(s.trim_matches(['\r', '\n'])));
    let lines = if text.starts_with("<task-notification>") {
        let part = match tag("status").map(str::trim) {
            Some("completed") => Part::Call,
            Some("failed") => Part::Failed,
            _ => Part::Stopped,
        };
        let mut lines = vec![(part, format!("[task] {}", unescape(tag("summary")?.trim())))];
        lines.extend(tag("result").map(|r| (Part::Output, format!("  -> {}", first_line(&unescape(r))))));
        lines
    } else if text.starts_with("<bash-input>") {
        vec![(Part::Call, format!("! {}", tag("bash-input")?.trim()))]
    } else if text.starts_with("<bash-stdout>") {
        let stdout = unescape(&output("bash-stdout")?);
        let stderr = output("bash-stderr").map(|s| unescape(&s)).unwrap_or_default();
        [(Part::Output, stdout), (Part::Failed, stderr)].into_iter().filter(|o| !o.1.is_empty()).collect()
    } else if text.starts_with("<command-") {
        // its name first or its message first, by Claude Code's version
        let line = format!("{} {}", tag("command-name")?.trim(), tag("command-args").unwrap_or("").trim());
        vec![(Part::Call, line.trim_end().to_string())]
    } else if text.starts_with(LOCAL_OUTPUT) {
        vec![(Part::Output, output("local-command-stdout")?)]
    } else {
        return None;
    };
    Some(lines)
}

/// `s` without the terminal codes a command's output keeps in the transcript:
/// its colors (`\x1b[2m`) and its character sets (`\x1b(B`, from `tput sgr0`);
/// another escape loses its ESC and the character after it.
pub fn plain(s: &str) -> String {
    let mut out = String::with_capacity(s.len());
    let mut chars = s.chars();
    while let Some(c) = chars.next() {
        if c != '\x1b' {
            out.push(c);
            continue;
        }
        match chars.next() {
            // a CSI sequence ends on a character from @ to ~
            Some('[') => {
                for c in chars.by_ref() {
                    if ('@'..='~').contains(&c) {
                        break;
                    }
                }
            }
            Some('(' | ')') => _ = chars.next(),
            _ => {}
        }
    }
    out
}

fn first_line(s: &str) -> String {
    clip(s.lines().map(str::trim).find(|l| !l.is_empty()).unwrap_or(""), LINE_MAX)
}

/// `s` cut to `max` characters, with an ellipsis when cut.
fn clip(s: &str, max: usize) -> String {
    match s.char_indices().nth(max) {
        Some((at, _)) => format!("{}…", &s[..at]),
        None => s.to_string(),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn shown(line: &str) -> Vec<Entry> {
        read(&line.replace('\n', "")).map_or_else(Vec::new, |l| l.entries)
    }

    /// The entry of a user's message without tags.
    fn user(said: &str) -> Entry {
        Entry::User { raw: said.into(), parts: vec![(Part::Said, said.into())] }
    }

    /// What a user's message `text` is made of.
    fn made_of(text: &str) -> Vec<(Part, String)> {
        let line = serde_json::json!({"type": "user", "message": {"content": text}});
        match shown(&line.to_string()).pop() {
            Some(Entry::User { raw, parts }) => {
                assert_eq!(raw, text.trim());
                parts
            }
            other => panic!("not a user's message: {other:?}"),
        }
    }

    fn parts(of: &[(Part, &str)]) -> Vec<(Part, String)> {
        of.iter().map(|(p, s)| (*p, s.to_string())).collect()
    }

    #[test]
    fn a_line_shows_messages_tool_calls_and_results() {
        let run = r#"{"type":"user","message":{"role":"user","content":"  run the tests  "}}"#;
        assert_eq!(shown(run), [user("run the tests")]);
        let assistant = r#"{"type":"assistant","message":{"content":[
            {"type":"thinking","thinking":""},
            {"type":"text","text":"Running them."},
            {"type":"tool_use","name":"Bash","input":{"command":"cargo test\nmore","description":"Run the tests"}}]}}"#;
        let call = Entry::Tool("[Bash] Run the tests".into());
        assert_eq!(shown(assistant), [Entry::Assistant("Running them.".into()), call]);
        let result = r#"{"type":"user","message":{"content":[{"type":"tool_result","content":[{"type":"text","text":"\nok. 17 passed\nmore"}]}]}}"#;
        assert_eq!(shown(result), [Entry::Result("  -> ok. 17 passed".into())]);
        let stop = r#"{"type":"user","message":{"content":[{"type":"text","text":"[Request interrupted by user]"}]}}"#;
        assert_eq!(shown(stop), [Entry::Interrupted]);
        assert!(shown(r#"{"type":"user","isMeta":true,"message":{"content":"injected"}}"#).is_empty());
        // typed during a turn and handed over at its next step, as 2.1.334 writes it
        let absorbed = r#"{"type":"attachment","attachment":{"type":"queued_command","prompt":"also this","commandMode":"prompt","origin":{"kind":"human"},"humanTurn":true}}"#;
        assert_eq!(shown(absorbed), [user("also this")]);
        let notified = r#"{"type":"attachment","attachment":{"type":"queued_command","prompt":"<task-notification>","commandMode":"task-notification","origin":{"kind":"task-notification"}}}"#;
        assert!(shown(notified).is_empty());
        assert!(shown(r#"{"type":"api-request","message":null}"#).is_empty());
        assert!(read("not json").is_none());
        // a message stays whole, a tool's line does not
        let long = "x".repeat(5000);
        let line = |kind: &str, content: Value| serde_json::json!({"type": kind, "message": {"content": content}});
        assert_eq!(shown(&line("assistant", long.clone().into()).to_string()), [Entry::Assistant(long.clone())]);
        let result = line("user", serde_json::json!([{"type": "tool_result", "content": long}]));
        assert_eq!(shown(&result.to_string()), [Entry::Result(format!("  -> {}…", "x".repeat(LINE_MAX)))]);
    }

    #[test]
    fn what_claude_code_writes_in_tags_reads_as_calls_and_outputs() {
        use Part::{Call, Failed, Output, Said, Stopped};
        let done = "<task-notification>\n<task-id>b1</task-id>\n<status>failed</status>\n\
                    <summary>Background command \"Check\" failed with exit code 101</summary>\n</task-notification>";
        assert_eq!(made_of(done), parts(&[(Failed, r#"[task] Background command "Check" failed with exit code 101"#)]));
        let agent = "<task-notification>\n<status>completed</status>\n<summary>Agent \"Review\" finished</summary>\n\
                     <result>\nFixed `a &amp;&amp; b` in Vec&lt;String&gt;.\n&lt;summary&gt;quoted&lt;/summary&gt;\n</result>\n</task-notification>";
        assert_eq!(
            made_of(agent),
            parts(&[(Call, r#"[task] Agent "Review" finished"#), (Output, "  -> Fixed `a && b` in Vec<String>.")])
        );
        let killed = "<task-notification><status>killed</status><summary>Check</summary></task-notification>";
        assert_eq!(made_of(killed), parts(&[(Stopped, "[task] Check")]));
        assert_eq!(made_of("<bash-input> git status</bash-input>"), parts(&[(Call, "! git status")]));
        let ran = "<bash-stdout> M a.rs\n M b.rs\n</bash-stdout><bash-stderr>warning: CRLF</bash-stderr>";
        assert_eq!(made_of(ran), parts(&[(Output, " M a.rs\n M b.rs"), (Failed, "warning: CRLF")]));
        // no output, no line
        assert_eq!(made_of("<bash-stdout></bash-stdout><bash-stderr></bash-stderr>"), []);
        // an output's <, > and & come escaped, and a literal &gt; as &amp;gt;
        let pushed = "<bash-stdout></bash-stdout><bash-stderr>   a..b  main -&gt; main &amp;&amp; &amp;gt;\x1b(B\x1b[m</bash-stderr>";
        assert_eq!(made_of(pushed), parts(&[(Failed, "   a..b  main -> main && &gt;")]));
        let summary = "<task-notification><status>completed</status><summary>cd a &amp;&amp; b &gt; c</summary></task-notification>";
        assert_eq!(made_of(summary), parts(&[(Call, "[task] cd a && b > c")]));
        let compact = "<command-name>/compact</command-name>\n            <command-message>compact</command-message>\n            <command-args></command-args>";
        assert_eq!(made_of(compact), parts(&[(Call, "/compact")]));
        let model = "<command-message>model</command-message>\n<command-name>/model</command-name>\n<command-args>opus</command-args>";
        assert_eq!(made_of(model), parts(&[(Call, "/model opus")]));
        let compacted = "<local-command-stdout>\x1b[2mCompacted \x1b[22m</local-command-stdout>";
        assert_eq!(made_of(compacted), parts(&[(Output, "Compacted ")]));
        // the user's own words, or tags without what they need
        for said in ["see <summary>x</summary>", "<task-notification><status>killed</status></task-notification>"] {
            assert_eq!(made_of(said), parts(&[(Said, said)]));
        }
    }

    #[test]
    fn a_reminder_reads_apart_from_its_message() {
        let summary = "Continued.\n\n<system-reminder>\n<tools-used-before-summary>Bash, Read</tools-used-before-summary>\n\
                       <n>1 < 2</n>\n</system-reminder>\nSummary: a <b> c";
        let reminder = "[reminder] tools-used-before-summary: Bash, Read\nn: 1 < 2";
        assert_eq!(
            made_of(summary),
            parts(&[(Part::Said, "Continued."), (Part::Output, reminder), (Part::Said, "Summary: a <b> c")])
        );
        // a message that names the tag holds no reminder
        let named = "also style the <system-reminder> in markdown mode";
        assert_eq!(made_of(named), parts(&[(Part::Said, named)]));
    }

    #[test]
    fn an_edit_shows_its_diff_under_its_result_secrets_hidden() {
        let edit = r#"{"type":"user","message":{"content":[{"type":"tool_result","content":"The file a.env has been updated."}]},
            "toolUseResult":{"structuredPatch":[{"oldStart":3,"oldLines":2,"newStart":3,"newLines":2,
            "lines":[" HOST=db","-API_KEY=old","+API_KEY=new1234"]}]}}"#;
        let diff = "@@ -3,2 +3,2 @@\n HOST=db\n-API_KEY=[REDACTED]\n+API_KEY=[REDACTED]";
        let updated = Entry::Result("  -> The file a.env has been updated.".into());
        assert_eq!(shown(edit), [updated, Entry::Diff(diff.into())]);
    }

    #[test]
    fn a_line_tells_what_it_asks_answers_and_took_from_the_prompt() {
        let call = read(r#"{"type":"assistant","message":{"content":[{"type":"text","text":"So:"},{"type":"tool_use","id":"toolu_1","name":"AskUserQuestion","input":{"questions":[]}}]}}"#).unwrap();
        assert_eq!(call.question, Some(("toolu_1".into(), serde_json::json!({"questions": []}))));
        assert!(call.said.is_none() && call.results.is_empty() && !call.b_images);
        let result = read(
            r#"{"type":"user","message":{"content":[{"type":"tool_result","tool_use_id":"toolu_1","content":"ok"}]}}"#,
        )
        .unwrap();
        assert_eq!((result.results, result.question, result.said), (vec!["toolu_1".to_string()], None, None));
        let sent = read(r#"{"type":"user","message":{"content":[{"type":"text","text":"[Image #1] a"},{"type":"image"},{"type":"text","text":"b"}]},"imagePasteIds":[1]}"#).unwrap();
        assert_eq!((sent.said.as_deref(), sent.b_images), (Some("[Image #1] a\nb"), true));
        // the assistant's words are not the user's
        assert!(read(r#"{"type":"assistant","message":{"content":"ok"}}"#).unwrap().said.is_none());
    }

    #[test]
    fn an_interruption_is_claude_codes_own_user_line() {
        let list = r#"{"type":"user","message":{"content":[{"type":"text","text":"[Request interrupted by user]"}]}}"#;
        assert!(is_interrupt(list));
        assert!(is_interrupt(r#"{"type":"user","message":{"content":"[Request interrupted by user for tool use]"}}"#));
        // the words quoted inside a message, or said by the assistant, are no interruption
        assert!(!is_interrupt(
            r#"{"type":"user","message":{"content":"what does [Request interrupted by user] mean?"}}"#
        ));
        assert!(!is_interrupt(&list.replace("\"user\"", "\"assistant\"")));
    }

    const TURN: &str = r#"{"type":"assistant","isSidechain":true,"message":{"model":"m","usage":{"input_tokens":2,"cache_creation_input_tokens":40,"cache_read_input_tokens":900,"output_tokens":7}}}"#;

    /// A line of `kind` written at `at`, with `rest` as its other fields.
    fn line_at(at: &str, kind: &str, rest: &str) -> String {
        format!(r#"{{"type":"{kind}","timestamp":"{at}",{rest}}}"#)
    }

    fn line(kind: &str, rest: &str) -> String {
        line_at("2026-12-02T08:14:00.000Z", kind, rest)
    }

    #[test]
    fn the_context_is_the_last_turn_s_or_what_a_compaction_left() {
        let turn = |end: &str| tail(end, false).turn;
        // input and both cache figures
        assert_eq!(turn(TURN), Some(("m".to_string(), 942)));
        assert_eq!(tail(TURN, true).turn, None, "a sidechain line is not the main context");
        assert_eq!(turn(r#"{"type":"user","message":{"usage":{}}}"#), None);
        // the model as requested
        let one_m =
            r#"{"type":"assistant","requestedModel":"m[1m]","message":{"model":"m","usage":{"input_tokens":5}}}"#;
        assert_eq!(turn(&format!("{TURN}\n{one_m}")), Some(("m[1m]".to_string(), 5)));
        // an API error is no turn
        let error = r#"{"type":"assistant","message":{"model":"<synthetic>","usage":{"input_tokens":0}}}"#;
        assert_eq!(turn(&format!("{TURN}\n{error}")), Some(("m".to_string(), 942)));
        let boundary = r#"{"type":"system","subtype":"compact_boundary","compactMetadata":{"preTokens":196166,"postTokens":21568}}"#;
        assert_eq!(turn(&format!("{TURN}\n{boundary}")), Some(("m".to_string(), 21568)));
        // a turn after it, or a message that only names it
        assert_eq!(turn(&format!("{boundary}\n{TURN}")), Some(("m".to_string(), 942)));
        let named = r#"{"type":"user","message":"what is compact_boundary?"}"#;
        assert_eq!(turn(&format!("{TURN}\n{named}")), Some(("m".to_string(), 942)));
    }

    #[test]
    fn a_turn_is_over_on_its_closing_lines_with_their_time() {
        let at = Some(UNIX_EPOCH + Duration::from_secs(1_796_199_240));
        let over = |end: &str| tail(end, true).turn_over_at;
        let main_turn = TURN.replace(r#""isSidechain":true"#, r#""isSidechain":false"#);
        for end in TURN_ENDS {
            assert_eq!(over(&line("system", &format!(r#""subtype":"{end}""#))), at, "{end}");
        }
        // a turn cut short, a terminal's slash command output: none runs either
        let interrupted =
            line("user", r#""message":{"content":[{"type":"text","text":"[Request interrupted by user]"}]}"#);
        assert_eq!(over(&interrupted), at);
        let output = line("user", r#""message":{"content":"<local-command-stdout>Compacted</local-command-stdout>"}"#);
        assert_eq!(over(&output), at);
        // the lines around the conversation, a subagent's, and one cut say nothing: the one before does
        let closed = format!("{main_turn}\n{}", line("system", r#""subtype":"turn_duration""#));
        for after in [r#"{"type":"file-history-snapshot","snapshot":{}}"#, TURN, "{cut"] {
            assert_eq!(over(&format!("{closed}\n{after}\n")), at, "{after}");
        }
        // a retry mid-turn, a prompt, a reply: a turn runs
        let retry = line("system", r#""subtype":"api_error""#);
        let prompt = line("user", r#""message":{"content":"go"}"#);
        for after in [&retry, &prompt, &main_turn] {
            assert_eq!(over(&format!("{closed}\n{after}\n")), None, "{after}");
        }
        // a closing line without a time cannot be placed before the busy status
        assert_eq!(over(&format!("{closed}\n{}", r#"{"type":"system","subtype":"turn_duration"}"#)), None);
    }

    #[test]
    fn the_last_call_is_the_one_still_running_or_the_last_one_done() {
        let at = |sec: u64| UNIX_EPOCH + Duration::from_secs(1_796_199_240 + sec);
        let line = |sec: u64, kind: &str, rest: &str| line_at(&format!("2026-12-02T08:14:{sec:02}.000Z"), kind, rest);
        let call = |sec, message: &str, id: &str, tool: &str| {
            let block = format!(r#"{{"type":"tool_use","id":"{id}","name":"{tool}","input":{{}}}}"#);
            line(sec, "assistant", &format!(r#""message":{{"id":"{message}","content":[{block}]}}"#))
        };
        let result = |sec, id: &str| {
            let block = format!(r#"{{"type":"tool_result","tool_use_id":"{id}","content":"ok"}}"#);
            line(sec, "user", &format!(r#""message":{{"content":[{block}]}}"#))
        };
        let last = |lines: &[String]| tail(&lines.join("\n"), true).call;
        let is =
            |tool: &str, made, done: Option<u64>| Some(Call { tool: tool.into(), at: at(made), done_at: done.map(at) });
        // two calls of one message, the second one done first
        let mut lines = vec![call(1, "m1", "a", "Bash"), call(2, "m1", "b", "Read")];
        assert_eq!(last(&lines), is("Read", 2, None));
        lines.push(result(3, "b"));
        assert_eq!(last(&lines), is("Bash", 1, None));
        lines.push(result(9, "a"));
        assert_eq!(last(&lines), is("Read", 2, Some(9)));
        // words after them, the lines around the conversation and a subagent's change nothing
        lines.push(line(10, "assistant", r#""message":{"id":"m2","content":[{"type":"text","text":"Done."}]}"#));
        lines.push(r#"{"type":"mode"}"#.into());
        lines.push(call(11, "s1", "s", "Grep").replacen('{', r#"{"isSidechain":true,"#, 1));
        assert_eq!(last(&lines), is("Read", 2, Some(9)));
        // the next message's call, never answered, is over at the next prompt
        lines.push(call(12, "m3", "c", "Edit"));
        assert_eq!(last(&lines), is("Edit", 12, None));
        assert_eq!(tail(&lines.join("\n"), false).call, None, "a subagent's own transcript");
        lines.push(line(20, "user", r#""message":{"content":"go on"}"#));
        assert_eq!(last(&lines), None);
    }

    #[test]
    fn a_timestamp_reads_as_utc() {
        let time = |at: &str| tail(&line_at(at, "system", r#""subtype":"turn_duration""#), true).turn_over_at;
        assert_eq!(time("1970-01-01T00:00:00.000Z"), Some(UNIX_EPOCH));
        let ms = |s: u64, ms: u64| Some(UNIX_EPOCH + Duration::from_millis(s * 1000 + ms));
        assert_eq!(time("2026-12-02T08:14:00.250Z"), ms(1_796_199_240, 250));
        // a leap day, and a timestamp with no fraction
        assert_eq!(time("2024-02-29T00:00:00Z"), ms(1_709_164_800, 0));
        assert_eq!(time("2026-12-02 08:14"), None);
    }
}
