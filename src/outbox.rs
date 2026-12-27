//! What the prompt of a followed transcript sends to its session: messages and
//! images, queued, typed into its terminal, then held until its transcript has them.

use crate::claude::Status;
use crate::paste::Pasted;

/// Seconds the queued messages wait after an image's path is pasted into
/// the session's prompt: Claude Code reads the file meanwhile, and an Enter
/// typed sooner sends the message without it. The README gives it too.
/// shortcut: a guess, not a check that the image arrived; raise it if images go missing.
pub const ATTACHING: f64 = 3.0;
/// Seconds between two tries of a queue that failed to go; in the README too.
const RETRY: f64 = 2.0;
/// Seconds from its send after which a sent message its transcript does not
/// have goes, once its session is idle or gone; in the README too. Longer
/// than the 2 s between two readings of the session's status
/// (`sample::INTERVAL`), which says busy once the session takes the message.
const SETTLE: f64 = 10.0;

/// Its times are in egui time.
#[derive(Default)]
pub struct Outbox {
    /// Messages not submitted to the session yet (`in_prompt` of them may sit
    /// in its prompt): they go together, each on a new line, once no dialog is open.
    queued: Vec<String>,
    /// How many of `queued` are in the session's prompt already, their Enter
    /// not typed: a dialog opened in between, most likely.
    in_prompt: usize,
    /// The images to go with the next message.
    images: Vec<Pasted>,
    /// What each delivery typed with its Enter (its queued messages, each on a
    /// new line), and when, until the transcript has it or `settle` drops it.
    sent: Vec<(String, f64)>,
    /// When the last image's path was pasted into the session's prompt.
    pasted_at: Option<f64>,
    /// When typing what waits last failed.
    failed_at: Option<f64>,
    /// Why the last image was not taken, or the last typing failed.
    pub error: Option<String>,
}

impl Outbox {
    /// Queues a message; an empty one only for the images it goes with.
    /// Returns whether there was something to send.
    pub fn queue(&mut self, text: &str) -> bool {
        let b_some = !text.is_empty() || (self.queued.is_empty() && !self.images.is_empty());
        if b_some {
            self.queued.push(text.to_string());
            self.error = None;
        }
        b_some
    }

    /// Queues an image, or keeps why there is none.
    pub fn attach(&mut self, image: Result<Pasted, String>) {
        self.error = image.map(|p| self.images.push(p)).err();
    }

    /// The images to go with the next message, typed into the prompt already or not.
    pub fn images(&self) -> &[Pasted] {
        &self.images
    }

    /// What is not typed into the session yet, messages then images, in one
    /// line; none when nothing waits.
    pub fn waiting(&self) -> Option<String> {
        let images = self.images.iter().filter(|p| !p.b_typed).count();
        if self.queued.is_empty() && images == 0 {
            return None;
        }
        let mut parts: Vec<String> = self.queued.iter().filter(|q| !q.is_empty()).cloned().collect();
        match images {
            0 => {}
            1 => parts.push("1 image".into()),
            n => parts.push(format!("{n} images")),
        }
        Some(parts.join(" · "))
    }

    /// The messages typed into the session that its transcript does not have
    /// yet, oldest first; an empty one held images alone.
    pub fn sent(&self) -> impl Iterator<Item = &str> {
        self.sent.iter().map(|s| s.0.as_str())
    }

    /// Drops what is not typed into the session yet. Once only the Enter of
    /// typed messages is left, drops those too: their text stays in the
    /// terminal's prompt, to send or clear there.
    pub fn drop_waiting(&mut self) {
        let kept = if self.in_prompt < self.queued.len() { self.in_prompt } else { 0 };
        self.queued.truncate(kept);
        self.in_prompt = kept;
        self.images.retain(|p| p.b_typed);
    }

