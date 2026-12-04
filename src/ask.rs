//! A question Claude asks with AskUserQuestion, in a followed transcript:
//! read from it, or from what the PreToolUse hook saved for a terminal
//! session, shown in its cell as the VS Code extension lays it out, and
//! answered by typing the keys of Claude Code's terminal dialog.

use std::fs;
use std::io::Read;
use std::path::PathBuf;
use std::sync::{Arc, Mutex};
use std::time::SystemTime;

use eframe::egui::{self, Button, Color32, RichText, TextEdit, Ui};
use serde_json::Value;

use crate::act::{self, Key};
use crate::claude::{Session, WAITING_QUESTION};

/// The Claude Code versions whose question dialog takes the keys of `keys`.
/// shortcut: mapped from 2.1.332's code; 2.1.334 checked against it, 2.1.336
/// against 2.1.334, each live too; map a new version's dialog before adding it
/// (`tools/dialog-diff.py`).
const MAPPED: [&str; 3] = ["2.1.332", "2.1.334", "2.1.336"];
const ALERT: Color32 = Color32::from_rgb(210, 70, 70);

/// One question of the dialog.
#[derive(Debug, PartialEq)]
struct Question {
    header: String,
    text: String,
    b_multi: bool,
    /// Each option's label and description.
    options: Vec<(String, String)>,
    /// An option shows a preview: that dialog takes other keys.
    b_preview: bool,
}

/// What is picked for one question.
#[derive(Clone, Default)]
struct Pick {
    chosen: Vec<bool>,
    /// The free answer is picked, with `other` as its text.
    b_other: bool,
    other: String,
}

/// The result of typing the answers, once its thread is done: on a
/// failure, how many keys it typed first, and why.
type Sent = Arc<Mutex<Option<Result<(), (usize, String)>>>>;

/// An AskUserQuestion call its transcript has not answered yet, with what
/// is picked so far.
pub struct Asked {
    /// Its tool_use id, which the tool_result answering it names.
    pub id: String,
    questions: Vec<Question>,
    picks: Vec<Pick>,
    /// Set once Submit answers was clicked; cleared by a failure that typed nothing.
    sent: Option<Sent>,
    /// Why the last Submit typed nothing.
    error: Option<String>,
}

/// The question a transcript line asks, when it calls AskUserQuestion.
pub fn asked(v: &Value) -> Option<Asked> {
    let call = v["message"]["content"]
        .as_array()?
        .iter()
        .find(|b| b["type"] == "tool_use" && b["name"] == "AskUserQuestion")?;
    from_call(call["id"].as_str()?, &call["input"])
}

/// Where the hook saves each session's last question: `%LOCALAPPDATA%\cagentmon\asked`.
fn saved_dir() -> PathBuf {
    std::env::var_os("LOCALAPPDATA").map_or_else(std::env::temp_dir, PathBuf::from).join("cagentmon").join("asked")
}

/// Saves what Claude Code gives its PreToolUse hook for AskUserQuestion, as
/// `<session id>.json`: a terminal session writes the question into its
/// transcript only once the dialog has closed. `cagentmon.exe --asked` runs it.
pub fn save(input: impl Read) -> Result<(), String> {
    let v: Value = serde_json::from_reader(input).map_err(|e| format!("unreadable hook input: {e}"))?;
    let session = v["session_id"]
        .as_str()
        // it names the file: no path in it
        .filter(|s| !s.is_empty() && s.chars().all(|c| c.is_ascii_alphanumeric() || c == '-'))
        .ok_or("no session id in the hook input")?;
    let dir = saved_dir();
    let fail = |e: std::io::Error| format!("cannot save the question in {}: {e}", dir.display());
    fs::create_dir_all(&dir).map_err(fail)?;
    // whole or not at all: cagentmon may read it at any time
    let part = dir.join(format!("{session}.part"));
    fs::write(&part, v.to_string()).map_err(fail)?;
    fs::rename(&part, dir.join(format!("{session}.json"))).map_err(fail)
}

/// The last question the hook saved for `session`, and when.
pub fn saved(session: &str) -> Option<(SystemTime, Asked)> {
    let file = saved_dir().join(format!("{session}.json"));
    let at = fs::metadata(&file).ok()?.modified().ok()?;
    let v: Value = serde_json::from_slice(&fs::read(&file).ok()?).ok()?;
    let id = v["tool_use_id"].as_str().filter(|_| v["tool_name"] == "AskUserQuestion")?;
    Some((at, from_call(id, &v["tool_input"])?))
}

