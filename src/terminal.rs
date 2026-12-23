//! A session's terminal, from outside: what its console shows, and the keys
//! typed into it (`/compact`, the messages of a prompt, the answers to a
//! question), each only while the session is there to take them.

use std::io::{Read, Write};
use std::os::windows::process::CommandExt;
use std::process::{Command, Stdio};
use std::sync::Mutex;
use std::time::Duration;

use windows::Win32::Foundation::{CloseHandle, GENERIC_READ, GENERIC_WRITE, HANDLE};
use windows::Win32::Storage::FileSystem::{
    CreateFileW, FILE_FLAGS_AND_ATTRIBUTES, FILE_SHARE_READ, FILE_SHARE_WRITE, OPEN_EXISTING,
};
use windows::Win32::System::Console::{
    AttachConsole, CONSOLE_SCREEN_BUFFER_INFO, COORD, FreeConsole, GetConsoleScreenBufferInfo, GetStdHandle,
    INPUT_RECORD, INPUT_RECORD_0, KEY_EVENT, KEY_EVENT_RECORD, KEY_EVENT_RECORD_0, ReadConsoleOutputCharacterW,
    STD_ERROR_HANDLE, STD_INPUT_HANDLE, STD_OUTPUT_HANDLE, SetStdHandle, WriteConsoleInputW,
};
use windows::core::{PCWSTR, w};

use crate::act::{CREATE_NO_WINDOW, is_same_process};
use crate::claude::{Status, status_now};

/// The Down arrow's virtual-key code.
const VK_DOWN: u16 = 0x28;
/// Time between two pastes, or a text and its Enter: in the same burst, a
/// prompt could read the Enter as part of a paste.
const GAP: Duration = Duration::from_millis(150);
/// Time between two keys of an answer: the dialog drops a pick that comes
/// too soon after the last one (about 250 ms in 2.1.332's sibling dialogs).
const STEP: Duration = Duration::from_millis(350);

/// Types `text` on one line, then Enter, into the prompt of session `pid`,
/// only while it is idle: else says why, and whether the text went without its Enter.
pub fn send(pid: u32, start: u64, text: &str) -> Result<(), String> {
    type_into(&Terminal { pid, start }, &[keys(&one_line(text)), keys("\r")], GAP, Status::takes_typing)
        .map_err(|(typed, e)| if typed == 0 { e } else { format!("{e}; {text} is in its prompt, not sent") })
}

/// Pastes each non-empty one of `pastes` into the prompt of session `pid` as a
/// terminal pastes text (bracketed: a line break does not submit), then
/// types Enter when `b_enter`. Claude Code 2.1.334 attaches an image when a
/// whole paste is the absolute path of a PNG, JPEG, GIF or WebP file. Each
/// goes only while the session takes messages, never into a dialog, whose
/// keys they would be. On a failure: how many of the non-empty pastes and the
/// Enter it typed first, and why.
pub fn paste(pid: u32, start: u64, pastes: &[String], b_enter: bool) -> Result<(), (usize, String)> {
    let mut batches: Vec<_> = pastes.iter().filter(|t| !t.is_empty()).map(|t| keys(&bracketed(t))).collect();
    if b_enter {
        batches.push(keys("\r"));
    }
    type_into(&Terminal { pid, start }, &batches, GAP, Status::takes_messages)
}

/// One step of typing into Claude's question dialog.
#[derive(Clone, Debug, PartialEq)]
pub enum Key {
    /// Characters, on one line as `send` types them.
    Text(String),
    Down,
    Enter,
}

/// Types `plan` into the question dialog of session `pid`, each key only
/// while the session waits on a question, so that none lands in the prompt
/// once the dialog has closed. On a failure: how many keys it typed first, and why.
pub fn answer(pid: u32, start: u64, plan: &[Key]) -> Result<(), (usize, String)> {
    /// The sessions being answered: two plans at once would mix their keys.
    static ANSWERING: Mutex<Vec<u32>> = Mutex::new(Vec::new());
    struct Answering(u32);
    impl Drop for Answering {
        fn drop(&mut self) {
            ANSWERING.lock().unwrap_or_else(|e| e.into_inner()).retain(|&p| p != self.0);
        }
    }
    {
        let mut busy = ANSWERING.lock().unwrap_or_else(|e| e.into_inner());
        if busy.contains(&pid) {
            return Err((0, "its answers are still being typed".into()));
        }
        busy.push(pid);
    }
    let _answering = Answering(pid);
    let batches: Vec<_> = plan
        .iter()
        .map(|key| match key {
            Key::Text(text) => keys(&one_line(text)),
            Key::Down => arrow(VK_DOWN),
            Key::Enter => keys("\r"),
        })
        .collect();
    type_into(&Terminal { pid, start }, &batches, STEP, Status::takes_answers).map_err(|(typed, e)| match typed {
        0 => (0, e),
        _ => (typed, format!("{e}, after {typed} of {} keys", plan.len())),
    })
}

