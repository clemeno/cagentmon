//! Live transcripts in the panel at the bottom: each followed transcript in a
//! cell of a balanced grid filled from the top-left, read as it grows.

use std::collections::VecDeque;
use std::fs::File;
use std::io::{Read, Seek, SeekFrom};
use std::path::PathBuf;
use std::sync::atomic::{AtomicU64, Ordering};
use std::time::Duration;

use eframe::egui::{
    Align, Button, Color32, Key, Label, Layout, Rect, RichText, ScrollArea, StrokeKind, TextEdit, Ui, UiBuilder, vec2,
};
use serde_json::Value;

use crate::claude::{self, INTERRUPT, Session, WAITING_QUESTION};
use crate::{act, ask};
use crate::sample::Snapshot;

/// Bytes read from the end of a transcript when it starts being followed.
/// shortcut: a single line longer than this at the end (an API request
/// blob) leaves the cell empty until the next turn is written.
const START: u64 = 1 << 20;
/// Entries kept per transcript: the oldest go first.
const KEEP: usize = 400;
/// Characters kept of a message, and of a tool call or result.
const TEXT_MAX: usize = 2000;
const LINE_MAX: usize = 200;
/// Seconds between two checks of a followed transcript for growth.
const POLL: f64 = 0.5;
/// How long before a session started waiting its question may have been
/// saved by the hook, which runs just before the dialog opens.
const SAVED_SLACK: Duration = Duration::from_secs(60);
const TOOL: Color32 = Color32::from_rgb(120, 170, 230);
const ALERT: Color32 = Color32::from_rgb(210, 70, 70);
/// An interruption, and the state of a cell whose subject was interrupted.
const MARK: Color32 = Color32::from_rgb(235, 130, 45);
const RUNNING: Color32 = Color32::from_rgb(80, 200, 120);
const IDLE: Color32 = Color32::from_rgb(130, 130, 130);

/// What one entry of a transcript is.
#[derive(Clone, Copy, Debug, PartialEq)]
enum Kind {
    User,
    Assistant,
    Tool,
    Result,
    /// A turn cut short: Claude Code's own line, not the user's words.
    Interrupted,
}

