//! Live transcripts in their panel, at the bottom or at the right: each followed
//! transcript in a cell of a balanced grid filled from the top-left, read as it grows.

use std::collections::{HashSet, VecDeque};
use std::fs::File;
use std::io::{Read, Seek, SeekFrom};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::mpsc::{self, Receiver, TryRecvError};
use std::time::Duration;

use eframe::egui::{
    Align, Button, Color32, Event, Frame, Id, Image, InnerResponse, Key, KeyboardShortcut, Label, Layout, Margin,
    Modifiers, OutputCommand, Rect, Response, RichText, ScrollArea, Sense, Shape, StrokeKind, TextEdit, TextStyle, Ui,
    UiBuilder, ViewportCommand, pos2, style::ScrollAnimation, text::TextWrapping, vec2,
};
use egui_commonmark::CommonMarkCache;
use serde_json::Value;

use crate::claude::{self, Compaction, INTERRUPT, Session, WAITING_QUESTION};
use crate::graph::COMPACTING_AUTO;
use crate::marks::Mark;
use crate::paste::Pasted;
use crate::sample::Snapshot;
use crate::tree::Item;
use crate::{act, ask, marks, redact};

/// Bytes read from the end of a transcript when it starts being followed.
/// shortcut: a single line longer than this at the end (an API request
/// blob) leaves the cell empty until the next turn is written.
const START: u64 = 1 << 20;
/// Entries kept per transcript: the oldest go first.
const KEEP: usize = 400;
/// Characters kept of a tool call's or result's line; a message stays whole.
const LINE_MAX: usize = 200;
/// Seconds between two checks of a followed transcript for growth.
const POLL: f64 = 0.5;
/// Seconds a session started from a cell says "starting" before it shows in
/// a sample; past them, never seen, it counts as ended.
const STARTING: f64 = 30.0;
/// How long before a session started waiting its question may have been
/// saved by the hook, which runs just before the dialog opens.
const SAVED_SLACK: Duration = Duration::from_secs(60);
/// Seconds the queued messages wait after an image's path is pasted into
/// the session's prompt: Claude Code reads the file meanwhile, and an Enter
/// typed sooner sends the message without it. The README gives it too.
/// shortcut: a guess, not a check that the image arrived; raise it if images go missing.
const ATTACHING: f64 = 3.0;
/// Seconds between two tries of a queue that failed to go; in the README too.
const RETRY: f64 = 2.0;
/// Seconds from its send after which a sent message its transcript does not
/// have goes, once its session is idle or gone; in the README too. Longer
/// than the 2 s between two readings of the session's status
/// (`sample::INTERVAL`), which says busy once the session takes the message.
const SETTLE: f64 = 10.0;
const TOOL: Color32 = Color32::from_rgb(120, 170, 230);
const ALERT: Color32 = Color32::from_rgb(210, 70, 70);
/// An interruption, the state of a cell whose subject was interrupted or is
/// compacting, and a task stopped or killed.
const MARK: Color32 = Color32::from_rgb(235, 130, 45);
const RUNNING: Color32 = Color32::from_rgb(80, 200, 120);
const IDLE: Color32 = Color32::from_rgb(130, 130, 130);
/// A diff's added line; a removed one is ALERT.
const ADDED: Color32 = Color32::from_rgb(110, 190, 110);
/// The fill of the user's chat bubbles in Markdown mode, at the right, and of
/// the assistant's, at the left.
const USER_BUBBLE: Color32 = Color32::from_rgb(38, 68, 110);
const CLAUDE_BUBBLE: Color32 = Color32::from_gray(44);
/// The widest a bubble grows, as a share of its cell's width.
const BUBBLE_SHARE: f32 = 0.85;
/// Rows a user's message shows until its toggle shows it whole.
const SHRUNK_ROWS: usize = 3;
/// About the rows of text the prompt grows to before it scrolls: its frame's
/// margin takes a few points of them.
const PROMPT_ROWS: f32 = 8.0;

/// What one entry of a transcript is.
#[derive(Clone, Copy, Debug, PartialEq)]
enum Kind {
    User,
    Assistant,
    Tool,
    Result,
    /// A turn cut short: Claude Code's own line, not the user's words.
    Interrupted,
    /// The change an edit made, under its result: in Markdown mode only.
    Diff,
}

/// One transcript followed in the panel.
pub struct Watch {
    /// Unique to this following: one closed then followed again scrolls anew.
    id: u64,
    pub title: String,
    pub path: PathBuf,
    /// Bytes read so far; none before the first read.
    offset: Option<u64>,
    /// The start of a line not yet written in full.
    rest: Vec<u8>,
    /// The first line read is cut by the start of the read: skip it.
    b_skip_first: bool,
    entries: VecDeque<(Kind, String)>,
    /// How many entries have left the front of `entries` (past `KEEP`, or
    /// cleared by a read from the tail): plus an entry's index, a number that
    /// stays the same while it is kept.
    dropped: u64,
    /// Whether the assistant's messages show as formatted Markdown, and what
    /// Claude Code wrote in tags (task notifications, commands) like tool
    /// calls, rather than raw.
    b_markdown: bool,
    /// The user's messages shown whole rather than shrunk to `SHRUNK_ROWS`,
    /// by their entry's number (`dropped` plus its index) and their part's
    /// in that entry: a message split around reminders shows in several bubbles.
    whole: HashSet<(u64, usize)>,
    /// Whether the view follows the transcript's end: a scroll that leaves
    /// the end turns it off, one that reaches it turns it on.
    b_autoscroll: bool,
    /// Whether the view was at the end at the last frame.
    b_at_end: bool,
    /// Go to the end exactly at the next frame: egui sticks to the end only
    /// from there, not from a scroll that stopped a fraction short of it.
    b_jump: bool,
    /// egui_commonmark's cache, shared by the cell's messages; their tables
    /// and code blocks keep their state in egui's memory, under each
    /// message's scope.
    markdown: CommonMarkCache,
    /// When it was last checked, in egui time.
    checked: f64,
    error: Option<String>,
    /// How its session or subagent ended, once it left the graph.
    gone: Option<&'static str>,
    /// The text of its prompt, not queued yet.
    prompt: String,
    /// The prompt's height at the last frame, which the entries above leave room for.
    prompt_height: f32,
    /// Messages queued from its prompt, not submitted to the session yet
    /// (`in_prompt` of them may sit in its prompt): they go together, each on
    /// a new line, once no dialog is open.
    queued: Vec<String>,
    /// How many of `queued` are in the session's prompt already, their Enter
    /// not typed: a dialog opened in between, most likely.
    in_prompt: usize,
    /// What each delivery typed into the session with its Enter (its queued
    /// messages, each on a new line), and when, in egui time: shown under its
    /// entries until its transcript has it, or until `SETTLE` has passed and
    /// its session is idle or gone.
    sent: Vec<(String, f64)>,
    /// The images pasted into its prompt (Ctrl+V of a screenshot), shown
    /// beside Send until their message goes.
    images: Vec<Pasted>,
    /// When the last image's path was pasted into the session's prompt, in egui time.
    pasted_at: f64,
    /// When typing what waits last failed, in egui time.
    failed_at: f64,
    /// Why the last Ctrl+V of an image, the last typing into its terminal, or
    /// the last click on a link failed.
    send_error: Option<String>,
    /// A question Claude asks that the transcript has not answered yet.
    asked: Option<ask::Asked>,
    /// The id of the last question the transcript answered: the hook's copy
    /// of it may stay on disk.
    done: Option<String>,
    /// The id of the question the hook saved as the session's current wait
    /// began: the one its terminal shows.
    fresh: Option<String>,
    /// A new session's folder being picked: the cell shows that instead.
    launch: Option<Launch>,
    /// A session this cell started: its id, by which it is found until its
    /// transcript is (written once the first message is), and when, in egui time.
    launched: Option<(String, f64)>,
    /// Its prompt has the keyboard focus: the graph outlines its tree.
    pub b_focused: bool,
    /// Give its prompt the focus at the next frame: its box was clicked.
    pub b_focus: bool,
}

/// The folder of a new session, picked in its cell before Claude starts there.
#[derive(Default)]
struct Launch {
    folder: String,
    /// Windows' folder dialog, open in a thread of its own: what it picked,
    /// None on Cancel.
    picking: Option<Receiver<Result<Option<PathBuf>, String>>>,
    error: Option<String>,
}

impl Watch {
    pub fn new(title: String, path: PathBuf) -> Self {
        static NEXT: AtomicU64 = AtomicU64::new(0);
        Watch {
            id: NEXT.fetch_add(1, Ordering::Relaxed),
            title,
            path,
            offset: None,
            rest: Vec::new(),
            b_skip_first: false,
            entries: VecDeque::new(),
            dropped: 0,
            b_markdown: true,
            whole: HashSet::new(),
            b_autoscroll: true,
            b_at_end: true,
            b_jump: false,
            markdown: CommonMarkCache::default(),
            checked: f64::NEG_INFINITY,
            error: None,
            gone: None,
            prompt: String::new(),
            prompt_height: 0.0,
            queued: Vec::new(),
            in_prompt: 0,
            sent: Vec::new(),
            images: Vec::new(),
            pasted_at: f64::NEG_INFINITY,
            failed_at: f64::NEG_INFINITY,
            send_error: None,
            asked: None,
            done: None,
            fresh: None,
            launch: None,
            launched: None,
            b_focused: false,
            b_focus: false,
        }
    }