/// The questions of the AskUserQuestion call `id`, from its input.
fn from_call(id: &str, input: &Value) -> Option<Asked> {
    let text = |v: &Value| v.as_str().unwrap_or("").to_string();
    let questions: Vec<Question> = input["questions"]
        .as_array()?
        .iter()
        .map(|q| {
            let options = q["options"].as_array().map_or(&[][..], Vec::as_slice);
            Question {
                header: text(&q["header"]),
                text: text(&q["question"]),
                b_multi: q["multiSelect"] == true,
                options: options.iter().map(|o| (text(&o["label"]), text(&o["description"]))).collect(),
                b_preview: options.iter().any(|o| !o["preview"].is_null()),
            }
        })
        .collect();
    let picks = questions.iter().map(|q| Pick { chosen: vec![false; q.options.len()], ..Pick::default() }).collect();
    Some(Asked { id: id.to_string(), questions, picks, sent: None, error: None })
}

/// Whether a transcript line holds the result of the call `id`: answered, cancelled or refused.
pub fn answers(v: &Value, id: &str) -> bool {
    v["message"]["content"].as_array().is_some_and(|c| c.iter().any(|b| b["type"] == "tool_result" && b["tool_use_id"] == id))
}

/// Whether cagentmon can type the answers to `a` into the terminal of `ss`
/// now, or why not. `b_fresh`: the hook saved `a` as the session's current
/// wait began, so its terminal shows this question and no other dialog.
pub fn answerable(a: &Asked, ss: &Session, b_fresh: bool) -> Result<(), String> {
    if ss.entrypoint != "cli" || !matches!(ss.kind.as_str(), "interactive" | "") {
        return Err("only a session at its prompt in a terminal takes typed answers: answer in its window".into());
    }
    if !MAPPED.contains(&ss.version.as_str()) {
        let known = MAPPED.join(", ");
        return Err(format!("cagentmon knows the question dialog of Claude Code {known}, not {}: answer in its terminal", ss.version));
    }
    if a.questions.iter().any(|q| q.b_preview) {
        return Err("a question with previews takes other keys: answer in its terminal".into());
    }
    if !(ss.status == "waiting" && ss.waiting_for == WAITING_QUESTION) {
        let now = if ss.waiting_for.is_empty() { &ss.status } else { &ss.waiting_for };
        return Err(format!("its terminal does not show the question now ({now})"));
    }
    // other dialogs say WAITING_QUESTION too (an MCP server's form): only the question saved for this wait
    // shortcut: such a dialog opening over a fresh question goes unseen; Claude Code's file says no more
    if !b_fresh {
        return Err("its terminal waits on another dialog, or the hook saved no copy of this question".into());
    }
    Ok(())
}

/// Deletes the copy the hook saved for `session` once its transcript has
/// answered it, unless a newer question replaced it.
pub fn forget(session: &str, id: &str) {
    if saved(session).is_some_and(|(_, a)| a.id == id) {
        // shortcut: a copy that stays is skipped all the same, as answered (Watch.done)
        _ = fs::remove_file(saved_dir().join(format!("{session}.json")));
    }
}

/// Whether each question has its answer: a picked option, or a free answer with text.
fn complete(picks: &[Pick]) -> bool {
    picks.iter().all(|p| if p.b_other { !p.other.trim().is_empty() } else { p.chosen.contains(&true) })
}

/// The keys that give `picks` as the answers to `questions` in Claude Code
/// 2.1.332's terminal dialog, which opens on the first option of the first
/// question. Esc, an Enter on an empty free answer, and the digit after the
/// free answer's ("Chat about this") would each drop the answers: none is typed.
fn keys(questions: &[Question], picks: &[Pick]) -> Vec<Key> {
    let mut keys = Vec::new();
    for (q, p) in questions.iter().zip(picks) {
        let free = p.other.trim().to_string();
        if !q.b_multi {
            match p.chosen.iter().position(|&b| b) {
                // its digit picks it, then opens the next question, the review, or submits
                Some(i) if !p.b_other => keys.push(Key::Text((i + 1).to_string())),
                // the digit after the options goes into the free answer while it is empty; Enter answers
                _ => keys.extend([Key::Text((q.options.len() + 1).to_string()), Key::Text(free), Key::Enter]),
            }
        } else {
            // down from the first option, Space on each picked one, to the free answer under them
            for &b in &p.chosen {
                if b {
                    keys.push(Key::Text(" ".into()));
                }
                keys.push(Key::Down);
            }
            if p.b_other {
                keys.push(Key::Text(free));
            }
            // down to Next, or Submit on the last question: Enter in the free answer would not leave it
            keys.extend([Key::Down, Key::Enter]);
        }
    }
    // several questions, or a multiple-choice one, end on a review, on Submit answers
    if questions.len() > 1 || questions.iter().any(|q| q.b_multi) {
        keys.push(Key::Enter);
    }
    keys
}