    /// Types what waits into the session with `paste` (`terminal::paste`, to
    /// call while the session takes messages): the paths of the images not
    /// pasted yet at once, then the queued messages and Enter, `ATTACHING`
    /// seconds after the last image. A failed try waits `RETRY` seconds for
    /// the next, and types again only what did not go.
    pub fn deliver(&mut self, now: f64, paste: impl FnOnce(&[String], bool) -> Result<(), (usize, String)>) {
        if self.failed_at.is_some_and(|at| now - at < RETRY) {
            return;
        }
        let paths: Vec<String> =
            self.images.iter().filter(|p| !p.b_typed).map(|p| p.path.display().to_string()).collect();
        let result = if !paths.is_empty() {
            let result = paste(&paths, false);
            let n = result.as_ref().map_or_else(|e| e.0, |_| paths.len());
            self.images.iter_mut().filter(|p| !p.b_typed).take(n).for_each(|p| p.b_typed = true);
            if n > 0 {
                self.pasted_at = Some(now);
            }
            result
        } else if !self.queued.is_empty() && self.pasted_at.is_none_or(|at| now - at >= ATTACHING) {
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
            let result = paste(std::slice::from_ref(&text), true);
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
        self.error = result.err().map(|e| e.1);
        if self.error.is_some() {
            self.failed_at = Some(now);
        }
    }

    /// The transcript has a message of the user's, `said`, typed here or in the terminal.
    pub fn arrived(&mut self, said: &str) {
        // whole words: a short message ("ok") is not one inside another word
        let said = format!(" {} ", words(said));
        let held = |s: &(String, f64)| match words(&s.0) {
            // a message of images alone
            w if w.is_empty() => said.contains("[Image #"),
            w => said.contains(&format!(" {w} ")),
        };
        // Claude Code joins the messages queued during a turn into one:
        // the newest sent message it holds goes, and the older ones, taken before it
        if let Some(i) = self.sent.iter().rposition(held) {
            self.sent.drain(..=i);
        }
    }

    /// The transcript has a message that took the images in the session's
    /// prompt, pasted there from here or in its terminal.
    pub fn images_arrived(&mut self) {
        self.images.retain(|p| !p.b_typed);
    }

    /// Drops the messages sent over `SETTLE` seconds ago, once their session runs
    /// no turn or is gone (none): the transcript will not show them word for word (a
    /// slash command with arguments, written as tags; text edited in the
    /// terminal's prompt before its Enter).
    pub fn settle(&mut self, now: f64, session: Option<&Status>) {
        if matches!(session, None | Some(Status::Idle | Status::Shell | Status::Unknown(_))) {
            self.sent.retain(|s| now - s.1 < SETTLE);
        }
    }
}

/// `s` with each run of white space as one space, ends trimmed: a message's
/// line breaks may come back as `\r\n`.
fn words(s: &str) -> String {
    s.split_whitespace().collect::<Vec<_>>().join(" ")
}

#[cfg(test)]
mod tests {
    use super::*;
    use eframe::egui::{Color32, ColorImage, Context};

    fn image(ctx: &Context) -> Result<Pasted, String> {
        Pasted::new(ctx, std::sync::Arc::new(ColorImage::new([1, 1], vec![Color32::RED])))
    }

    fn queued(messages: &[&str]) -> Outbox {
        let mut out = Outbox::default();
        for m in messages {
            assert!(out.queue(m));
        }
        out
    }

    fn sent(out: &Outbox) -> Vec<&str> {
        out.sent().collect()
    }