    /// Whether box `i` of `s` stands for it: its session's process, or its subagent.
    pub fn is_box(&self, s: &Snapshot, i: usize) -> bool {
        match s.nodes[i].item {
            Item::Agent(a) => self.has_path() && s.agents[a].path == self.path,
            Item::Proc(p) => s.sessions.get(&s.procs[p].pid).is_some_and(|ss| self.is_its(ss)),
        }
    }

    /// A cell to pick a folder in, then start a new session there.
    pub fn launcher() -> Self {
        Watch { launch: Some(Launch::default()), ..Watch::new("New Claude session".into(), PathBuf::new()) }
    }

    /// Whether its transcript is known: a session it started has none until its first message.
    pub fn has_path(&self) -> bool {
        !self.path.as_os_str().is_empty()
    }

    /// Whether `ss` writes its transcript, or is the session it started.
    fn is_its(&self, ss: &Session) -> bool {
        (self.has_path() && ss.transcript.as_ref() == Some(&self.path))
            || self.launched.as_ref().is_some_and(|(id, _)| *id == ss.id)
    }

    /// The question the hook saved for `ss`, while it waits on one: a
    /// terminal session writes it into its transcript only once answered.
    fn check_saved(&mut self, ss: &Session) {
        if ss.status != "waiting" || ss.waiting_for != WAITING_QUESTION {
            return;
        }
        // saved as this wait began, not left by an earlier question
        let fresh =
            ask::saved(&ss.id).filter(|(at, a)| *at + SAVED_SLACK >= ss.since && self.done.as_ref() != Some(&a.id));
        if let Some((_, a)) = fresh {
            self.fresh = Some(a.id.clone());
            if self.asked.as_ref().is_none_or(|q| q.id != a.id) {
                self.asked = Some(a);
            }
        }
    }

    /// The session writing this transcript: its PID, its process's start and
    /// its session file; or why there is none.
    fn session<'s>(&self, snap: Option<&'s Snapshot>) -> Result<(u32, u64, &'s Session), &'static str> {
        let s = snap.ok_or("reading the sessions…")?;
        if s.agents.iter().any(|a| a.path == self.path) {
            return Err("a subagent takes no prompt: write to its session");
        }
        let gone = "no running session writes this transcript";
        let (&pid, ss) = s.sessions.iter().find(|(_, ss)| self.is_its(ss)).ok_or(gone)?;
        let p = s.procs.iter().find(|p| p.pid == pid).ok_or(gone)?;
        Ok((pid, p.start, ss))
    }

    /// The PID and start of the session its prompt types into now, idle or
    /// busy, or why it takes nothing now.
    fn target(&self, snap: Option<&Snapshot>) -> Result<(u32, u64), &'static str> {
        let (pid, start, ss) = self.session(snap)?;
        ss.takes_messages().map(|()| (pid, start))
    }

    /// Whether its prompt can queue for its session, whatever its status, or why not.
    fn reachable(&self, snap: Option<&Snapshot>) -> Result<(), &'static str> {
        self.session(snap)?.2.has_prompt()
    }

    /// Whether messages or images wait to be typed.
    fn b_waiting(&self) -> bool {
        !self.queued.is_empty() || self.images.iter().any(|p| !p.b_typed)
    }

    /// Drops what is not typed into the session yet. Once only the Enter of
    /// typed messages is left, drops those too: their text stays in the
    /// terminal's prompt, to send or clear there.
    fn drop_queued(&mut self) {
        let kept = if self.in_prompt < self.queued.len() { self.in_prompt } else { 0 };
        self.queued.truncate(kept);
        self.in_prompt = kept;
        self.images.retain(|p| p.b_typed);
    }

    /// Types what waits into `target`, the session at its prompt, with
    /// `paste` (`act::paste`): the paths of the images not pasted yet at
    /// once, then the queued messages and Enter, `ATTACHING` seconds after
    /// the last image. A failed try waits `RETRY` seconds for the next, and
    /// types again only what did not go.
    fn deliver(
        &mut self,
        now: f64,
        target: Result<(u32, u64), &'static str>,
        mut paste: impl FnMut(u32, u64, &[String], bool) -> Result<(), (usize, String)>,
    ) {
        let Ok((pid, start)) = target else {
            return;
        };
        if now - self.failed_at < RETRY {
            return;
        }
        let paths: Vec<String> =
            self.images.iter().filter(|p| !p.b_typed).map(|p| p.path.display().to_string()).collect();
        let result = if !paths.is_empty() {
            let result = paste(pid, start, &paths, false);
            let n = result.as_ref().map_or_else(|e| e.0, |_| paths.len());
            self.images.iter_mut().filter(|p| !p.b_typed).take(n).for_each(|p| p.b_typed = true);
            if n > 0 {
                self.pasted_at = now;
            }
            result
        } else if !self.queued.is_empty() && now - self.pasted_at >= ATTACHING {
            let rest = self.queued[self.in_prompt..].join("\n");
            let text = match self.in_prompt {
                // only the Enter is left
                n if n == self.queued.len() => String::new(),
                // below the messages already in the prompt
                n if n > 0 => format!("\n{rest}"),
                // apart from the [Image #N] placeholders pasted before it
                _ if !self.images.is_empty() => format!(" {rest}"),
                _ => rest,
            };
            let result = paste(pid, start, std::slice::from_ref(&text), true);
            match &result {
                Ok(()) => {
                    self.sent.push((self.queued.join("\n"), now));
                    self.queued.clear();
                    self.images.clear();
                    self.in_prompt = 0;
                }
                // the text went into the prompt, its Enter did not
                Err((n, _)) if *n > 0 && !text.is_empty() => self.in_prompt = self.queued.len(),
                Err(_) => {}
            }
            result
        } else {
            return;
        };
        self.send_error = result.err().map(|e| e.1);
        if self.send_error.is_some() {
            self.failed_at = now;
        }
    }

    /// What its session or subagent is doing, for its cell's title, and in
    /// which color: as the graph has it, or how it ended once it left.
    fn state(&mut self, snap: Option<&Snapshot>, now: f64) -> (String, Color32) {
        let live = snap.and_then(|s| {
            let agent = s.agents.iter().find(|a| a.path == self.path).map(|a| {
                if a.b_interrupted { ("interrupted".to_string(), MARK) } else { ("running".to_string(), RUNNING) }
            });
            agent.or_else(|| {
                let ss = s.sessions.values().find(|ss| self.is_its(ss))?;
                Some(match (ss.compaction, ss.status.as_str()) {
                    (Some(Compaction::Manual), _) => ("compacting".to_string(), MARK),
                    (Some(Compaction::Auto), _) => ("compacting".to_string(), COMPACTING_AUTO),
                    (None, "idle") => (ss.status.clone(), IDLE),
                    _ => (ss.status.clone(), RUNNING),
                })
            })
        });
        if let Some(found) = live {
            // a resumed subagent comes back
            self.gone = None;
            // seen running: once gone, it ended
            if let Some(l) = &mut self.launched {
                l.1 = f64::NEG_INFINITY;
            }
            return found;
        }
        // Windows Terminal, PowerShell, then Claude Code, then the next sample
        if self.launched.as_ref().is_some_and(|(_, at)| now - at < STARTING) {
            return ("starting".to_string(), IDLE);
        }
        let gone = *self.gone.get_or_insert_with(|| {
            if self.entries.back().is_some_and(|e| e.0 == Kind::Interrupted) {
                "interrupted"
            } else if claude::is_finished(&self.path) {
                "finished"
            } else {
                "ended"
            }
        });
        (gone.to_string(), if gone == "interrupted" { MARK } else { IDLE })
    }

    /// Reads what the transcript gained, at most every `POLL` seconds, after
    /// the question the hook saved for `session`.
    fn poll(&mut self, now: f64, session: Option<&Session>) {
        if now - self.checked < POLL {
            return;
        }
        self.checked = now;
        self.fresh = None;
        if let Some(ss) = session {
            self.check_saved(ss);
        }
        // a session started here has no transcript before its first message
        if self.has_path() {
            self.error = self.read().err().map(|e| format!("cannot read the transcript: {e}"));
        }
    }

    fn read(&mut self) -> std::io::Result<()> {
        let mut file = File::open(&self.path)?;
        let len = file.metadata()?.len();
        let from = match self.offset {
            Some(at) if at <= len && len - at <= START => at,
            // the first read, a file rewritten shorter, or one that grew by more than
            // START while the window was not drawn (minimized): from its tail again,
            // rather than parse it all in one frame
            _ => {
                self.rest.clear();
                self.dropped += self.entries.len() as u64;
                self.entries.clear();
                let at = len.saturating_sub(START);
                self.b_skip_first = at > 0;
                at
            }
        };
        file.seek(SeekFrom::Start(from))?;
        let mut added = Vec::new();
        file.take(len - from).read_to_end(&mut added)?;
        self.offset = Some(from + added.len() as u64);
        self.rest.extend_from_slice(&added);
        let Some(end) = self.rest.iter().rposition(|&b| b == b'\n') else {
            return Ok(());
        };
        let done: Vec<u8> = self.rest.drain(..=end).collect();
        let text = String::from_utf8_lossy(&done);
        let mut lines = text.lines();
        if std::mem::take(&mut self.b_skip_first) {
            lines.next();
        }
        for v in lines.filter_map(|l| serde_json::from_str::<Value>(l).ok()) {
            let added = entries_of(&v);
            if added.iter().any(|e| e.0 == Kind::User)
                && let Some((_, content)) = message(&v)
            {
                // whole words: a short message ("ok") is not one inside another word
                let said = format!(" {} ", words(&result(content)));
                let held = |s: &(String, f64)| match words(&s.0) {
                    // a message of images alone
                    w if w.is_empty() => said.contains("[Image #"),
                    w => said.contains(&format!(" {w} ")),
                };
                // Claude Code joins the messages queued during a turn into one:
                // the newest sent message the line holds goes, and the older ones, taken before it
                if let Some(i) = self.sent.iter().rposition(held) {
                    self.sent.drain(..=i);
                }
            }
            self.entries.extend(added);
            // a message went with images pasted into the prompt, from here or its terminal
            // shortcut: a re-read from the tail replays old lines, and drops thumbnails still in the prompt
            if v["imagePasteIds"].as_array().is_some_and(|ids| !ids.is_empty()) {
                self.images.retain(|p| !p.b_typed);
            }
            if let Some(a) = ask::asked(&v) {
                // the call already shown, from the hook or read again, keeps what is picked
                if self.asked.as_ref().is_none_or(|q| q.id != a.id) && self.done.as_ref() != Some(&a.id) {
                    self.asked = Some(a);
                }
            } else if let Some(a) = self.asked.take_if(|a| ask::answers(&v, &a.id)) {
                // a session's transcript is <session id>.jsonl
                if let Some(session) = self.path.file_stem().and_then(|s| s.to_str()) {
                    ask::forget(session, &a.id);
                }
                self.done = Some(a.id);
            }
        }
        let extra = self.entries.len().saturating_sub(KEEP);
        self.dropped += extra as u64;
        self.entries.drain(..extra);
        Ok(())
    }
}