/// The question in a cell: each one with its options, one or several, a
/// free answer, then Submit answers. `target` is its session's PID and
/// process start, or why it cannot be answered from here.
pub fn show(ui: &mut Ui, a: &mut Asked, target: Result<(u32, u64), String>) {
    let done = a.sent.as_ref().and_then(|s| s.lock().unwrap_or_else(|e| e.into_inner()).clone());
    // nothing typed: the dialog is as it was, so Submit may try again
    if let Some(Err((0, e))) = &done {
        a.error = Some(e.clone());
        a.sent = None;
    }
    let b_typing = a.sent.is_some() && done.is_none();
    egui::Frame::group(ui.style()).show(ui, |ui| {
        ui.add_enabled_ui(a.sent.is_none(), |ui| {
            for (i, (q, p)) in a.questions.iter().zip(&mut a.picks).enumerate() {
                pick(ui, q, p, (&a.id, i));
            }
        });
        ui.horizontal_wrapped(|ui| {
            let why = match &target {
                Err(why) => Some(why.as_str()),
                Ok(_) if !complete(&a.picks) => Some("answer each question first"),
                Ok(_) => None,
            };
            let submit = ui.add_enabled(why.is_none() && a.sent.is_none(), Button::new("Submit answers")).on_hover_text(
                "Types the dialog's keys into its terminal, from where the dialog opened: \
                 once you have moved in it there, answer there",
            );
            if submit.clicked()
                && let Ok((pid, start)) = target
            {
                let plan = keys(&a.questions, &a.picks);
                let sent: Sent = Arc::default();
                a.sent = Some(sent.clone());
                a.error = None;
                let ctx = ui.ctx().clone();
                // a key every 350 ms: seconds of typing, off the window's thread
                std::thread::spawn(move || {
                    // a panic may come after some keys: no second try then
                    let result = std::panic::catch_unwind(|| act::answer(pid, start, &plan))
                        .unwrap_or_else(|_| Err((1, "the typing stopped on an internal error".into())));
                    *sent.lock().unwrap_or_else(|e| e.into_inner()) = Some(result);
                    ctx.request_repaint();
                });
            }
            match (&done, why) {
                _ if b_typing => {
                    ui.spinner();
                    ui.label("typing the answers into its terminal…");
                }
                (Some(Ok(())), _) => _ = ui.label("typed: its transcript shows the answer once the dialog takes it"),
                (Some(Err((_, e))), _) if a.sent.is_some() => {
                    _ = ui.colored_label(ALERT, format!("{e}: answer in its terminal"));
                }
                _ if a.error.is_some() => _ = ui.colored_label(ALERT, a.error.as_deref().unwrap_or_default()),
                (_, Some(why)) => _ = ui.label(RichText::new(why).weak()),
                (_, None) => {}
            }
        });
    });
}

/// One question: its header and text, its options, and its free answer.
fn pick(ui: &mut Ui, q: &Question, p: &mut Pick, id: (&str, usize)) {
    ui.label(RichText::new(&q.header).small().strong());
    ui.label(RichText::new(&q.text).strong());
    for (k, (label, description)) in q.options.iter().enumerate() {
        if q.b_multi {
            ui.checkbox(&mut p.chosen[k], label.as_str());
        } else if ui.radio(p.chosen[k] && !p.b_other, label.as_str()).clicked() {
            p.chosen.iter_mut().enumerate().for_each(|(j, c)| *c = j == k);
            p.b_other = false;
        }
        if !description.is_empty() {
            ui.indent(("description", id, k), |ui| ui.label(RichText::new(description).small().weak()));
        }
    }
    ui.horizontal(|ui| {
        let other = if q.b_multi { ui.checkbox(&mut p.b_other, "") } else { ui.radio(p.b_other, "") };
        let hint = if q.b_multi { "Type something" } else { "Type something." };
        let edit = ui.add(TextEdit::singleline(&mut p.other).id_salt(("other", id)).desired_width(f32::INFINITY).hint_text(hint));
        // typing picks the free answer, as in the dialog
        if (other.clicked() && !q.b_multi) || (edit.changed() && !p.other.is_empty()) {
            p.b_other = true;
            if !q.b_multi {
                p.chosen.fill(false);
            }
        }
    });
    ui.add_space(4.0);
}

#[cfg(test)]
mod tests {
    use super::*;