/// One transcript followed in the panel.
pub struct Watch {
    /// Unique to this following: one closed then followed again scrolls anew.
    id: u64,
    title: String,
    pub path: PathBuf,
    /// Bytes read so far; none before the first read.
    offset: Option<u64>,
    /// The start of a line not yet written in full.
    rest: Vec<u8>,
    /// The first line read is cut by the start of the read: skip it.
    b_skip_first: bool,
    entries: VecDeque<(Kind, String)>,
    /// When it was last checked, in egui time.
    checked: f64,
    error: Option<String>,
    /// How its session or subagent ended, once it left the graph.
    gone: Option<&'static str>,
    /// The text of its prompt, not sent yet.
    prompt: String,
    /// Why the last send failed.
    send_error: Option<String>,
    /// A question Claude asks that the transcript has not answered yet.
    asked: Option<ask::Asked>,
    /// The id of the last question the transcript answered: the hook's copy
    /// of it may stay on disk.
    done: Option<String>,
    /// The id of the question the hook saved as the session's current wait
    /// began: the one its terminal shows.
    fresh: Option<String>,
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
            checked: f64::NEG_INFINITY,
            error: None,
            gone: None,
            prompt: String::new(),
            send_error: None,
            asked: None,
            done: None,
            fresh: None,
        }
    }

    /// The question the hook saved for `ss`, while it waits on one: a
    /// terminal session writes it into its transcript only once answered.
    fn check_saved(&mut self, ss: &Session) {
        if ss.status != "waiting" || ss.waiting_for != WAITING_QUESTION {
            return;
        }
        // saved as this wait began, not left by an earlier question
        let fresh = ask::saved(&ss.id).filter(|(at, a)| *at + SAVED_SLACK >= ss.since && self.done.as_ref() != Some(&a.id));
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
        let (&pid, ss) = s.sessions.iter().find(|(_, ss)| ss.transcript.as_ref() == Some(&self.path)).ok_or(gone)?;
        let p = s.procs.iter().find(|p| p.pid == pid).ok_or(gone)?;
        Ok((pid, p.start, ss))
    }

    /// The PID and start of the session its prompt types into, or why it takes none now.
    fn target(&self, snap: Option<&Snapshot>) -> Result<(u32, u64), &'static str> {
        let (pid, start, ss) = self.session(snap)?;
        ss.takes_typing().map(|()| (pid, start))
    }

    /// What its session or subagent is doing, for its cell's title, and in
    /// which color: as the graph has it, or how it ended once it left.
    fn state(&mut self, snap: Option<&Snapshot>) -> (String, Color32) {
        let live = snap.and_then(|s| {
            let agent = s.agents.iter().find(|a| a.path == self.path).map(|a| {
                if a.b_interrupted { ("interrupted".to_string(), MARK) } else { ("running".to_string(), RUNNING) }
            });
            agent.or_else(|| {
                let ss = s.sessions.values().find(|ss| ss.transcript.as_ref() == Some(&self.path))?;
                Some(match ss.status.as_str() {
                    _ if ss.b_compacting => ("compacting".to_string(), MARK),
                    "idle" => (ss.status.clone(), IDLE),
                    _ => (ss.status.clone(), RUNNING),
                })
            })
        });
        if let Some(found) = live {
            // a resumed subagent comes back
            self.gone = None;
            return found;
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
        self.error = self.read().err().map(|e| format!("cannot read the transcript: {e}"));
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
            self.entries.extend(entries_of(&v));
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

/// The entries of one transcript line, parsed.
fn entries_of(v: &Value) -> Vec<(Kind, String)> {
    let b_user = match v["type"].as_str() {
        Some("user") => true,
        Some("assistant") => false,
        _ => return Vec::new(),
    };
    // text Claude Code injects, never shown in its own window either
    if v["isMeta"].as_bool() == Some(true) {
        return Vec::new();
    }
    let said = |s: &str| match s.trim() {
        "" => None,
        s if b_user && s.starts_with(INTERRUPT) => Some((Kind::Interrupted, "— interrupted —".to_string())),
        s if b_user => Some((Kind::User, clip(s, TEXT_MAX))),
        s => Some((Kind::Assistant, clip(s, TEXT_MAX))),
    };
    let content = &v["message"]["content"];
    if let Some(s) = content.as_str() {
        return said(s).into_iter().collect();
    }
    content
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
        .collect()
}

/// The input field that says what a tool call does.
fn summary(input: &Value) -> &str {
    ["description", "command", "file_path", "pattern", "url", "query", "skill", "prompt"]
        .iter()
        .find_map(|k| input[k].as_str())
        .unwrap_or("")
}

/// A tool result's text: a string, or the text blocks of a list.
fn result(content: &Value) -> String {
    match content {
        Value::String(s) => s.clone(),
        Value::Array(blocks) => blocks.iter().filter_map(|b| b["text"].as_str()).collect::<Vec<_>>().join("\n"),
        _ => String::new(),
    }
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
/// rows, or one more.
fn grid(n: usize) -> (usize, usize) {
    let cols = (n as f64).sqrt().ceil().max(1.0) as usize;
    (cols, n.div_ceil(cols).max(1))
}

/// Cell `i` of a grid of `cols` by `rows` equal cells over `area`, row by
/// row from the top-left.
fn cell(area: Rect, i: usize, cols: usize, rows: usize) -> Rect {
    let size = vec2(area.width() / cols as f32, area.height() / rows as f32);
    Rect::from_min_size(area.min + vec2((i % cols) as f32 * size.x, (i / cols) as f32 * size.y), size)
}

/// The prompt at the bottom of a cell: Enter or Send types it into the
/// session's terminal, as Send /compact does.
fn prompt(ui: &mut Ui, w: &mut Watch, snap: Option<&Snapshot>) {
    let target = w.target(snap);
    let size = vec2(ui.available_width(), ui.spacing().interact_size.y);
    ui.allocate_ui_with_layout(size, Layout::right_to_left(Align::Center), |ui| {
        let send = ui.add_enabled(target.is_ok(), Button::new("Send"));
        let send = match target {
            Err(why) => send.on_disabled_hover_text(why),
            Ok(_) => send,
        };
        // its own state, whichever cell it moves to
        let id = ui.make_persistent_id(("prompt", w.id));
        // focused before this frame: lost_focus() stays true a frame after a Tab away
        let b_enter = ui.memory(|m| m.has_focus(id)) && ui.input(|i| i.key_pressed(Key::Enter));
        let edit = TextEdit::singleline(&mut w.prompt)
            .id(id)
            .desired_width(f32::INFINITY)
            .hint_text(target.err().unwrap_or("Prompt for the session: Enter sends it"));
        let edit = ui.add(edit);
        if edit.changed() {
            w.send_error = None;
        }
        if b_enter {
            // Enter leaves a single-line field: stay in it for the next prompt
            edit.request_focus();
        }
        if (send.clicked() || b_enter)
            && let Ok((pid, start)) = target
            && !w.prompt.trim().is_empty()
        {
            w.send_error = act::send(pid, start, w.prompt.trim()).err();
            if w.send_error.is_none() {
                w.prompt.clear();
            }
        }
    });
}

/// The followed transcripts, each in its cell, newest entries at the bottom
/// and followed while scrolled to the bottom; × stops following one. `snap`
/// gives the state of each one's session or subagent.
pub fn show(ui: &mut Ui, watches: &mut Vec<Watch>, snap: Option<&Snapshot>) {
    let now = ui.input(|i| i.time);
    let area = ui.available_rect_before_wrap();
    let (cols, rows) = grid(watches.len());
    let mut closed = None;
    for (i, w) in watches.iter_mut().enumerate() {
        let session = w.session(snap).map_err(String::from);
        w.poll(now, session.as_ref().ok().map(|s| s.2));
        let r = cell(area, i, cols, rows).shrink(2.0);
        ui.painter().rect_stroke(r, 4.0, ui.visuals().widgets.noninteractive.bg_stroke, StrokeKind::Inside);
        let mut ui = ui.new_child(UiBuilder::new().max_rect(r.shrink(6.0)).layout(Layout::top_down(Align::Min)));
        // nothing drawn past the cell, into the next one
        ui.shrink_clip_rect(r);
        let (state, color) = w.state(snap);
        ui.horizontal(|ui| {
            // ×, not ✕: egui's built-in fonts have no ✕ and draw an empty box
            if ui.small_button("×").on_hover_text("Stop following this transcript").clicked() {
                closed = Some(i);
            }
            ui.label(RichText::new(state).color(color));
            ui.add(Label::new(RichText::new(&w.title).strong()).truncate())
                .on_hover_text(format!("{}\n{}", w.title, w.path.display()));
        });
        for e in [&w.error, &w.send_error].into_iter().flatten() {
            ui.colored_label(ALERT, e);
        }
        // room for the prompt under the entries
        let below = ui.spacing().interact_size.y + ui.spacing().item_spacing.y;
        ScrollArea::vertical()
            .id_salt(w.id)
            .max_height((ui.available_height() - below).max(0.0))
            .stick_to_bottom(true)
            .auto_shrink([false, false])
            .show(&mut ui, |ui| {
                for (kind, text) in &w.entries {
                    let text = match kind {
                        Kind::User => RichText::new(format!("> {text}")).color(ui.visuals().strong_text_color()),
                        Kind::Assistant => RichText::new(text),
                        Kind::Tool => RichText::new(text).monospace().color(TOOL),
                        Kind::Result => RichText::new(text).monospace().color(ui.visuals().weak_text_color()),
                        Kind::Interrupted => RichText::new(text).color(MARK),
                    };
                    ui.label(text);
                }
                // after the call that asks it, at the bottom while it waits for its answer
                if let Some(a) = &mut w.asked {
                    let b_fresh = w.fresh.as_deref() == Some(a.id.as_str());
                    let target =
                        session.clone().and_then(|(pid, start, ss)| ask::answerable(a, ss, b_fresh).map(|()| (pid, start)));
                    ask::show(ui, a, target);
                }
            });
        prompt(&mut ui, w, snap);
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
        let sizes: Vec<_> = (1..=10).map(grid).collect();
        assert_eq!(sizes, [(1, 1), (2, 1), (2, 2), (2, 2), (3, 2), (3, 2), (3, 3), (3, 3), (3, 3), (4, 3)]);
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
        assert!(entries(r#"{"type":"api-request","message":null}"#).is_empty());
        assert!(entries("not json").is_empty());
        assert_eq!(clip("abcdef", 3), "abc…");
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
        // rewritten shorter: read again from the start
        std::fs::write(&path, format!("{}\n", line("new"))).unwrap();
        w.read().unwrap();
        assert_eq!(w.entries.iter().map(|e| e.1.as_str()).collect::<Vec<_>>(), ["new"]);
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
}