/// Where keys go, read again before each write: the sample is up to 2 s old.
trait Target {
    /// Whether the session's process still runs.
    fn is_running(&self) -> Result<bool, String>;
    /// What its session file says now; none when it cannot be read.
    fn status(&self) -> Option<Status>;
    /// Types `keys` at once, after any text already there.
    fn write(&self, keys: &[INPUT_RECORD]) -> Result<(), String>;
}

/// The console of the session whose process `pid` started at `start`.
struct Terminal {
    pid: u32,
    start: u64,
}

impl Target for Terminal {
    fn is_running(&self) -> Result<bool, String> {
        is_same_process(self.pid, self.start)
    }

    fn status(&self) -> Option<Status> {
        status_now(self.pid)
    }

    fn write(&self, keys: &[INPUT_RECORD]) -> Result<(), String> {
        // one typing at a time, the prompt's or an answer's: their keys would mix
        static TYPING: Mutex<()> = Mutex::new(());
        let _one = TYPING.lock().unwrap_or_else(|e| e.into_inner());
        in_child(TYPE, self.pid, &encode(keys)).map(drop)
    }
}

/// Types `batches` into `to`, `gap` apart, once sure its process still runs,
/// and each one only while `takes` accepts its status. On a failure: how many
/// batches it typed first, and why it stopped.
/// shortcut: a dialog that opens before the session file records it still takes the next batch;
/// check right before each write if a stray key ever answers a dialog.
fn type_into(
    to: &impl Target,
    batches: &[Vec<INPUT_RECORD>],
    gap: Duration,
    takes: impl Fn(&Status) -> Result<(), &'static str>,
) -> Result<(), (usize, String)> {
    if !to.is_running().map_err(|e| (0, e))? {
        return Err((0, "it has already ended".into()));
    }
    for (i, batch) in batches.iter().enumerate() {
        if i > 0 {
            std::thread::sleep(gap);
        }
        let status = to.status().ok_or_else(|| (i, "its session file could not be read".into()))?;
        takes(&status).map_err(|why| (i, why.into()))?;
        to.write(batch).map_err(|e| (i, e))?;
    }
    Ok(())
}

/// `text` between the markers of a bracketed paste: CRLF and LF as `\n`,
/// other control characters (a lone CR, Esc) as spaces, since an Esc could
/// end the paste or be read as a key. A space follows a final `\`: Claude
/// Code reads `\` then Enter as a line break, not a send.
fn bracketed(text: &str) -> String {
    let mut body: String =
        text.replace("\r\n", "\n").chars().map(|c| if c.is_control() && c != '\n' { ' ' } else { c }).collect();
    if body.ends_with('\\') {
        body.push(' ');
    }
    format!("\x1b[200~{body}\x1b[201~")
}

/// The lines the console of `pid` shows now, top to bottom, without their
/// trailing blanks: what a terminal session draws only there, its spinner.
pub fn screen(pid: u32) -> Result<Vec<String>, String> {
    Ok(in_child(SCREEN, pid, "")?.lines().map(String::from).collect())
}

/// The flags of `in_child`: cagentmon prints the lines of a console, or types
/// the keys of its standard input into it (`encode`), then exits.
pub const SCREEN: &str = "--screen";
pub const TYPE: &str = "--type";

