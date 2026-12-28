//! What each session left running in the background, commands and subagents, and what became of
//! it: read from its transcript and from the tasks' output files, shown in a panel under Trees.

use std::collections::HashMap;
use std::fs::File;
use std::io::{self, Read, Seek, SeekFrom};
use std::path::{Path, PathBuf};
use std::time::{Duration, SystemTime, UNIX_EPOCH};

use eframe::egui::{self, CollapsingHeader, Color32, Label, ProgressBar, RichText, Ui};

use crate::claude::Session;
use crate::colors::{ALERT, BUSY, IDLE};
use crate::lines::{self, End};
use crate::sample::Snapshot;
use crate::tree::Item;
use crate::{age, at, since};

/// Bytes read at once from a transcript: a long one takes hundreds of megabytes.
const CHUNK: u64 = 16 << 20;
/// Bytes read from the end of a task's output, and the lines kept of them.
const TAIL: u64 = 4096;
const TAIL_LINES: usize = 8;
/// The finished tasks shown for each session, the last ones.
const FINISHED: usize = 20;

/// A command or a subagent that a session started without waiting for its end.
#[derive(Clone)]
pub struct Task {
    id: String,
    pub title: String,
    pub started: SystemTime,
    /// When and how it ended; None while it runs.
    pub ended: Option<(SystemTime, End)>,
    /// The file a command writes to; a subagent has a transcript instead.
    file: Option<PathBuf>,
    /// None until read, and again once it ended, for its last lines.
    pub output: Option<Output>,
    count: Option<Count>,
}

/// How a task's steps went: a task made of several parts can count each of them from 1.
#[derive(Clone, Debug, PartialEq)]
struct Count {
    /// The steps done and their total, and when the last one was.
    steps: (u32, u32),
    at: SystemTime,
    /// When this count started, and how many steps were done then.
    from: (SystemTime, u32),
}

impl Count {
    /// `before`, now that the task shows `steps` as of `at`.
    /// shortcut: a count that ended before cagentmon started is taken for the start of this one; read the whole
    /// output once if that matters.
    fn next(before: Option<Count>, steps: (u32, u32), at: SystemTime, started: SystemTime) -> Count {
        match before {
            Some(c) if c.steps == steps => c,
            // docker's parallel stages can go back a little within one count
            Some(c) if steps.0 < c.steps.0 && (steps.1 != c.steps.1 || steps.0 * 2 < c.steps.0) => {
                Count { steps, at, from: (at, steps.0) }
            }
            before => Count { steps, at, from: before.map_or((started, 0), |c| c.from) },
        }
    }

    /// How long the steps left take, if each takes as long as those done did on average; none before the
    /// first one is done.
    fn left(&self, now: SystemTime) -> Option<Duration> {
        let done = self.steps.0.checked_sub(self.from.1).filter(|&n| n > 0)?;
        let took = self.at.duration_since(self.from.0).ok()?;
        let rest = took.mul_f64(f64::from(self.steps.1 - self.steps.0) / f64::from(done));
        Some(rest.saturating_sub(now.duration_since(self.at).unwrap_or_default()))
    }
}

/// The end of what a task wrote.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Output {
    pub tail: String,
    /// When it last wrote; None for nothing yet.
    pub at: Option<SystemTime>,
    /// The steps done and their total.
    pub steps: Option<(u32, u32)>,
}

/// What a session does and did in the background, as of one sample.
#[derive(Clone, Default)]
pub struct Tasks {
    /// The tool calls without a result yet, as `[Bash] what it does`.
    pub calls: Vec<String>,
    /// Oldest first.
    pub running: Vec<Task>,
    /// Last ended first, the last `FINISHED` only.
    pub finished: Vec<Task>,
    /// How many ended in all.
    pub ended: usize,
}

/// What was read of one transcript, from its start.
#[derive(Default)]
struct Log {
    offset: u64,
    /// The calls without a result yet: their ids, what each does, and when it was made.
    calls: Vec<(String, lines::Doing, SystemTime)>,
    tasks: Vec<Task>,
}

/// The transcripts read so far.
#[derive(Default)]
pub struct Reader {
    logs: HashMap<PathBuf, Log>,
}