/// The entries of one transcript line worth reading: the messages of the
/// user and of the assistant, the tool calls and the first line of their
/// results. Bookkeeping lines (API requests, modes, snapshots) give none.
#[cfg(test)]
fn entries(line: &str) -> Vec<(Kind, String)> {
    serde_json::from_str::<Value>(line).map_or_else(|_| Vec::new(), |v| entries_of(&v))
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

/// `s` with each run of white space as one space, ends trimmed: a message's
/// line breaks may come back as `\r\n`.
fn words(s: &str) -> String {
    s.split_whitespace().collect::<Vec<_>>().join(" ")
}

/// The entries of one transcript line, parsed.
fn entries_of(v: &Value) -> Vec<(Kind, String)> {
    let Some((b_user, content)) = message(v) else {
        return Vec::new();
    };
    // text Claude Code injects, never shown in its own window either
    if v["isMeta"].as_bool() == Some(true) {
        return Vec::new();
    }
    let said = |s: &str| match s.trim() {
        "" => None,
        s if b_user && s.starts_with(INTERRUPT) => Some((Kind::Interrupted, "— interrupted —".to_string())),
        s if b_user => Some((Kind::User, s.to_string())),
        s => Some((Kind::Assistant, s.to_string())),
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
                Some((Kind::Tool, format!("[{name}] {}", first_line(summary(&b["input"])))))
            }
            "tool_result" => Some((Kind::Result, format!("  -> {}", first_line(&result(&b["content"]))))),
            _ => None,
        })
        .collect();
    entries.extend(patch(v).map(|p| (Kind::Diff, p)));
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

/// A user message split around the `<system-reminder>` blocks Claude Code adds
/// to it (the tools used before a compaction's summary): each part with
/// whether it is a reminder, shown as `[reminder]` and its text; none without a
/// whole block.
fn reminders(text: &str) -> Option<Vec<(String, bool)>> {
    const OPEN: &str = "<system-reminder>";
    const CLOSE: &str = "</system-reminder>";
    let mut parts = Vec::new();
    let mut rest = text;
    while let Some(start) = rest.find(OPEN)
        && let Some(end) = rest[start..].find(CLOSE).map(|e| start + e)
    {
        parts.push((rest[..start].trim().to_string(), false));
        parts.push((format!("[reminder] {}", labeled(rest[start + OPEN.len()..end].trim())), true));
        rest = &rest[end + CLOSE.len()..];
    }
    parts.push((rest.trim().to_string(), false));
    (parts.len() > 1).then(|| parts.into_iter().filter(|p| !p.0.is_empty()).collect())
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
fn result(content: &Value) -> String {
    match content {
        Value::String(s) => s.clone(),
        Value::Array(blocks) => blocks.iter().filter_map(|b| b["text"].as_str()).collect::<Vec<_>>().join("\n"),
        _ => String::new(),
    }
}

/// What Claude Code wrote in tags as a user message, as lines to show like a
/// tool call and its result, each with its color (`weak` for an output); none
/// for another message, or one without the tag it needs:
/// - a background task's end: `[task]` and its `<summary>`, in a tool call's
///   color when completed, red when failed, orange otherwise (stopped,
///   killed), then the first line of an agent's `<result>`;
/// - a `!` command: `! <bash-input>`, then, in the next message, its output,
///   what it wrote to stderr in red; an empty output gives no line;
/// - a slash command: its `<command-name>` and `<command-args>`, then, in the
///   next message, its output.
fn tagged(text: &str, weak: Color32) -> Option<Vec<(String, Color32)>> {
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
        let color = match tag("status").map(str::trim) {
            Some("completed") => TOOL,
            Some("failed") => ALERT,
            _ => MARK,
        };
        let mut lines = vec![(format!("[task] {}", unescape(tag("summary")?.trim())), color)];
        lines.extend(tag("result").map(|r| (format!("  -> {}", first_line(&unescape(r))), weak)));
        lines
    } else if text.starts_with("<bash-input>") {
        vec![(format!("! {}", tag("bash-input")?.trim()), TOOL)]
    } else if text.starts_with("<bash-stdout>") {
        let stdout = unescape(&output("bash-stdout")?);
        let stderr = output("bash-stderr").map(|s| unescape(&s)).unwrap_or_default();
        [(stdout, weak), (stderr, ALERT)].into_iter().filter(|o| !o.0.is_empty()).collect()
    } else if text.starts_with("<command-") {
        // its name first or its message first, by Claude Code's version
        let line = format!("{} {}", tag("command-name")?.trim(), tag("command-args").unwrap_or("").trim());
        vec![(line.trim_end().to_string(), TOOL)]
    } else if text.starts_with("<local-command-stdout>") {
        vec![(output("local-command-stdout")?, weak)]
    } else {
        return None;
    };
    Some(lines)
}