    #[test]
    fn images_go_first_then_the_messages_once_they_are_read() {
        let ctx = Context::default();
        let mut out = Outbox::default();
        assert!(!out.queue(""), "nothing to send");
        out.attach(image(&ctx));
        assert!(out.queue("one") && out.queue(r"two in C:\tools\"));
        assert!(!out.queue(""), "the images go with the messages already");
        assert_eq!(out.waiting().as_deref(), Some(r"one · two in C:\tools\ · 1 image"));
        let path = out.images()[0].path.display().to_string();
        let mut typed: Vec<(Vec<String>, bool)> = Vec::new();
        let mut deliver = |out: &mut Outbox, now: f64| {
            out.deliver(now, |pastes, b_enter| {
                typed.push((pastes.to_vec(), b_enter));
                Ok(())
            });
        };
        // the image's path at once, no Enter
        deliver(&mut out, 11.0);
        assert!(out.images()[0].b_typed && out.waiting().is_some());
        // the messages wait while Claude Code reads the image
        deliver(&mut out, 11.0 + ATTACHING - 0.5);
        deliver(&mut out, 11.0 + ATTACHING);
        // nothing left to type
        deliver(&mut out, 20.0);
        assert_eq!(typed, [(vec![path], false), (vec![" one\ntwo in C:\\tools\\".to_string()], true)]);
        assert!(out.waiting().is_none() && out.images().is_empty());
    }

    #[test]
    fn a_queue_that_fails_keeps_its_messages_and_tries_again_later() {
        let mut out = queued(&["one"]);
        let mut tries = 0;
        for now in [10.0, 10.0 + RETRY - 0.5] {
            out.deliver(now, |_, _| {
                tries += 1;
                Err((0, "the session waits on a dialog".to_string()))
            });
        }
        assert_eq!((tries, out.waiting().as_deref()), (1, Some("one")));
        assert_eq!(out.error.as_deref(), Some("the session waits on a dialog"));
        out.deliver(10.0 + RETRY, |_, _| Ok(()));
        assert!(out.waiting().is_none() && out.error.is_none());
    }

    #[test]
    fn a_dialog_between_the_text_and_its_enter_leaves_only_the_rest_to_type() {
        let mut typed = Vec::new();
        let mut deliver = |out: &mut Outbox, now: f64, b_dialog: bool| {
            out.deliver(now, |pastes, b_enter| {
                assert!(b_enter);
                typed.push(pastes.concat());
                // the text went in, then a dialog opened before the Enter
                if b_dialog { Err((1, "the session waits on a dialog".to_string())) } else { Ok(()) }
            });
        };
        let mut out = queued(&["one"]);
        deliver(&mut out, 10.0, true);
        // nothing queued since: only the Enter
        deliver(&mut out, 10.0 + RETRY, false);
        out.queue("two");
        deliver(&mut out, 20.0, true);
        // queued since: below the text already in the prompt
        out.queue("three");
        deliver(&mut out, 20.0 + RETRY, false);
        assert_eq!(typed, ["one", "", "two", "\nthree"]);
        assert_eq!((out.waiting(), sent(&out)), (None, vec!["one", "two\nthree"]));
    }

    #[test]
    fn the_cross_drops_what_is_not_typed_then_the_enter_left() {
        let mut out = queued(&["one"]);
        out.deliver(10.0, |_, _| Err((1, "the session waits on a dialog".to_string())));
        out.queue("two");
        out.drop_waiting();
        // "one" sits in the terminal's prompt, its Enter still to come
        assert_eq!(out.waiting().as_deref(), Some("one"));
        out.drop_waiting();
        assert_eq!(out.waiting(), None);
        // typed anew, not below a message dropped
        out.queue("three");
        out.deliver(20.0, |pastes, _| {
            assert_eq!(pastes, ["three"]);
            Ok(())
        });
        assert_eq!(sent(&out), ["three"]);
    }

    #[test]
    fn a_sent_message_stays_until_the_transcript_has_it() {
        let mut out = queued(&["one", "two"]);
        let send = |out: &mut Outbox, now: f64| out.deliver(now, |_, _| Ok(()));
        send(&mut out, 10.0);
        out.queue("three");
        send(&mut out, 20.0);
        assert_eq!(sent(&out), ["one\ntwo", "three"]);
        // a message typed in the terminal
        out.arrived("other");
        assert_eq!(sent(&out).len(), 2);
        // its line break as \r\n, after an image's placeholder
        out.arrived("[Image #1] one\r\ntwo");
        assert_eq!(sent(&out), ["three"]);
        // not inside another word
        out.arrived("threefold");
        assert_eq!(sent(&out), ["three"]);
        // sent apart during a turn, joined by Claude Code into one line
        out.queue("four");
        send(&mut out, 30.0);
        out.arrived("three\nfour");
        assert!(sent(&out).is_empty());
    }

    #[test]
    fn a_message_of_images_alone_waits_for_its_placeholder() {
        let ctx = Context::default();
        let mut out = Outbox::default();
        out.attach(image(&ctx));
        out.attach(image(&ctx));
        out.deliver(10.0, |_, _| Err((1, "the session waits on a dialog".to_string())));
        // one typed: it went with a message sent from the terminal, the other still waits
        assert_eq!(out.waiting().as_deref(), Some("1 image"));
        out.images_arrived();
        assert_eq!(out.images().iter().map(|p| p.b_typed).collect::<Vec<_>>(), [false]);
        out.deliver(20.0, |_, _| Ok(()));
        assert!(out.queue(""));
        out.deliver(30.0, |pastes, b_enter| {
            assert_eq!((pastes, b_enter), (&[" ".to_string()][..], true));
            Ok(())
        });
        out.arrived("other");
        assert_eq!(sent(&out), [""]);
        out.arrived("[Image #2]");
        assert!(sent(&out).is_empty());
        out.attach(Err("no image".into()));
        assert_eq!((out.error.as_deref(), out.images().len()), (Some("no image"), 0));
    }

    #[test]
    fn a_sent_message_never_seen_goes_once_its_session_is_idle_or_gone() {
        let left = |now: f64, session: Option<Status>| {
            let mut out = queued(&["/model opus"]);
            out.deliver(10.0, |_, _| Ok(()));
            out.settle(now, session.as_ref());
            sent(&out).len()
        };
        for busy in [Status::Busy, Status::Question, Status::Waiting(String::new())] {
            assert_eq!(left(100.0, Some(busy)), 1);
        }
        assert_eq!([left(10.0 + SETTLE - 0.5, Some(Status::Idle)), left(10.0 + SETTLE, Some(Status::Idle))], [1, 0]);
        assert_eq!([left(10.0 + SETTLE - 0.5, None), left(10.0 + SETTLE, None)], [1, 0]);
    }
}