impl Reader {
    /// The tasks of the session that writes `transcript`, running since `since`: what an earlier
    /// run of it left without an end stopped with that run.
    pub fn tasks(&mut self, transcript: &Path, since: SystemTime) -> Tasks {
        let log = self.logs.entry(transcript.to_path_buf()).or_default();
        // unreadable this time: what was read before stays true
        _ = log.read(transcript);
        for t in log.tasks.iter_mut().filter(|t| t.ended.is_none()) {
            if t.started < since {
                t.ended = Some((since, End::Stopped));
            } else {
                t.output = t.file.as_deref().map(output);
                if let Some(Output { at: Some(at), steps: Some(steps), .. }) = t.output {
                    t.count = Some(Count::next(t.count.take(), steps, at, t.started));
                }
            }
        }
        let calls = log.calls.iter().filter(|(_, _, at)| *at >= since).map(|(_, doing, _)| doing.to_string());
        let (mut finished, running): (Vec<&mut Task>, Vec<_>) = log.tasks.iter_mut().partition(|t| t.ended.is_some());
        finished.sort_by_key(|t| std::cmp::Reverse(t.ended.map(|e| e.0)));
        let ended = finished.len();
        finished.truncate(FINISHED);
        for t in finished.iter_mut().filter(|t| t.output.is_none()) {
            t.output = Some(t.file.as_deref().map(output).unwrap_or_default());
        }
        let own = |tasks: Vec<&mut Task>| tasks.into_iter().map(|t| t.clone()).collect();
        Tasks { calls: calls.collect(), running: own(running), finished: own(finished), ended }
    }
}

impl Log {
    /// Reads the whole lines added since the last time.
    fn read(&mut self, transcript: &Path) -> io::Result<()> {
        let mut file = File::open(transcript)?;
        let len = file.metadata()?.len();
        let mut chunk = CHUNK;
        while self.offset < len {
            file.seek(SeekFrom::Start(self.offset))?;
            let mut bytes = Vec::new();
            (&file).take(chunk).read_to_end(&mut bytes)?;
            match memchr::memrchr(b'\n', &bytes) {
                Some(end) => {
                    for line in bytes[..end].split(|&b| b == b'\n') {
                        self.line(&String::from_utf8_lossy(line));
                    }
                    self.offset += end as u64 + 1;
                }
                // its end is not written yet
                None if (bytes.len() as u64) < chunk => break,
                // a line longer than the chunk
                None => chunk *= 2,
            }
        }
        Ok(())
    }

    fn line(&mut self, line: &str) {
        let Some(l) = lines::background(line) else { return };
        self.calls.extend(l.calls.into_iter().map(|(id, doing)| (id, doing, l.at)));
        // a transcript can hold a line twice, the second time after the task's end
        if let Some((id, file)) = l.started.filter(|(id, _)| !self.tasks.iter().any(|t| &t.id == id)) {
            let call = self.calls.iter().find(|(call, ..)| l.results.contains(call));
            let (title, started) = call.map_or((id.clone(), l.at), |(_, doing, at)| (doing.what.clone(), *at));
            self.tasks.push(Task { id, title, started, ended: None, file, output: None, count: None });
        }
        self.calls.retain(|(id, ..)| !l.results.contains(id));
        for (id, end) in l.ended {
            if let Some(t) = self.tasks.iter_mut().find(|t| t.id == id && t.ended.is_none()) {
                t.ended = Some((l.at, end));
                t.output = None;
            }
        }
    }
}

/// The end of the output file `path`; nothing for one that cannot be read, as those Windows
/// cleaned out of its temporary folder.
fn output(path: &Path) -> Output {
    let read = || -> io::Result<Output> {
        let mut file = File::open(path)?;
        let meta = file.metadata()?;
        file.seek(SeekFrom::Start(meta.len().saturating_sub(TAIL)))?;
        let mut bytes = Vec::new();
        file.read_to_end(&mut bytes)?;
        let text = lines::plain(&String::from_utf8_lossy(&bytes));
        let last: Vec<&str> = text.split(['\r', '\n']).filter(|l| !l.trim().is_empty()).collect();
        Ok(Output {
            tail: last[last.len().saturating_sub(TAIL_LINES)..].join("\n"),
            at: meta.modified().ok().filter(|_| meta.len() > 0),
            steps: steps(&text),
        })
    };
    read().unwrap_or_default()
}

/// The last `[12/173]` of a text, the way scripts, ninja and docker count their steps.
fn steps(text: &str) -> Option<(u32, u32)> {
    text.rsplit('[').find_map(|s| {
        let (done, total) = s.split_once(']')?.0.split_once('/')?;
        let (done, total) = (done.parse().ok()?, total.parse().ok()?);
        (total > 0 && done <= total).then_some((done, total))
    })
}