/// Runs `cagentmon <flag> <pid>` with `input` on its standard input, and
/// returns its output. A child does what attaches to a session's console:
/// Windows ends every process attached to a console that closes, whatever its
/// control handler returns, and the sampler reads a busy one every 2 s.
fn in_child(flag: &str, pid: u32, input: &str) -> Result<String, String> {
    let exe = if cfg!(test) {
        // the tests run in cargo's own program, which knows no flag: the debug build does it for them
        concat!(env!("CARGO_MANIFEST_DIR"), "/target/debug/cagentmon.exe").into()
    } else {
        std::env::current_exe().map_err(|e| format!("cannot find cagentmon itself: {e}"))?
    };
    let mut child = Command::new(exe)
        .args([flag, &pid.to_string()])
        .creation_flags(CREATE_NO_WINDOW)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .map_err(|e| format!("cannot reach its terminal: {e}"))?;
    // all of it, then closed: the child reads its input to the end before it writes anything
    let sent = child.stdin.take().map_or(Ok(()), |mut stdin| stdin.write_all(input.as_bytes()));
    let out = child.wait_with_output().map_err(|e| format!("cannot reach its terminal: {e}"))?;
    let error = String::from_utf8_lossy(&out.stderr).trim().to_owned();
    if !error.is_empty() {
        return Err(error);
    }
    if !out.status.success() {
        // a terminal that closed meanwhile ends the child with no message
        return Err(format!("its terminal is gone ({})", out.status));
    }
    sent.map_err(|e| format!("cannot reach its terminal: {e}"))?;
    Ok(String::from_utf8_lossy(&out.stdout).into_owned())
}

/// What a child started by `in_child` does in the console of `pid`, as
/// `main` runs it: its output, or why it failed.
pub fn run_child(flag: &str, pid: u32) -> Result<String, String> {
    if flag == SCREEN {
        // SAFETY: the console is attached while it reads
        return Ok(in_console(pid, "read", || unsafe { read_screen() })?.join("\n"));
    }
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input).map_err(|e| format!("cannot read the keys: {e}"))?;
    let keys = decode(&input)?;
    // SAFETY: the console is attached while it writes
    in_console(pid, "type into", || unsafe { write_keys(&keys) }).map(|()| String::new())
}

/// Keys as text, each `down,vk,char,state`.
fn encode(keys: &[INPUT_RECORD]) -> String {
    let key = |r: &INPUT_RECORD| {
        // SAFETY: `record` makes only key events
        let k = unsafe { r.Event.KeyEvent };
        let c = unsafe { k.uChar.UnicodeChar };
        format!("{},{},{c},{} ", k.bKeyDown.0, k.wVirtualKeyCode, k.dwControlKeyState)
    };
    keys.iter().map(key).collect()
}

/// The keys of `encode`'s text.
fn decode(text: &str) -> Result<Vec<INPUT_RECORD>, String> {
    let key = |k: &str| {
        let n: Vec<u32> = k.split(',').map(str::parse).collect::<Result<_, _>>().ok()?;
        let [down, vk, c, state] = n[..] else { return None };
        Some(record(down != 0, u16::try_from(vk).ok()?, u16::try_from(c).ok()?, state))
    };
    text.split_whitespace().map(|k| key(k).ok_or_else(|| format!("not a key: {k}"))).collect()
}

/// Runs `f` attached to the console of `pid`, then attached to none; `what`
/// it does there names its failure.
fn in_console<T>(pid: u32, what: &str, f: impl FnOnce() -> windows::core::Result<T>) -> Result<T, String> {
    let std = [STD_INPUT_HANDLE, STD_OUTPUT_HANDLE, STD_ERROR_HANDLE];
    // SAFETY: plain console calls
    unsafe {
        let saved = std.map(|k| GetStdHandle(k).unwrap_or_default());
        // a process has one console at a time: leave ours (the release build has none)
        _ = FreeConsole();
        let result = AttachConsole(pid).map_err(|e| format!("cannot reach its terminal: {e}")).and_then(|()| {
            let done = f();
            _ = FreeConsole();
            done.map_err(|e| format!("cannot {what} its terminal: {e}"))
        });
        // AttachConsole pointed the standard handles at the session's console, and
        // FreeConsole closed them without resetting them: the programs Open starts
        // later (Explorer, Windows Terminal) would inherit closed handles
        for (k, h) in std.into_iter().zip(saved) {
            _ = SetStdHandle(k, h);
        }
        result
    }
}

/// The attached console's `CONIN$` or `CONOUT$`, for reading and writing.
unsafe fn open(name: PCWSTR) -> windows::core::Result<HANDLE> {
    // SAFETY: the caller attached a console and closes the handle
    unsafe {
        CreateFileW(
            name,
            GENERIC_READ.0 | GENERIC_WRITE.0,
            FILE_SHARE_READ | FILE_SHARE_WRITE,
            None,
            OPEN_EXISTING,
            FILE_FLAGS_AND_ATTRIBUTES(0),
            None,
        )
    }
}