/// `s` without the terminal codes a command's output keeps in the transcript:
/// its colors (`\x1b[2m`) and its character sets (`\x1b(B`, from `tput sgr0`);
/// another escape loses its ESC and the character after it.
fn plain(s: &str) -> String {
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

/// Columns and rows of the balanced grid for `n` cells: as many columns as
/// rows, or one more; one more row instead in an area taller than wide (`b_tall`).
fn grid(n: usize, b_tall: bool) -> (usize, usize) {
    let long = (n as f64).sqrt().ceil().max(1.0) as usize;
    let short = n.div_ceil(long).max(1);
    if b_tall { (short, long) } else { (long, short) }
}

/// Cell `i` of a grid of `cols` by `rows` equal cells over `area`, row by
/// row from the top-left.
fn cell(area: Rect, i: usize, cols: usize, rows: usize) -> Rect {
    let size = vec2(area.width() / cols as f32, area.height() / rows as f32);
    Rect::from_min_size(area.min + vec2((i % cols) as f32 * size.x, (i / cols) as f32 * size.y), size)
}

/// The prompt at the bottom of a cell: Enter (either one) or Send queues its
/// text, Shift+Enter breaks its line, and Ctrl+V of an
/// image (a screenshot) queues its image. Each image's path goes into
/// the session's prompt as soon as no dialog is open in its terminal (idle
/// or busy); the queued messages follow, as the rest of that message.
fn prompt(ui: &mut Ui, w: &mut Watch, snap: Option<&Snapshot>) {
    let reach = w.reachable(snap);
    let target = w.target(snap);
    if w.b_waiting() {
        ui.horizontal(|ui| {
            let drop = "Drop the queued messages and images not typed into the session yet; once only \
                        the Enter is left, that too: what is typed stays in the terminal's prompt";
            if ui.small_button("×").on_hover_text(drop).clicked() {
                w.drop_queued();
            }
            let mut parts: Vec<String> = w.queued.iter().filter(|q| !q.is_empty()).cloned().collect();
            match w.images.iter().filter(|p| !p.b_typed).count() {
                0 => {}
                1 => parts.push("1 image".into()),
                n => parts.push(format!("{n} images")),
            }
            ui.add(Label::new(RichText::new(format!("queued: {}", parts.join(" · "))).weak()).truncate())
                .on_hover_text(format!(
                    "Once no dialog is open in the session's terminal (idle or busy), the images go \
                     into it, then the messages, together, each on a new line, {ATTACHING} s after the last image"
                ));
        });
        // a minimized window gets no frame: keep painting until the queue has gone
        ui.ctx().send_viewport_cmd(ViewportCommand::RequestPaintWhileHidden);
    }
    let row = ui.spacing().interact_size.y;
    // Send and the thumbnails at the bottom, beside the prompt's last row
    let size = vec2(ui.available_width(), w.prompt_height.max(row));
    ui.allocate_ui_with_layout(size, Layout::right_to_left(Align::Max), |ui| {
        let send = ui.add_enabled(reach.is_ok(), Button::new("Send"));
        let send = match reach {
            Err(why) => send.on_disabled_hover_text(why),
            Ok(()) => send,
        };
        // right to left: the first one pasted ends up leftmost
        for p in w.images.iter().rev() {
            let (tint, state) = match p.b_typed {
                true => (Color32::WHITE, "In the session's prompt, to go with the next message"),
                false => (Color32::GRAY, "Queued: pasted into the session's prompt once no dialog is open"),
            };
            ui.add(Image::new(&p.tex).max_height(row).tint(tint)).on_hover_ui(|ui| {
                ui.label(state);
                ui.add(Image::new(&p.tex).max_size(vec2(480.0, 360.0)));
            });
        }
        // its own state, whichever cell it moves to
        let id = ui.make_persistent_id(("prompt", w.id));
        // its box was clicked: before the field is drawn, so it draws its caret at once
        if std::mem::take(&mut w.b_focus) {
            ui.memory_mut(|m| m.request_focus(id));
        }
        // focused before this frame: lost_focus() stays true a frame after a Tab away
        let b_focus = ui.memory(|m| m.has_focus(id));
        let b_enter = b_focus && ui.input(|i| i.events.iter().any(sends));
        // egui's paste of a clipboard holding an image and no text
        let image = ui.input(|i| {
            i.events.iter().find_map(|e| match e {
                Event::PasteImage(image) if b_focus => Some(image.clone()),
                _ => None,
            })
        });
        let hint = match (reach, target) {
            (Err(why), _) => why,
            (Ok(()), Err(_)) => "Prompt for the session: Enter queues it until the session takes messages",
            (Ok(()), Ok(_)) => "Prompt for the session: Enter sends it",
        };
        let edit = TextEdit::multiline(&mut w.prompt)
            .id(id)
            .desired_rows(1)
            .desired_width(f32::INFINITY)
            .return_key(KeyboardShortcut::new(Modifiers::SHIFT, Key::Enter))
            .hint_text(hint);
        let max = PROMPT_ROWS * ui.text_style_height(&TextStyle::Body);
        // the minimum too: else the row's height, last frame's, caps it, and 64 points at least.
        // Top down: the row's layout, bottom-aligned, would put the field at the bottom of
        // that minimum, under the cell's edge
        let field = ui
            .with_layout(Layout::top_down(Align::Min), |ui| {
                ScrollArea::vertical()
                    .id_salt(("prompt", w.id))
                    .max_height(max)
                    .min_scrolled_height(max)
                    .show(ui, |ui| ui.add(edit))
            })
            .inner;
        // as egui shrinks it to its text: its output's inner_rect is its size before that
        let height = field.content_size.y.min(field.inner_rect.height());
        // a line more or less: the entries above give or take the room in this frame
        if height != w.prompt_height {
            w.prompt_height = height;
            ui.request_discard("the prompt's height changed");
        }
        let edit = field.inner;
        if edit.changed() {
            w.send_error = None;
        }
        w.b_focused = edit.has_focus();
        if let Some(image) = image {
            w.send_error = match reach {
                Err(why) => Some(why.into()),
                Ok(()) => Pasted::new(ui.ctx(), image).map(|p| w.images.push(p)).err(),
            };
        }
        let text = w.prompt.trim();
        // a message of images alone is an empty line
        if (send.clicked() || b_enter)
            && reach.is_ok()
            && (!text.is_empty() || (w.queued.is_empty() && !w.images.is_empty()))
        {
            w.queued.push(text.to_string());
            w.prompt.clear();
            w.send_error = None;
        }
    });
    w.deliver(ui.input(|i| i.time), target, act::paste);
}

/// Whether `e` is an Enter that sends the prompt: not Shift+Enter, which
/// breaks its line.
fn sends(e: &Event) -> bool {
    matches!(e, Event::Key { key: Key::Enter, pressed: true, modifiers, .. } if !modifiers.shift)
}

/// A chat bubble's frame, filled with `fill`.
fn bubble(fill: Color32) -> Frame {
    Frame::new().fill(fill).corner_radius(10).inner_margin(Margin::symmetric(10, 6))
}

/// `text` in a bubble at the right of `ui`, as wide as its text wrapped to
/// `BUBBLE_SHARE` of the row, the text at the bubble's left; whole, or
/// shrunk to its first `SHRUNK_ROWS` rows, with the links and copy buttons of
/// its `marks`. Returns the bubble (its text's response inside), and whether
/// the text is longer than those rows.
fn user_bubble(
    ui: &mut Ui,
    text: RichText,
    marks: &[Mark],
    fill: Color32,
    b_whole: bool,
) -> (InnerResponse<Response>, bool) {
    let frame = bubble(fill);
    let pad = frame.total_margin().sum();
    let row = ui.available_rect_before_wrap();
    // a button may follow the last character of the longest row
    let room = if marks.is_empty() { 0.0 } else { marks::BUTTON };
    let wrap = (row.width() * BUBBLE_SHARE - pad.x - room).max(20.0);
    let rows = if b_whole { usize::MAX } else { SHRUNK_ROWS };
    let galley = marks::layout(ui, text, marks, TextWrapping { max_rows: rows, ..TextWrapping::wrap_at_width(wrap) });
    let b_long = galley.elided || galley.rows.len() > SHRUNK_ROWS;
    let inner = galley.size().x + room;
    let width = inner + pad.x;
    let rect = Rect::from_min_size(pos2(row.right() - width, row.top()), vec2(width, row.height()));
    let content = |ui: &mut Ui| {
        ui.set_min_width(inner);
        marks::show(ui, galley, marks)
    };
    let shown = ui.scope_builder(UiBuilder::new().max_rect(rect), |ui| frame.show(ui, content)).inner;
    (shown, b_long)
}

/// A user's message in its bubble, numbered `n` (its entry's number, then
/// its part's), shown whole while `whole` holds `n`, with a toggle at its
/// left, when it is longer than `SHRUNK_ROWS`, that adds or removes `n`.
/// Returns the bubble's place.
fn user_message(ui: &mut Ui, text: &str, n: (u64, usize), whole: &mut HashSet<(u64, usize)>) -> Rect {
    let b_whole = whole.contains(&n);
    let color = ui.visuals().strong_text_color();
    let (shown, b_long) = user_bubble(ui, RichText::new(text).color(color), &marks::scan(text).0, USER_BUBBLE, b_whole);
    let at = shown.response.rect;
    if b_long {
        let (label, hover) = if b_whole { ("▴", "Shrink this message") } else { ("▾", "Show the whole message") };
        let side = ui.spacing().interact_size.y;
        let left = at.left() - ui.spacing().item_spacing.x - side;
        // beside the bubble, in the room it leaves: no row of its own
        let place = UiBuilder::new().max_rect(Rect::from_min_size(pos2(left, at.top()), vec2(side, side)));
        if ui.new_child(place).add(Button::new(label).small()).on_hover_text(hover).clicked() && !whole.remove(&n) {
            whole.insert(n);
        }
    }
    at
}

/// The user's last message above `view`, `text`, shrunk, pinned at its top on a
/// strip that hides the entries scrolled under it and takes their clicks.
fn pinned(ui: &mut Ui, view: Rect, text: &str) {
    let mut ui = ui.new_child(UiBuilder::new().max_rect(view).layout(Layout::top_down(Align::Min)));
    ui.shrink_clip_rect(view);
    let strip = ui.painter().add(Shape::Noop);
    let color = ui.visuals().strong_text_color();
    // no links nor buttons: the strip takes the clicks
    let (shown, _) = user_bubble(&mut ui, RichText::new(text).color(color), &[], USER_BUBBLE, false);
    let bottom = shown.response.rect.bottom() + ui.spacing().item_spacing.y;
    let rect = Rect::from_min_max(view.min, pos2(view.max.x, bottom));
    ui.painter().set(strip, Shape::rect_filled(rect, 0.0, ui.visuals().panel_fill));
    ui.painter().hline(rect.x_range(), bottom, ui.visuals().widgets.noninteractive.bg_stroke);
    // over the entries' widgets under it: a click there would toggle a message or answer a question
    let hover = "Your last message whose top is scrolled above the view";
    ui.interact(rect, ui.scope_id().with("pinned"), Sense::click()).on_hover_text(hover);
}

/// The cell of a new session: its folder, typed or picked in Windows'
/// dialog, then Start, after which the cell follows that session. Returns
/// whether its × was clicked.
fn launcher(ui: &mut Ui, w: &mut Watch, now: f64) -> bool {
    let Watch { title, launch, launched, .. } = w;
    let Some(l) = launch.as_mut() else {
        return false;
    };
    let mut b_closed = false;
    ui.horizontal(|ui| {
        b_closed = ui.small_button("×").on_hover_text("Close this cell").clicked();
        ui.label(RichText::new(title.as_str()).strong());
    });
    if let Some(rx) = &l.picking {
        match rx.try_recv() {
            Ok(picked) => {
                l.picking = None;
                match picked {
                    Ok(Some(folder)) => l.folder = folder.display().to_string(),
                    Ok(None) => {}
                    Err(e) => l.error = Some(e),
                }
            }
            Err(TryRecvError::Empty) => {}
            Err(TryRecvError::Disconnected) => {
                l.picking = None;
                l.error = Some("the folder dialog closed without an answer".into());
            }
        }
    }
    // a path pasted from Explorer's Copy as path comes quoted
    let folder = PathBuf::from(l.folder.trim().trim_matches('"'));
    ui.label("The folder to start Claude in:");
    ui.horizontal(|ui| {
        let browse = ui.add_enabled(l.picking.is_none(), Button::new("Browse…"));
        if browse.on_hover_text("Pick it in Windows' folder dialog").clicked() {
            let (tx, rx) = mpsc::channel();
            let (owner, from, ctx) = (act::foreground(), folder.clone(), ui.ctx().clone());
            // the dialog waits for its answer: egui keeps drawing meanwhile
            std::thread::spawn(move || {
                _ = tx.send(act::pick_folder(owner, &from));
                ctx.request_repaint();
            });
            l.picking = Some(rx);
        }
        let field = TextEdit::singleline(&mut l.folder).hint_text(r"C:\path\to\project");
        ui.add(field.desired_width(ui.available_width()));
    });
    let b_typed = !folder.as_os_str().is_empty();
    let start = ui.add_enabled(b_typed && l.picking.is_none(), Button::new("Start Claude here"));
    let start =
        start.on_hover_text("In a new Windows Terminal window running PowerShell; this cell then follows the session");
    let start = start.on_disabled_hover_text("Type or pick its folder first");
    let mut started = None;
    // checked at the click only: each frame, a network path could hold the window for seconds
    if start.clicked() {
        if !folder.is_dir() {
            l.error = Some(format!("{} is not a folder", folder.display()));
        } else {
            match act::start(&folder) {
                Ok(id) => started = Some(id),
                Err(e) => l.error = Some(e),
            }
        }
    }
    if let Some(e) = &l.error {
        ui.colored_label(ALERT, e);
    }
    if let Some(id) = started {
        *title = folder.file_name().map_or_else(|| folder.display().to_string(), |n| n.to_string_lossy().into_owned());
        *launched = Some((id, now));
        *launch = None;
    }
    b_closed
}

/// Whether a running session or subagent of `s` writes the transcript at `path`.
pub fn is_live(s: &Snapshot, path: &Path) -> bool {
    s.agents.iter().any(|a| a.path == path) || s.sessions.values().any(|ss| ss.transcript.as_deref() == Some(path))
}

/// The followed transcripts, each in its cell, newest entries at the bottom
/// and in view while Auto-scroll is on; × stops following one. `snap`
/// gives the state of each one's session or subagent.
pub fn show(ui: &mut Ui, watches: &mut Vec<Watch>, snap: Option<&Snapshot>) {
    let now = ui.input(|i| i.time);
    let area = ui.available_rect_before_wrap();
    let (cols, rows) = grid(watches.len(), area.height() > area.width());
    let mut closed = None;
    for (i, w) in watches.iter_mut().enumerate() {
        let session = w.session(snap).map_err(String::from);
        // the transcript of a session started here, once its first message is written
        if !w.has_path()
            && let Ok((_, _, ss)) = &session
            && let Some(t) = &ss.transcript
        {
            w.path = t.clone();
        }
        w.poll(now, session.as_ref().ok().map(|s| s.2));
        let r = cell(area, i, cols, rows).shrink(2.0);
        ui.painter().rect_stroke(r, 4.0, ui.visuals().widgets.noninteractive.bg_stroke, StrokeKind::Inside);
        let mut ui = ui.new_child(UiBuilder::new().max_rect(r.shrink(6.0)).layout(Layout::top_down(Align::Min)));
        // nothing drawn past the cell, into the next one
        ui.shrink_clip_rect(r);
        if w.launch.is_some() {
            if launcher(&mut ui, w, now) {
                closed = Some(i);
            }
            continue;
        }
        // a sent message the transcript will not show word for word (a slash command
        // with arguments, written as tags; text edited in the terminal's prompt before
        // its Enter) goes SETTLE seconds after its send, once its session is idle or gone
        if !session.as_ref().is_ok_and(|s| matches!(s.2.status.as_str(), "busy" | "waiting")) {
            w.sent.retain(|s| now - s.1 < SETTLE);
        }
        let (state, color) = w.state(snap, now);
        let row = vec2(ui.available_width(), ui.spacing().interact_size.y);
        // the toggles at the right, the title truncated before them
        ui.allocate_ui_with_layout(row, Layout::right_to_left(Align::Center), |ui| {
            ui.toggle_value(&mut w.b_markdown, "Markdown").on_hover_text(
                "On: a chat, your messages and the assistant's in bubbles, the assistant's formatted, \
                     and task notifications and commands shown like tool calls. Off: the raw Markdown \
                     Claude wrote, and Claude Code's tags",
            );
            ui.toggle_value(&mut w.b_autoscroll, "Auto-scroll").on_hover_text(
                "On: the view follows the transcript's end. Scrolling up turns it off; \
                 scrolling back to the end turns it on again",
            );
            ui.with_layout(Layout::left_to_right(Align::Center), |ui| {
                // ×, not ✕: egui's built-in fonts have no ✕ and draw an empty box
                if ui.small_button("×").on_hover_text("Stop following this transcript").clicked() {
                    closed = Some(i);
                }
                ui.label(RichText::new(state).color(color));
                let hover = if w.has_path() { format!("{}\n{}", w.title, w.path.display()) } else { w.title.clone() };
                ui.add(Label::new(RichText::new(&w.title).strong()).truncate()).on_hover_text(hover);
            });
        });
        for e in [&w.error, &w.send_error].into_iter().flatten() {
            ui.colored_label(ALERT, e);
        }
        // room for the prompt under the entries, and the queue's line above it
        let row = ui.spacing().interact_size.y;
        let queue = if w.b_waiting() { row + ui.spacing().item_spacing.y } else { 0.0 };
        let below = w.prompt_height.max(row) + ui.spacing().item_spacing.y + queue;
        let b_jump = std::mem::take(&mut w.b_jump);
        // the user's last message in a bubble whose top is above the view, pinned at the view's top,
        // whether later ones are in the view or not: what was asked before what is in sight
        let mut last_user: Option<String> = None;
        let out = ScrollArea::vertical()
            .id_salt(w.id)
            .max_height((ui.available_height() - below).max(0.0))
            .stick_to_bottom(w.b_autoscroll)
            .auto_shrink([false, false])
            .show(&mut ui, |ui| {
                // the view's top, the content being clipped to the view; a point higher, as egui
                // rounds the content to pixels, not the view: else a first bubble in full view,
                // a fraction above, is pinned over itself
                let top = ui.clip_rect().top() - 1.0;
                for (i, (kind, text)) in w.entries.iter().enumerate() {
                    if w.b_markdown
                        && *kind == Kind::User
                        && let Some(lines) = tagged(text, ui.visuals().weak_text_color())
                    {
                        for (line, color) in lines {
                            marks::label(ui, RichText::new(line).monospace().color(color), true);
                        }
                        continue;
                    }
                    if w.b_markdown
                        && *kind == Kind::User
                        && let Some(parts) = reminders(text)
                    {
                        for (j, (part, b_reminder)) in parts.into_iter().enumerate() {
                            if b_reminder {
                                marks::label(ui, RichText::new(part).monospace().weak(), true);
                            } else {
                                let at = user_message(ui, &part, (w.dropped + i as u64, j), &mut w.whole);
                                if at.top() < top {
                                    last_user = Some(part);
                                }
                            }
                        }
                        continue;
                    }
                    let text = match kind {
                        Kind::User if w.b_markdown => {
                            let at = user_message(ui, text, (w.dropped + i as u64, 0), &mut w.whole);
                            if at.top() < top {
                                last_user = Some(text.clone());
                            }
                            continue;
                        }
                        Kind::Assistant if w.b_markdown => {
                            // egui_commonmark names a message's tables after its Ui's scope id,
                            // which every message in this ScrollArea shares without a scope of
                            // its own: their first tables would share one id. Keyed by the
                            // entry's number, so a table keeps its state (column widths, scroll)
                            // as older entries go.
                            // shortcut: egui keeps the state of a gone message's code blocks and
                            // tables, a few hundred bytes each, plus a copy of a code block's text
                            // once it was clicked; clear it if a long run grows.
                            let scope = UiBuilder::new().scope_id(Id::unique(("markdown", w.id, w.dropped + i as u64)));
                            let max =
                                ui.available_width() * BUBBLE_SHARE - bubble(CLAUDE_BUBBLE).total_margin().sum().x;
                            bubble(CLAUDE_BUBBLE).show(ui, |ui| {
                                ui.set_max_width(max);
                                ui.scope_builder(scope, |ui| marks::markdown(ui, &mut w.markdown, text));
                            });
                            continue;
                        }
                        Kind::User => RichText::new(format!("> {text}")).color(ui.visuals().strong_text_color()),
                        Kind::Assistant => RichText::new(text),
                        Kind::Tool => RichText::new(text).monospace().color(TOOL),
                        Kind::Result => RichText::new(text).monospace().color(ui.visuals().weak_text_color()),
                        Kind::Interrupted => RichText::new(text).color(MARK),
                        Kind::Diff if !w.b_markdown => continue,
                        Kind::Diff => {
                            for line in text.lines() {
                                let color = match line.as_bytes().first() {
                                    Some(b'+') => ADDED,
                                    Some(b'-') => ALERT,
                                    _ => ui.visuals().weak_text_color(),
                                };
                                ui.label(RichText::new(line).monospace().color(color));
                            }
                            continue;
                        }
                    };
                    // raw, only the links: a backtick or a > is what Claude Code wrote
                    marks::label(ui, text, w.b_markdown);
                }
                for (text, _) in &w.sent {
                    let text = if text.is_empty() { "(images)" } else { text };
                    let hint = "Sent: not in the transcript yet";
                    if w.b_markdown {
                        // fainter than a message the transcript has; shrunk, until the transcript has it
                        let faint = USER_BUBBLE.gamma_multiply(0.5);
                        let rich = RichText::new(text).italics().weak();
                        user_bubble(ui, rich, &marks::scan(text).0, faint, false).0.inner.on_hover_text(hint);
                    } else {
                        ui.label(RichText::new(format!("> {text}")).italics().weak()).on_hover_text(hint);
                    }
                }
                // after the call that asks it, at the bottom while it waits for its answer
                if let Some(a) = &mut w.asked {
                    let b_fresh = w.fresh.as_deref() == Some(a.id.as_str());
                    let target = session
                        .clone()
                        .and_then(|(pid, start, ss)| ask::answerable(a, ss, b_fresh).map(|()| (pid, start)));
                    ask::show(ui, a, target);
                }
                if b_jump {
                    ui.scroll_to_cursor_animation(Some(Align::BOTTOM), ScrollAnimation::none());
                }
            });
        // in a view at least twice as tall as its strip: else it hides the whole view
        let strip =
            SHRUNK_ROWS as f32 * ui.text_style_height(&TextStyle::Body) + bubble(USER_BUBBLE).total_margin().sum().y;
        if let Some(text) = last_user.filter(|_| out.inner_rect.height() >= 2.0 * strip) {
            pinned(&mut ui, out.inner_rect, &text);
        }
        // switched as the view reaches or leaves the end, not while it stays there: turned
        // off at the end, it stays off until a scroll comes back to the end
        let b_end = out.state.clamped_offset().y >= out.content_size.y - out.inner_rect.height() - 1.0;
        let b_reached = b_end && !w.b_at_end;
        if b_end != w.b_at_end {
            w.b_autoscroll = b_end;
            w.b_at_end = b_end;
        }
        // on away from the end (just turned on), or the end just reached (maybe a fraction
        // short, within the 1 point above): to the end exactly at the next frame, from where
        // egui sticks again
        w.b_jump = w.b_autoscroll && (!b_end || b_reached);
        prompt(&mut ui, w, snap);
        // eframe opens none itself: built without its `links` feature
        let clicked = |c: &mut OutputCommand| matches!(c, OutputCommand::OpenUrl(_));
        for c in ui.output_mut(|o| o.commands.extract_if(.., clicked).collect::<Vec<_>>()) {
            if let OutputCommand::OpenUrl(link) = c {
                w.send_error = act::open_url(&link.url).err();
            }
        }
    }
    if let Some(i) = closed {
        watches.remove(i);
    }
    // the panel keeps its size, whatever its cells hold
    ui.expand_to_include_rect(area);
    // a transcript grows between samples: check again soon
    ui.ctx().request_repaint_after(Duration::from_secs_f64(POLL));
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::Write;

    #[test]
    fn grid_is_balanced_and_fills_from_the_top_left() {
        let sizes: Vec<_> = (1..=10).map(|n| grid(n, false)).collect();
        assert_eq!(sizes, [(1, 1), (2, 1), (2, 2), (2, 2), (3, 2), (3, 2), (3, 3), (3, 3), (3, 3), (4, 3)]);
        // a tall panel, at the right, stacks them
        assert_eq!([grid(2, true), grid(5, true)], [(1, 2), (2, 3)]);
        let area = Rect::from_min_size(eframe::egui::pos2(0.0, 0.0), vec2(300.0, 200.0));
        // the third of 3 cells: second row, first column
        assert_eq!(cell(area, 2, 2, 2), Rect::from_min_size(eframe::egui::pos2(0.0, 100.0), vec2(150.0, 100.0)));
    }

    #[test]
    fn entries_keep_messages_tool_calls_and_results() {
        let user = r#"{"type":"user","message":{"role":"user","content":"  run the tests  "}}"#;
        assert_eq!(entries(user), [(Kind::User, "run the tests".to_string())]);
        let assistant = r#"{"type":"assistant","message":{"content":[
            {"type":"thinking","thinking":""},
            {"type":"text","text":"Running them."},
            {"type":"tool_use","name":"Bash","input":{"command":"cargo test\nmore","description":"Run the tests"}}]}}"#;
        assert_eq!(
            entries(&assistant.replace('\n', "")),
            [(Kind::Assistant, "Running them.".to_string()), (Kind::Tool, "[Bash] Run the tests".to_string())]
        );
        let result = r#"{"type":"user","message":{"content":[{"type":"tool_result","content":[{"type":"text","text":"\nok. 17 passed\nmore"}]}]}}"#;
        assert_eq!(entries(result), [(Kind::Result, "  -> ok. 17 passed".to_string())]);
        let stop = r#"{"type":"user","message":{"content":[{"type":"text","text":"[Request interrupted by user]"}]}}"#;
        assert_eq!(entries(stop), [(Kind::Interrupted, "— interrupted —".to_string())]);
        assert!(entries(r#"{"type":"user","isMeta":true,"message":{"content":"injected"}}"#).is_empty());
        // typed during a turn and handed over at its next step, as 2.1.334 writes it
        let absorbed = r#"{"type":"attachment","attachment":{"type":"queued_command","prompt":"also this","commandMode":"prompt","origin":{"kind":"human"},"humanTurn":true}}"#;
        assert_eq!(entries(absorbed), [(Kind::User, "also this".to_string())]);
        let notified = r#"{"type":"attachment","attachment":{"type":"queued_command","prompt":"<task-notification>","commandMode":"task-notification","origin":{"kind":"task-notification"}}}"#;
        assert!(entries(notified).is_empty());
        assert!(entries(r#"{"type":"api-request","message":null}"#).is_empty());
        assert!(entries("not json").is_empty());
        // what Claude Code 2.1.334 writes in tags, shown like tool calls
        let weak = Color32::GRAY;
        let lines =
            |pairs: &[(&str, Color32)]| Some(pairs.iter().map(|(s, c)| (s.to_string(), *c)).collect::<Vec<_>>());
        let done = "<task-notification>\n<task-id>b1</task-id>\n<status>failed</status>\n\
                    <summary>Background command \"Check\" failed with exit code 101</summary>\n</task-notification>";
        assert_eq!(
            tagged(done, weak),
            lines(&[(r#"[task] Background command "Check" failed with exit code 101"#, ALERT)])
        );
        let agent = "<task-notification>\n<status>completed</status>\n<summary>Agent \"Review\" finished</summary>\n\
                     <result>\nFixed `a &amp;&amp; b` in Vec&lt;String&gt;.\n&lt;summary&gt;quoted&lt;/summary&gt;\n</result>\n</task-notification>";
        assert_eq!(
            tagged(agent, weak),
            lines(&[(r#"[task] Agent "Review" finished"#, TOOL), ("  -> Fixed `a && b` in Vec<String>.", weak)])
        );
        assert_eq!(tagged("<bash-input> git status</bash-input>", weak), lines(&[("! git status", TOOL)]));
        let ran = "<bash-stdout> M a.rs\n M b.rs\n</bash-stdout><bash-stderr>warning: CRLF</bash-stderr>";
        assert_eq!(tagged(ran, weak), lines(&[(" M a.rs\n M b.rs", weak), ("warning: CRLF", ALERT)]));
        // an output's <, > and & come escaped, and a literal &gt; as &amp;gt;
        let pushed = "<bash-stdout></bash-stdout><bash-stderr>   a..b  main -&gt; main &amp;&amp; &amp;gt;\x1b(B\x1b[m</bash-stderr>";
        assert_eq!(tagged(pushed, weak), lines(&[("   a..b  main -> main && &gt;", ALERT)]));
        let summary = "<task-notification><status>completed</status><summary>cd a &amp;&amp; b &gt; c</summary></task-notification>";
        assert_eq!(tagged(summary, weak), lines(&[("[task] cd a && b > c", TOOL)]));
        let compact = "<command-name>/compact</command-name>\n            <command-message>compact</command-message>\n            <command-args></command-args>";
        assert_eq!(tagged(compact, weak), lines(&[("/compact", TOOL)]));
        let model = "<command-message>model</command-message>\n<command-name>/model</command-name>\n<command-args>opus</command-args>";
        assert_eq!(tagged(model, weak), lines(&[("/model opus", TOOL)]));
        let compacted = "<local-command-stdout>\x1b[2mCompacted \x1b[22m</local-command-stdout>";
        assert_eq!(tagged(compacted, weak), lines(&[("Compacted ", weak)]));
        assert_eq!(tagged("see <summary>x</summary>", weak), None);
        assert_eq!(tagged("<task-notification><status>killed</status></task-notification>", weak), None);
        // a message stays whole
        let long = "x".repeat(5000);
        assert_eq!(
            entries(&format!(r#"{{"type":"assistant","message":{{"content":"{long}"}}}}"#)),
            [(Kind::Assistant, long)]
        );
        assert_eq!(clip("abcdef", 3), "abc…");
    }

    #[test]
    fn an_edit_shows_its_diff_under_its_result_secrets_hidden() {
        let edit = r#"{"type":"user","message":{"content":[{"type":"tool_result","content":"The file a.env has been updated."}]},
            "toolUseResult":{"structuredPatch":[{"oldStart":3,"oldLines":2,"newStart":3,"newLines":2,
            "lines":[" HOST=db","-API_KEY=old","+API_KEY=new1234"]}]}}"#;
        let diff = "@@ -3,2 +3,2 @@\n HOST=db\n-API_KEY=[REDACTED]\n+API_KEY=[REDACTED]";
        assert_eq!(
            entries(&edit.replace('\n', "")),
            [(Kind::Result, "  -> The file a.env has been updated.".to_string()), (Kind::Diff, diff.to_string())]
        );
    }

    #[test]
    fn a_reminder_shows_apart_from_its_message() {
        let summary = "Continued.\n\n<system-reminder>\n<tools-used-before-summary>Bash, Read</tools-used-before-summary>\n\
                       <n>1 < 2</n>\n</system-reminder>\nSummary: a <b> c";
        let parts = [
            ("Continued.", false),
            ("[reminder] tools-used-before-summary: Bash, Read\nn: 1 < 2", true),
            ("Summary: a <b> c", false),
        ];
        assert_eq!(reminders(summary), Some(parts.map(|(s, b)| (s.to_string(), b)).to_vec()));
        // a message that names the tag holds no reminder
        assert_eq!(reminders("also style the <system-reminder> in markdown mode"), None);
    }

    #[test]
    fn watch_reads_complete_lines_as_they_come() {
        let path = std::env::temp_dir().join(format!("cagentmon-watch-{}.jsonl", std::process::id()));
        let line = |s: &str| format!(r#"{{"type":"user","message":{{"content":"{s}"}}}}"#);
        std::fs::write(&path, format!("{}\n{}", line("one"), &line("two")[..10])).unwrap();
        let mut w = Watch::new("t".into(), path.clone());
        w.read().unwrap();
        assert_eq!(w.entries.len(), 1);
        // the rest of the second line, then a third
        let mut f = std::fs::OpenOptions::new().append(true).open(&path).unwrap();
        write!(f, "{}\n{}\n", &line("two")[10..], line("three")).unwrap();
        w.read().unwrap();
        let said: Vec<_> = w.entries.iter().map(|e| e.1.as_str()).collect();
        assert_eq!(said, ["one", "two", "three"]);
        // rewritten shorter: read again from the start, past the numbers of the entries gone
        std::fs::write(&path, format!("{}\n", line("new"))).unwrap();
        w.read().unwrap();
        assert_eq!(w.entries.iter().map(|e| e.1.as_str()).collect::<Vec<_>>(), ["new"]);
        assert_eq!(w.dropped, 3);
        // past KEEP, the oldest go and their numbers with them
        let many: String = (0..KEEP).map(|i| format!("{}\n", line(&i.to_string()))).collect();
        let mut f = std::fs::OpenOptions::new().append(true).open(&path).unwrap();
        write!(f, "{many}").unwrap();
        w.read().unwrap();
        assert_eq!((w.entries.len(), w.dropped, w.entries[0].1.as_str()), (KEEP, 4, "0"));
        std::fs::remove_file(&path).unwrap();
    }

    #[test]
    fn watch_holds_a_question_until_its_result_comes() {
        let path = std::env::temp_dir().join(format!("cagentmon-asked-{}.jsonl", std::process::id()));
        // as Claude Code 2.1.332 writes it, usage and all
        let call = r#"{"parentUuid":"p","isSidechain":false,"message":{"model":"claude-opus-5-5","id":"msg_1","type":"message","role":"assistant","content":[{"type":"tool_use","id":"toolu_1","name":"AskUserQuestion","input":{"questions":[{"question":"Which?","header":"Pick","multiSelect":false,"options":[{"label":"A","description":"a"},{"label":"B","description":"b"}]}]},"caller":{"type":"direct"}}],"stop_reason":"tool_use","usage":{"input_tokens":4}},"type":"assistant","timestamp":"2026-12-02T15:50:28.579Z"}"#;
        std::fs::write(&path, format!("{call}\n")).unwrap();
        let mut w = Watch::new("t".into(), path.clone());
        w.read().unwrap();
        assert_eq!(w.asked.as_ref().map(|a| a.id.as_str()), Some("toolu_1"));
        let result = r#"{"type":"user","message":{"role":"user","content":[{"tool_use_id":"toolu_1","type":"tool_result","content":"answered"}]}}"#;
        let mut f = std::fs::OpenOptions::new().append(true).open(&path).unwrap();
        writeln!(f, "{result}").unwrap();
        w.read().unwrap();
        assert!(w.asked.is_none());
        std::fs::remove_file(&path).unwrap();
    }

    #[test]
    fn watch_starts_a_long_transcript_at_its_last_whole_line() {
        let path = std::env::temp_dir().join(format!("cagentmon-long-{}.jsonl", std::process::id()));
        let line = |s: &str| format!(r#"{{"type":"user","message":{{"content":"{s}"}}}}"#);
        // the read starts START bytes from the end, inside the "cut" line
        let tail = format!("{}\n", line("last"));
        let cut = line(&"x".repeat(START as usize));
        std::fs::write(&path, format!("{}\n{cut}\n{tail}", line("first"))).unwrap();
        let mut w = Watch::new("t".into(), path.clone());
        w.read().unwrap();
        let said: Vec<_> = w.entries.iter().map(|e| e.1.as_str()).collect();
        assert_eq!(said, ["last"]);
        std::fs::remove_file(&path).unwrap();
    }

    fn image(ctx: &eframe::egui::Context) -> Pasted {
        Pasted::new(ctx, std::sync::Arc::new(eframe::egui::ColorImage::new([1, 1], vec![Color32::RED]))).unwrap()
    }

    #[test]
    fn the_queue_goes_outside_a_dialog_its_images_first_then_its_messages() {
        let ctx = eframe::egui::Context::default();
        let mut w = Watch::new("t".into(), PathBuf::new());
        w.queued = vec!["one".into(), r"two in C:\tools\".into()];
        w.images.push(image(&ctx));
        let path = w.images[0].path.display().to_string();
        let mut typed: Vec<(Vec<String>, bool)> = Vec::new();
        let mut ok = |_: u32, _: u64, pastes: &[String], b_enter: bool| {
            typed.push((pastes.to_vec(), b_enter));
            Ok(())
        };
        // in a dialog: nothing goes
        w.deliver(10.0, Err("dialog"), &mut ok);
        // at its prompt: the image's path at once, no Enter
        w.deliver(11.0, Ok((1, 2)), &mut ok);
        assert!(w.images[0].b_typed && w.b_waiting());
        // the messages wait while Claude Code reads the image
        w.deliver(11.0 + ATTACHING - 0.5, Ok((1, 2)), &mut ok);
        w.deliver(11.0 + ATTACHING, Ok((1, 2)), &mut ok);
        assert_eq!(typed, [(vec![path], false), (vec![" one\ntwo in C:\\tools\\".to_string()], true)]);
        assert!(!w.b_waiting() && w.images.is_empty());
    }

    #[test]
    fn a_queue_that_fails_keeps_its_messages_and_tries_again_later() {
        let mut w = Watch::new("t".into(), PathBuf::new());
        w.queued = vec!["one".into()];
        let mut tries = 0;
        let mut waiting = |_: u32, _: u64, _: &[String], _: bool| {
            tries += 1;
            Err((0, "the session is waiting now".to_string()))
        };
        w.deliver(10.0, Ok((1, 2)), &mut waiting);
        w.deliver(10.0 + RETRY - 0.5, Ok((1, 2)), &mut waiting);
        assert_eq!((tries, w.queued.len(), w.send_error.as_deref()), (1, 1, Some("the session is waiting now")));
        w.deliver(10.0 + RETRY, Ok((1, 2)), |_, _, _, _| Ok(()));
        assert!(w.queued.is_empty() && w.send_error.is_none());
    }

    #[test]
    fn a_dialog_between_the_text_and_its_enter_leaves_only_the_rest_to_type() {
        let typed = std::cell::RefCell::new(Vec::new());
        let paste = |r: Result<(), (usize, String)>| {
            let typed = &typed;
            move |_: u32, _: u64, p: &[String], b: bool| {
                typed.borrow_mut().push((p.to_vec(), b));
                r.clone()
            }
        };
        // the text went in, then a dialog opened before the Enter
        let dialog = || Err((1, "the session is waiting now".to_string()));
        let mut w = Watch::new("t".into(), PathBuf::new());
        w.queued = vec!["one".into()];
        w.deliver(10.0, Ok((1, 2)), paste(dialog()));
        assert_eq!(w.in_prompt, 1);
        // nothing queued since: only the Enter
        w.deliver(10.0 + RETRY, Ok((1, 2)), paste(Ok(())));
        w.queued.push("two".into());
        w.deliver(20.0, Ok((1, 2)), paste(dialog()));
        // queued since: below the text already in the prompt
        w.queued.push("three".into());
        w.deliver(20.0 + RETRY, Ok((1, 2)), paste(Ok(())));
        assert!(w.queued.is_empty() && w.in_prompt == 0);
        let s = |t: &str| vec![t.to_string()];
        assert_eq!(typed.into_inner(), [(s("one"), true), (s(""), true), (s("two"), true), (s("\nthree"), true)]);
    }

    #[test]
    fn a_sent_message_shows_until_the_transcript_has_it() {
        let path = std::env::temp_dir().join(format!("cagentmon-sent-{}.jsonl", std::process::id()));
        std::fs::write(&path, "").unwrap();
        let mut w = Watch::new("t".into(), path.clone());
        w.read().unwrap();
        w.queued = vec!["one".into(), "two".into()];
        w.deliver(10.0, Ok((1, 2)), |_, _, _, _| Ok(()));
        w.queued = vec!["three".into()];
        w.deliver(20.0, Ok((1, 2)), |_, _, _, _| Ok(()));
        assert_eq!(w.sent, [("one\ntwo".to_string(), 10.0), ("three".to_string(), 20.0)]);
        let mut f = std::fs::OpenOptions::new().append(true).open(&path).unwrap();
        // a tool's result, then a message typed in the terminal
        writeln!(f, r#"{{"type":"user","message":{{"content":[{{"type":"tool_result","content":"one two"}}]}}}}"#)
            .unwrap();
        writeln!(f, r#"{{"type":"user","message":{{"content":"other"}}}}"#).unwrap();
        w.read().unwrap();
        assert_eq!(w.sent.len(), 2);
        // taken mid-turn, its line break as \r\n, after an image's placeholder
        writeln!(f, r#"{{"type":"attachment","attachment":{{"type":"queued_command","prompt":"[Image #1] one\r\ntwo","origin":{{"kind":"human"}}}}}}"#).unwrap();
        w.read().unwrap();
        assert_eq!(w.sent, [("three".to_string(), 20.0)]);
        // not inside another word
        writeln!(f, r#"{{"type":"user","message":{{"content":"threefold"}}}}"#).unwrap();
        w.read().unwrap();
        assert_eq!(w.sent.len(), 1);
        // sent apart during a turn, joined by Claude Code into one line
        w.queued = vec!["four".into()];
        w.deliver(30.0, Ok((1, 2)), |_, _, _, _| Ok(()));
        writeln!(f, r#"{{"type":"user","message":{{"content":"three\nfour"}}}}"#).unwrap();
        w.read().unwrap();
        assert!(w.sent.is_empty());
        // a message of images alone waits for its placeholder
        w.queued = vec![String::new()];
        w.deliver(40.0, Ok((1, 2)), |_, _, _, _| Ok(()));
        writeln!(f, r#"{{"type":"user","message":{{"content":"other"}}}}"#).unwrap();
        w.read().unwrap();
        assert_eq!(w.sent.len(), 1);
        writeln!(f, r#"{{"type":"user","message":{{"content":[{{"type":"text","text":"[Image #2]"}}]}}}}"#).unwrap();
        w.read().unwrap();
        assert!(w.sent.is_empty());
        std::fs::remove_file(&path).unwrap();
    }

    #[test]
    fn the_cross_drops_what_is_not_typed_then_the_enter_left() {
        let mut w = Watch::new("t".into(), PathBuf::new());
        w.queued = vec!["one".into(), "two".into()];
        w.in_prompt = 1;
        w.drop_queued();
        // "one" sits in the terminal's prompt, its Enter still to come
        assert_eq!((w.queued.clone(), w.in_prompt), (vec!["one".to_string()], 1));
        w.drop_queued();
        assert!(w.queued.is_empty() && w.in_prompt == 0);
    }

    #[test]
    fn a_message_with_pasted_images_clears_the_ones_in_the_prompt() {
        let ctx = eframe::egui::Context::default();
        let path = std::env::temp_dir().join(format!("cagentmon-images-{}.jsonl", std::process::id()));
        std::fs::write(&path, "").unwrap();
        let mut w = Watch::new("t".into(), path.clone());
        w.read().unwrap();
        w.images = vec![image(&ctx), image(&ctx)];
        w.images[0].b_typed = true;
        let mut f = std::fs::OpenOptions::new().append(true).open(&path).unwrap();
        writeln!(f, r#"{{"type":"user","message":{{"content":"see [Image #1]"}},"imagePasteIds":[1]}}"#).unwrap();
        w.read().unwrap();
        // the one still queued stays
        assert_eq!(w.images.len(), 1);
        assert!(!w.images[0].b_typed);
        std::fs::remove_file(&path).unwrap();
    }

    #[test]
    fn a_long_message_shows_its_first_rows_until_shown_whole() {
        let ctx = eframe::egui::Context::default();
        let long = (1..=10).map(|n| format!("line {n}")).collect::<Vec<_>>().join("\n");
        let mut got = Vec::new();
        let mut out = ctx.run_ui(eframe::egui::RawInput::default(), |ui| {
            for (text, b_whole) in [("short", false), (long.as_str(), false), (long.as_str(), true)] {
                let (shown, b_long) = user_bubble(ui, RichText::new(text), &[], USER_BUBBLE, b_whole);
                got.push((shown.response.rect.height(), b_long));
            }
        });
        // no renderer takes the font atlas it drew: dropping it unhandled panics
        out.textures_delta.clear();
        let [(short, b_short_long), (shrunk, b_shrunk_long), (whole, b_whole_long)] = got[..] else {
            panic!("three bubbles: {got:?}");
        };
        // only the long one gets the toggle, shrunk or whole
        assert_eq!([b_short_long, b_shrunk_long, b_whole_long], [false, true, true]);
        // 2 rows more than the short one shrunk, 9 whole
        let row = (shrunk - short) / 2.0;
        assert!(row > 5.0 && (whole - short - 9.0 * row).abs() < 1.0, "{short} {shrunk} {whole}");
    }

    fn enter(modifiers: Modifiers) -> Event {
        Event::Key { key: Key::Enter, physical_key: None, pressed: true, repeat: false, modifiers }
    }

    /// One frame of `w`'s prompt, with no snapshot (no session to send to),
    /// given `events`; returns the height of a row of text. Its field must
    /// have the focus (`b_focus` set before the first frame).
    fn prompt_frame(ctx: &eframe::egui::Context, w: &mut Watch, events: Vec<Event>) -> f32 {
        let mut body = 0.0;
        let mut took = Rect::NOTHING;
        let mut seen = None;
        let mut out = ctx.run_ui(eframe::egui::RawInput { events, ..Default::default() }, |ui| {
            body = ui.text_style_height(&TextStyle::Body);
            prompt(ui, w, None);
            took = ui.min_rect();
            // in this pass: once it ends, egui answers with the pass before
            seen = ui.ctx().memory(|m| m.focused()).and_then(|id| ui.ctx().read_response(id)).map(|r| r.interact_rect);
        });
        out.textures_delta.clear();
        // the field's visible part in the space the prompt took: past it, a cell clips it away
        let seen = seen.expect("the prompt's field has the focus");
        assert!(took.expand(0.5).contains_rect(seen), "the field seen at {seen:?}, out of {took:?}");
        body
    }

    #[test]
    fn enter_sends_and_shift_enter_breaks_the_line() {
        assert!(sends(&enter(Modifiers::NONE)));
        assert!(!sends(&enter(Modifiers::SHIFT)));
        let ctx = eframe::egui::Context::default();
        let mut w = Watch::new("t".into(), PathBuf::new());
        w.prompt = "first".into();
        w.b_focus = true;
        prompt_frame(&ctx, &mut w, Vec::new());
        prompt_frame(&ctx, &mut w, vec![enter(Modifiers::SHIFT)]);
        assert_eq!(w.prompt, "first\n");
        // Enter adds no line, and the prompt keeps the focus
        prompt_frame(&ctx, &mut w, vec![Event::Text("second".into()), enter(Modifiers::NONE)]);
        assert_eq!(w.prompt, "first\nsecond");
        assert!(w.b_focused);
    }

    #[test]
    fn the_prompt_grows_with_its_lines_up_to_its_cap() {
        let ctx = eframe::egui::Context::default();
        let mut w = Watch::new("t".into(), PathBuf::new());
        w.prompt = "one\ntwo".into();
        w.b_focus = true;
        let mut body = 0.0;
        for _ in 0..3 {
            body = prompt_frame(&ctx, &mut w, Vec::new());
        }
        assert!((2.0 * body..3.0 * body).contains(&w.prompt_height), "{} for 2 rows of {body}", w.prompt_height);
        w.prompt = (1..=12).map(|n| n.to_string()).collect::<Vec<_>>().join("\n");
        for _ in 0..3 {
            prompt_frame(&ctx, &mut w, Vec::new());
        }
        assert!((w.prompt_height - PROMPT_ROWS * body).abs() < 0.5, "{} for 12 rows of {body}", w.prompt_height);
        // sent: back to one row
        w.prompt.clear();
        for _ in 0..3 {
            prompt_frame(&ctx, &mut w, Vec::new());
        }
        assert!(w.prompt_height < 2.0 * body, "{} for 1 row of {body}", w.prompt_height);
    }
}