/// The steps of a running task, as its bar tells them; none once it went on with something it does not
/// count: they are all done, or their time is over and its last line has none.
fn bar(t: &Task, now: SystemTime) -> Option<(f32, String)> {
    let o = t.output.as_ref()?;
    let (done, total) = o.steps.filter(|(done, total)| done < total)?;
    let left = t.count.as_ref().and_then(|c| c.left(now));
    let text = match left {
        Some(Duration::ZERO) if o.tail.lines().last().and_then(steps).is_none() => return None,
        Some(Duration::ZERO) => format!("{done} of {total}, later than expected"),
        Some(d) => format!("{done} of {total}, about {} left", age(d)),
        None => format!("{done} of {total}"),
    };
    Some((done as f32 / total as f32, text))
}

/// The panel: each session that had a background task, in the graph's order.
pub fn show(ui: &mut Ui, snap: Option<&Snapshot>) {
    ui.heading("Tasks");
    // the panel keeps the size its content took on the first frame, before any sample
    ui.set_min_size(ui.available_size());
    let Some(s) = snap else { return };
    let sessions = s.nodes.iter().filter_map(|n| match n.item {
        Item::Proc(p) => s.sessions.get(&s.procs[p].pid),
        Item::Agent(_) => None,
    });
    let sessions: Vec<&Session> =
        sessions.filter(|ss| !ss.tasks.running.is_empty() || !ss.tasks.finished.is_empty()).collect();
    if sessions.is_empty() {
        ui.weak("No session ran a command or a subagent in the background.");
    }
    egui::ScrollArea::vertical().auto_shrink(false).show(ui, |ui| {
        for ss in sessions {
            ui.push_id(&ss.id, |ui| of_session(ui, ss));
            ui.add_space(8.0);
        }
    });
}

fn of_session(ui: &mut Ui, ss: &Session) {
    ui.add(Label::new(RichText::new(&ss.name).strong()).truncate());
    for call in &ss.tasks.calls {
        ui.add(Label::new(RichText::new(call).weak()).truncate());
    }
    for t in &ss.tasks.running {
        running(ui, t);
    }
    if let Some((last, _)) = ss.tasks.finished.first().and_then(|t| t.ended) {
        // while nothing runs, only this time shows that the panel still updates
        let title = format!("{} finished, the last {} ago", ss.tasks.ended, age(since(last)));
        CollapsingHeader::new(title).id_salt("finished").show(ui, |ui| {
            for t in &ss.tasks.finished {
                finished(ui, t);
            }
        });
    }
}

/// A running task: its title, its steps, since when it runs, and the last line it wrote.
fn running(ui: &mut Ui, t: &Task) {
    let o = t.output.clone().unwrap_or_default();
    let block = ui.scope(|ui| {
        ui.add_space(4.0);
        ui.add(Label::new(RichText::new(&t.title).color(BUSY)).wrap());
        if let Some((share, text)) = bar(t, SystemTime::now()) {
            ui.add(ProgressBar::new(share).text(text));
        }
        let wrote = o.at.map_or(String::new(), |at| format!(", last output {} ago", age(since(at))));
        ui.label(format!("for {}{wrote}", age(since(t.started))));
        if let Some(last) = o.tail.lines().last() {
            ui.add(Label::new(RichText::new(last).monospace().weak()).truncate().show_tooltip_when_elided(false));
        }
    });
    hover(block.response, t);
}

/// A task that ended, on one line: how, then its title.
fn finished(ui: &mut Ui, t: &Task) {
    let Some((_, end)) = t.ended else { return };
    let (word, color) = word(end);
    let row = ui.horizontal(|ui| {
        ui.colored_label(color, word);
        ui.add(Label::new(&t.title).truncate().show_tooltip_when_elided(false));
    });
    hover(row.response, t);
}

fn word(end: End) -> (&'static str, Color32) {
    match end {
        End::Completed => ("done", BUSY),
        End::Failed => ("failed", ALERT),
        End::Stopped => ("stopped", IDLE),
    }
}