/// Writes `keys` into the attached console's input, in one go.
unsafe fn write_keys(keys: &[INPUT_RECORD]) -> windows::core::Result<()> {
    // SAFETY: the caller attached a console; the handle is closed on every path
    unsafe {
        let input = open(w!("CONIN$"))?;
        let typed = WriteConsoleInputW(input, keys, &mut 0);
        _ = CloseHandle(input);
        typed
    }
}

/// The lines of the attached console's window, read one by one: a wide
/// character shifts no other line.
unsafe fn read_screen() -> windows::core::Result<Vec<String>> {
    // SAFETY: the caller attached a console; the handle is closed on every path
    unsafe {
        let output = open(w!("CONOUT$"))?;
        let mut info = CONSOLE_SCREEN_BUFFER_INFO::default();
        let read = GetConsoleScreenBufferInfo(output, &mut info).map(|()| {
            let mut line = vec![0; usize::try_from(info.dwSize.X).unwrap_or(0)];
            (info.srWindow.Top..=info.srWindow.Bottom)
                .map(|y| {
                    let mut n = 0;
                    _ = ReadConsoleOutputCharacterW(output, &mut line, COORD { X: 0, Y: y }, &mut n);
                    String::from_utf16_lossy(&line[..n as usize]).trim_end().to_owned()
                })
                .collect()
        });
        _ = CloseHandle(output);
        read
    }
}

/// A press and release of an arrow key, which types no character: libuv
/// turns it into the escape sequence a terminal program reads.
fn arrow(vk: u16) -> Vec<INPUT_RECORD> {
    // as a keyboard's own arrow keys send it
    const ENHANCED_KEY: u32 = 0x0100;
    [true, false].map(|b_down| record(b_down, vk, 0, ENHANCED_KEY)).to_vec()
}

/// One key event: `c` is the character it types, 0 for none.
fn record(b_down: bool, vk: u16, c: u16, state: u32) -> INPUT_RECORD {
    INPUT_RECORD {
        EventType: KEY_EVENT as u16,
        Event: INPUT_RECORD_0 {
            KeyEvent: KEY_EVENT_RECORD {
                bKeyDown: b_down.into(),
                wRepeatCount: 1,
                wVirtualKeyCode: vk,
                wVirtualScanCode: 0,
                uChar: KEY_EVENT_RECORD_0 { UnicodeChar: c },
                dwControlKeyState: state,
            },
        },
    }
}

/// `text` with each control character as a space: a typed Enter, Esc or Ctrl+C
/// would send, cancel or quit before the text is all typed. A space follows a
/// final `\`: Claude Code reads `\` then Enter as a line break, not a send.
fn one_line(text: &str) -> String {
    let mut line: String = text.chars().map(|c| if c.is_control() { ' ' } else { c }).collect();
    if line.ends_with('\\') {
        line.push(' ');
    }
    line
}