    fn question(b_multi: bool, n: usize) -> Question {
        Question {
            header: "h".into(),
            text: "q".into(),
            b_multi,
            options: (1..=n).map(|i| (format!("o{i}"), String::new())).collect(),
            b_preview: false,
        }
    }

    fn picked(n: usize, on: &[usize], other: &str) -> Pick {
        Pick { chosen: (1..=n).map(|i| on.contains(&i)).collect(), b_other: !other.is_empty(), other: other.into() }
    }

    fn text(s: &str) -> Key {
        Key::Text(s.into())
    }

    #[test]
    fn keys_follow_the_dialog_of_2_1_332() {
        use Key::{Down, Enter};
        // one single-select question, option 3: its digit submits at once
        assert_eq!(keys(&[question(false, 4)], &[picked(4, &[3], "")]), [text("3")]);
        // a free answer: the digit after the options, the text, Enter
        assert_eq!(keys(&[question(false, 3)], &[picked(3, &[], "hello")]), [text("4"), text("hello"), Enter]);
        // one multi-select question, 1 and 3 of 3: Space and Down from the top, Submit, then the review
        let multi = [text(" "), Down, Down, text(" "), Down, Down, Enter, Enter];
        assert_eq!(keys(&[question(true, 3)], &[picked(3, &[1, 3], "")]), multi);
        // two questions: a digit, then 2 and 4 of 4 with a free answer, Submit, then the review
        let plan = keys(&[question(false, 3), question(true, 4)], &[picked(3, &[2], ""), picked(4, &[2, 4], "x")]);
        let expected = [text("2"), Down, text(" "), Down, Down, text(" "), Down, text("x"), Down, Enter, Enter];
        assert_eq!(plan, expected);
    }

    #[test]
    fn the_hook_saves_the_question_for_its_session() {
        let session = format!("test-{}", std::process::id());
        let input = format!(
            r#"{{"session_id":"{session}","hook_event_name":"PreToolUse","tool_name":"AskUserQuestion","tool_use_id":"toolu_9",
            "tool_input":{{"questions":[{{"question":"Which?","header":"Pick","multiSelect":false,"options":[{{"label":"A","description":""}},{{"label":"B","description":""}}]}}]}}}}"#
        );
        save(input.as_bytes()).unwrap();
        let (at, a) = saved(&session).unwrap();
        assert_eq!((a.id.as_str(), a.questions.len(), a.picks[0].chosen.len()), ("toolu_9", 1, 2));
        assert!(SystemTime::now().duration_since(at).unwrap().as_secs() < 60);
        // answered: another id leaves it, its own deletes it
        forget(&session, "toolu_8");
        assert!(saved(&session).is_some());
        forget(&session, "toolu_9");
        assert!(saved(&session).is_none());
        // a session id that is a path is refused
        assert!(save(r#"{"session_id":"..\\x","tool_name":"AskUserQuestion"}"#.as_bytes()).is_err());
        assert!(save("not json".as_bytes()).is_err());
    }

    #[test]
    fn a_question_needs_an_option_or_a_free_answer_with_text() {
        assert!(complete(&[picked(2, &[1], ""), picked(2, &[], "x")]));
        assert!(!complete(&[picked(2, &[], "")]));
        // the free answer picked, still empty: its Enter would cancel the dialog
        assert!(!complete(&[Pick { chosen: vec![false, true], b_other: true, other: " ".into() }]));
    }

    #[test]
    fn a_question_is_read_from_its_call_and_answered_by_its_result() {
        let call = r#"{"type":"assistant","message":{"content":[{"type":"tool_use","id":"toolu_1","name":"AskUserQuestion",
            "input":{"questions":[{"question":"Which?","header":"Pick","multiSelect":true,
            "options":[{"label":"A","description":"first"},{"label":"B","description":"second"}]}]}}]}}"#;
        let a = asked(&serde_json::from_str(&call.replace('\n', "")).unwrap()).unwrap();
        assert_eq!(a.id, "toolu_1");
        let mut expected = question(true, 0);
        (expected.header, expected.text) = ("Pick".into(), "Which?".into());
        expected.options = vec![("A".into(), "first".into()), ("B".into(), "second".into())];
        assert_eq!(a.questions, [expected]);
        assert_eq!(a.picks[0].chosen, [false, false]);
        let result: Value = serde_json::from_str(r#"{"type":"user","message":{"content":[{"type":"tool_result","tool_use_id":"toolu_1","content":"ok"}]}}"#).unwrap();
        assert!(answers(&result, "toolu_1") && !answers(&result, "toolu_2"));
        assert!(asked(&result).is_none());
    }
}