/// The task's whole title, its times and its last lines, on hover.
fn hover(response: egui::Response, t: &Task) {
    let unix = |at: SystemTime| at.duration_since(UNIX_EPOCH).map_or(0, |d| d.as_secs());
    response.on_hover_ui(|ui| {
        ui.strong(&t.title);
        ui.label(at("started", unix(t.started)));
        if let Some((ended, end)) = t.ended {
            let took = age(ended.duration_since(t.started).unwrap_or_default());
            ui.label(format!("{}, took {took}", at(word(end).0, unix(ended))));
        }
        let tail = t.output.as_ref().map_or("", |o| &o.tail);
        ui.label(RichText::new(if tail.is_empty() { "No output." } else { tail }).monospace());
    });
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::Write;

    /// `s` seconds after the first line's time.
    fn sec(s: u64) -> SystemTime {
        UNIX_EPOCH + Duration::from_secs(1_798_452_000 + s)
    }

    /// A transcript line of `kind` written `s` seconds after the first, with `rest` in it.
    fn line(kind: &str, s: u64, rest: &str) -> String {
        format!(r#"{{"type":"{kind}","timestamp":"2026-12-28T10:{:02}:{:02}.000Z",{rest}}}"#, s / 60, s % 60) + "\n"
    }

    fn call(s: u64, id: &str, does: &str) -> String {
        let input = format!(r#"{{"command":"x","description":"{does}"}}"#);
        let block = format!(r#"{{"type":"tool_use","id":"{id}","name":"Bash","input":{input}}}"#);
        line("assistant", s, &format!(r#""message":{{"content":[{block}]}}"#))
    }

    fn result(s: u64, id: &str, result: &str) -> String {
        let block = format!(r#"{{"type":"tool_result","tool_use_id":"{id}","content":"ok"}}"#);
        line("user", s, &format!(r#""message":{{"content":[{block}]}},"toolUseResult":{result}"#))
    }

    fn said(tasks: &[Task]) -> Vec<(&str, Option<End>)> {
        tasks.iter().map(|t| (t.title.as_str(), t.ended.map(|e| e.1))).collect()
    }

    #[test]
    fn the_tasks_follow_a_transcript_that_grows() {
        let dir = std::env::temp_dir().join(format!("cagentmon-tasks-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let (path, out) = (dir.join("s.jsonl"), dir.join("b1.output"));
        std::fs::write(&out, "\x1b[2m[1/8] a\x1b[0m\r\n[2/8] b\n\n30 s  3 GB\n").unwrap();
        let started = serde_json::json!({"backgroundTaskId": "b1", "backgroundOutputPath": out}).to_string();
        let first = [
            call(0, "c0", "Left by the last run"),
            result(1, "c0", r#"{"backgroundTaskId":"b0"}"#),
            call(11, "c1", "Build"),
            result(12, "c1", &started),
            call(13, "c2", "Serve"),
            result(14, "c2", r#"{"backgroundTaskId":"b2"}"#),
            call(15, "c3", "Review"),
            result(16, "c3", r#"{"isAsync":true,"agentId":"a3"}"#),
            // a subagent waited for is no task
            call(17, "c4", "Look up"),
            result(18, "c4", r#"{"agentId":"a4"}"#),
            call(19, "c5", "List files"),
        ];
        std::fs::write(&path, first.concat()).unwrap();
        let mut reader = Reader::default();
        let t = reader.tasks(&path, sec(10));
        assert_eq!(t.calls, ["[Bash] List files"]);
        assert_eq!(said(&t.running), [("Build", None), ("Serve", None), ("Review", None)]);
        assert_eq!(said(&t.finished), [("Left by the last run", Some(End::Stopped))]);
        let o = t.running[0].output.as_ref().unwrap();
        assert_eq!((o.tail.as_str(), o.steps), ("[1/8] a\n[2/8] b\n30 s  3 GB", Some((2, 8))));

        // two ended at once, their line caught half written; the first one's start comes again after it
        let ended = "<task-notification>\\n<task-id>b1</task-id>\\n<task-id>a3</task-id>\\n<status>failed</status>";
        let ended = line("queue-operation", 61, &format!(r#""operation":"enqueue","content":"{ended}""#));
        let mut f = std::fs::OpenOptions::new().append(true).open(&path).unwrap();
        write!(f, "{}", &ended[..50]).unwrap();
        assert_eq!(reader.tasks(&path, sec(10)).running.len(), 3);
        let stop = result(70, "c6", r#"{"message":"Successfully stopped task: b2","task_id":"b2"}"#);
        write!(f, "{}{}{stop}", &ended[50..], first[3]).unwrap();
        std::fs::write(&out, "the end").unwrap();
        let t = reader.tasks(&path, sec(10));
        assert!(t.running.is_empty());
        let ends = [Some(End::Stopped), Some(End::Failed), Some(End::Failed), Some(End::Stopped)];
        assert_eq!(t.finished.iter().map(|t| t.ended.map(|e| e.1)).collect::<Vec<_>>(), ends);
        assert_eq!(t.finished[1].started, sec(11));
        assert_eq!(t.finished[1].ended, Some((sec(61), End::Failed)));
        assert_eq!(t.finished[1].output.as_ref().unwrap().tail, "the end");
        std::fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn the_count_goes_on_past_the_tasks_shown() {
        let path = std::env::temp_dir().join(format!("cagentmon-count-{}.jsonl", std::process::id()));
        let count = FINISHED + 1;
        let started = (0..count).map(|i| result(i as u64, "c", &format!(r#"{{"backgroundTaskId":"b{i}"}}"#)));
        std::fs::write(&path, started.collect::<String>()).unwrap();
        let t = Reader::default().tasks(&path, sec(60));
        std::fs::remove_file(&path).unwrap();
        assert_eq!((t.ended, t.finished.len()), (count, FINISHED));
    }

    #[test]
    fn the_time_left_comes_from_the_steps_done() {
        assert_eq!(steps("12/28/2026 [a/b] [9/8] [0/0]"), None);
        assert_eq!(steps("[1/3] x [log] [2/3"), Some((1, 3)));
        let count = |steps| Count::next(None, steps, sec(60), sec(0));
        assert_eq!(count((2, 8)).left(sec(70)), Some(Duration::from_secs(170)));
        assert_eq!(count((2, 8)).left(sec(900)), Some(Duration::ZERO));
        assert_eq!(count((0, 8)).left(sec(70)), None);
        // the same step written again is no progress, and a parallel one can come late
        let again = Count::next(Some(count((4, 8))), (4, 8), sec(90), sec(0));
        assert_eq!(again, count((4, 8)));
        assert_eq!(Count::next(Some(again), (3, 8), sec(90), sec(0)).from, (sec(0), 0));
    }

    /// 171 of 172 regions are built, then checked without a count, then others are built.
    #[test]
    fn a_count_that_is_over_leaves_the_bar_and_the_next_one_has_its_own_time() {
        let mut t = Task {
            id: String::new(),
            title: String::new(),
            started: sec(0),
            ended: None,
            file: None,
            output: None,
            count: None,
        };
        let mut shown = |line: &str, counted: (u32, u32), s: u64| {
            t.count = Some(Count::next(t.count.take(), counted, sec(s), sec(0)));
            t.output = Some(Output { tail: line.into(), at: Some(sec(s)), steps: Some(counted) });
            bar(&t, sec(s + 1)).map(|b| b.1)
        };
        assert_eq!(
            shown("[86/172] region", (86, 172), 860),
            Some(format!("86 of 172, about {} left", age(Duration::from_secs(859))))
        );
        assert_eq!(
            shown("[171/172] region", (171, 172), 1710),
            Some(format!("171 of 172, about {} left", age(Duration::from_secs(9))))
        );
        assert_eq!(shown("[171/172] region", (171, 172), 1740).unwrap(), "171 of 172, later than expected");
        assert_eq!(shown("6-6  40 pass", (171, 172), 1755), None);
        assert_eq!(shown("[1/256] region", (1, 256), 2000).unwrap(), "1 of 256");
        assert_eq!(
            shown("[3/256] region", (3, 256), 2020),
            Some(format!("3 of 256, about {} left", age(Duration::from_secs(2529))))
        );
        // all done, and still running
        assert_eq!(shown("[256/256] region", (256, 256), 9000), None);
        assert_eq!(shown("[260/260] region", (260, 260), 9100), None);
        assert!(shown("[261/270] region", (261, 270), 9130).unwrap().starts_with("261 of 270, about"));
    }

    #[test]
    fn the_panel_keeps_its_height_before_the_first_sample() {
        let ctx = eframe::egui::Context::default();
        let mut height = 0.0;
        let mut out = ctx.run_ui(Default::default(), |ui| {
            let panel = eframe::egui::Panel::bottom("tasks").resizable(true).default_size(300.0).min_size(80.0);
            height = panel.frame(eframe::egui::Frame::NONE).show(ui, |ui| show(ui, None)).response.rect.height();
        });
        out.textures_delta.clear();
        assert_eq!(height, 300.0);
    }
}