/// A key press and release for each character of `text`; `\r` is Enter.
fn keys(text: &str) -> Vec<INPUT_RECORD> {
    const VK_RETURN: u16 = 0x0D;
    text.encode_utf16()
        // the character is what a terminal program reads; only Enter needs its key
        .flat_map(|c| {
            [true, false].map(|b_down| record(b_down, if c == u16::from(b'\r') { VK_RETURN } else { 0 }, c, 0))
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::cell::{Cell, RefCell};

    /// A session whose status changes before each write: `statuses` in order, the last one staying.
    struct Fake {
        b_running: bool,
        statuses: Vec<Option<Status>>,
        read: Cell<usize>,
        typed: RefCell<Vec<String>>,
        /// The write that fails, by its number.
        broken: Option<usize>,
    }

    impl Target for Fake {
        fn is_running(&self) -> Result<bool, String> {
            Ok(self.b_running)
        }

        fn status(&self) -> Option<Status> {
            let i = self.read.replace(self.read.get() + 1);
            self.statuses[i.min(self.statuses.len() - 1)].clone()
        }

        fn write(&self, keys: &[INPUT_RECORD]) -> Result<(), String> {
            if self.broken == Some(self.typed.borrow().len()) {
                return Err("its terminal is gone".into());
            }
            self.typed.borrow_mut().push(encode(keys));
            Ok(())
        }
    }

    fn fake(statuses: &[Status]) -> Fake {
        let statuses = statuses.iter().cloned().map(Some).collect();
        Fake { b_running: true, statuses, read: Cell::default(), typed: RefCell::default(), broken: None }
    }

    #[test]
    fn keys_go_one_batch_at_a_time_and_stop_once_the_session_no_longer_takes_them() {
        use Status::{Busy, Idle, Question, Waiting};
        let batches = [keys("a"), keys("b"), keys("\r")];
        let permission = || Waiting("permission prompt".into());
        type Rule = fn(&Status) -> Result<(), &'static str>;
        // the rule, the status before each batch, how many batches went
        let cases: [(Rule, &[Status], usize); 9] = [
            (Status::takes_messages, &[Idle, Busy, Idle], 3),
            (Status::takes_messages, &[permission()], 0),
            // a dialog opens between the text and its Enter, which would answer it
            (Status::takes_messages, &[Busy, Busy, Question], 2),
            (Status::takes_messages, &[Idle, permission()], 1),
            (Status::takes_typing, &[Idle], 3),
            (Status::takes_typing, &[Idle, Idle, Busy], 2),
            (Status::takes_answers, &[Question], 3),
            // the dialog closes, or another one replaces it: the next key would land elsewhere
            (Status::takes_answers, &[Question, Busy], 1),
            (Status::takes_answers, &[Question, Question, permission()], 2),
        ];
        for (n, (rule, statuses, went)) in cases.into_iter().enumerate() {
            let to = fake(statuses);
            let result = type_into(&to, &batches, Duration::ZERO, rule);
            assert_eq!(result.map_err(|e| e.0), if went == 3 { Ok(()) } else { Err(went) }, "case {n}");
            let expected: Vec<_> = batches[..went].iter().map(|b| encode(b)).collect();
            assert_eq!(*to.typed.borrow(), expected, "case {n}");
        }
    }

    #[test]
    fn nothing_is_typed_into_a_process_that_ended_nor_past_a_failure() {
        let batches = [keys("a"), keys("b")];
        let type_ab = |to: &Fake| type_into(to, &batches, Duration::ZERO, Status::takes_messages);
        // its PID may be another process's by now
        let ended = Fake { b_running: false, ..fake(&[Status::Idle]) };
        assert_eq!(type_ab(&ended), Err((0, "it has already ended".into())));
        // a session file caught mid-write
        let unread = Fake { statuses: vec![Some(Status::Idle), None], ..fake(&[]) };
        assert_eq!(type_ab(&unread), Err((1, "its session file could not be read".into())));
        let broken = Fake { broken: Some(1), ..fake(&[Status::Idle]) };
        assert_eq!(type_ab(&broken), Err((1, "its terminal is gone".into())));
        assert_eq!([&ended, &unread, &broken].map(|to| to.typed.borrow().len()), [0, 1, 1]);
    }

    #[test]
    fn keys_press_and_release_each_character_and_enter() {
        let k = keys("/c\r");
        assert_eq!(k.len(), 6);
        // SAFETY: every record is a key event
        let ev: Vec<_> = k
            .iter()
            .map(|r| unsafe {
                let e = r.Event.KeyEvent;
                (e.bKeyDown.as_bool(), e.uChar.UnicodeChar, e.wVirtualKeyCode)
            })
            .collect();
        assert_eq!(ev[0], (true, u16::from(b'/'), 0));
        assert_eq!(ev[1], (false, u16::from(b'/'), 0));
        assert_eq!(ev[4], (true, u16::from(b'\r'), 0x0D));
        assert!(k.iter().all(|r| u32::from(r.EventType) == KEY_EVENT));
        assert_eq!(one_line("a\r\nb\x1b\x03 é"), "a  b   é");
        assert_eq!(one_line(r"in C:\tools\"), r"in C:\tools\ ");
        // SAFETY: a key event
        let down: Vec<_> = arrow(VK_DOWN)
            .iter()
            .map(|r| unsafe { (r.Event.KeyEvent.wVirtualKeyCode, r.Event.KeyEvent.uChar.UnicodeChar) })
            .collect();
        assert_eq!(down, [(VK_DOWN, 0), (VK_DOWN, 0)]);
        // a line break stays in the paste; an Esc, which would end it, does not
        assert_eq!(bracketed("a\r\nb\x1bc\r"), "\x1b[200~a\nb c \x1b[201~");
        assert_eq!(bracketed(r"look in C:\tools\"), "\x1b[200~look in C:\\tools\\ \x1b[201~");
    }

    #[test]
    #[ignore = "starts a hidden cmd.exe, types into its console and reads it: cargo test -- --ignored"]
    fn a_child_types_into_a_program_reading_its_console_and_reads_its_screen() {
        use windows::Win32::Foundation::{HANDLE, WAIT_OBJECT_0};
        use windows::Win32::System::Threading::{
            CREATE_NO_WINDOW as NO_WINDOW, CreateProcessW, PROCESS_INFORMATION, STARTUPINFOW, TerminateProcess,
            WaitForSingleObject,
        };
        use windows::core::PWSTR;

        let out = std::env::temp_dir().join(format!("cagentmon-typed-{}.txt", std::process::id()));
        _ = std::fs::remove_file(&out);
        let si = STARTUPINFOW { cb: size_of::<STARTUPINFOW>() as u32, ..Default::default() };
        let mut pi = PROCESS_INFORMATION::default();
        let mut line: Vec<u16> = "cmd.exe /q /k\0".encode_utf16().collect();
        let std = [STD_INPUT_HANDLE, STD_OUTPUT_HANDLE, STD_ERROR_HANDLE];
        // SAFETY: a console of its own, with no window, reading from it: no handle inherited.
        // The test's own standard handles are set aside and set back before any assert.
        let (typed, verb, exited, handles_after) = unsafe {
            CreateProcessW(
                None,
                Some(PWSTR(line.as_mut_ptr())),
                None,
                None,
                false,
                NO_WINDOW,
                None,
                None,
                &si,
                &mut pi,
            )
            .unwrap();
            std::thread::sleep(Duration::from_millis(500));
            // as in the windowless release build: no standard handles
            let real = std.map(|k| GetStdHandle(k).unwrap_or_default());
            for k in std {
                _ = SetStdHandle(k, HANDLE::default());
            }
            // what run_child does, in this process: a child would be the test harness, not cagentmon
            let pid = pi.dwProcessId;
            let type_keys = |text: &str| {
                let keys = decode(&encode(&keys(text)))?;
                in_console(pid, "type into", || write_keys(&keys))
            };
            let type_line = |text: &str| {
                type_keys(text)?;
                std::thread::sleep(GAP);
                type_keys("\r")
            };
            let typed = type_line(&format!("echo typed> \"{}\"", out.display()))
                .and_then(|()| type_line("echo ✽ Caramelizing… (1s)"));
            std::thread::sleep(Duration::from_millis(300));
            let verb = in_console(pid, "read", || read_screen()).map(|lines| crate::claude::spinner_verb(&lines));
            let typed = typed.and_then(|()| type_line("exit"));
            let handles_after = std.map(|k| GetStdHandle(k).unwrap_or_default());
            for (k, h) in std.into_iter().zip(real) {
                _ = SetStdHandle(k, h);
            }
            let exited = WaitForSingleObject(pi.hProcess, 5000) == WAIT_OBJECT_0;
            // a no-op once it exited; ends it when the typing failed
            _ = TerminateProcess(pi.hProcess, 1);
            _ = CloseHandle(pi.hProcess);
            _ = CloseHandle(pi.hThread);
            (typed, verb, exited, handles_after)
        };
        typed.unwrap();
        assert_eq!(verb.unwrap().as_deref(), Some("Caramelizing"), "the echoed spinner line, read off its console");
        assert!(exited, "cmd read the typed exit");
        assert!(handles_after.iter().all(|h| h.is_invalid()), "the standard handles are back to none");
        assert_eq!(std::fs::read_to_string(&out).unwrap().trim(), "typed");
        std::fs::remove_file(&out).unwrap();
    }

    #[test]
    fn keys_go_to_the_child_and_back_as_they_were() {
        let sent = [keys("é\\\r"), arrow(VK_DOWN)].concat();
        let text = encode(&sent);
        assert_eq!(encode(&decode(&text).unwrap()), text);
        assert_eq!(decode(&text).unwrap().len(), 8);
        assert!(decode("").unwrap().is_empty());
        assert!(decode("1,2,3").err().is_some_and(|e| e.contains("1,2,3")));
    }
}
