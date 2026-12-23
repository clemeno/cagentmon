//! What the graph's right-click menu and the transcripts' prompts do outside
//! the window: bring a session's window forward, resume an ended session or
//! start a new one in a picked folder, open a transcript, a program's folder
//! or a web address, end a process tree, type into a session's terminal or read it.

use std::collections::HashMap;
use std::io::{Read, Write};
use std::os::windows::process::CommandExt;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::Mutex;
use std::time::Duration;

use sysinfo::{Pid, ProcessRefreshKind, ProcessesToUpdate, System};
use windows::Win32::Foundation::{
    CloseHandle, E_FAIL, ERROR_CANCELLED, GENERIC_READ, GENERIC_WRITE, HANDLE, HWND, LPARAM,
};
use windows::Win32::Globalization::{CP_OEMCP, MULTI_BYTE_TO_WIDE_CHAR_FLAGS, MultiByteToWideChar};
use windows::Win32::Storage::FileSystem::{
    CreateFileW, FILE_FLAGS_AND_ATTRIBUTES, FILE_SHARE_READ, FILE_SHARE_WRITE, OPEN_EXISTING,
};
use windows::Win32::System::Com::{
    CLSCTX_INPROC_SERVER, COINIT_APARTMENTTHREADED, CoCreateInstance, CoInitializeEx, CoTaskMemFree, CoUninitialize,
};
use windows::Win32::System::Console::{
    AttachConsole, CONSOLE_SCREEN_BUFFER_INFO, COORD, FreeConsole, GetConsoleScreenBufferInfo, GetStdHandle,
    INPUT_RECORD, INPUT_RECORD_0, KEY_EVENT, KEY_EVENT_RECORD, KEY_EVENT_RECORD_0, ReadConsoleOutputCharacterW,
    STD_ERROR_HANDLE, STD_INPUT_HANDLE, STD_OUTPUT_HANDLE, SetStdHandle, WriteConsoleInputW,
};
use windows::Win32::UI::Shell::{
    FOS_FORCEFILESYSTEM, FOS_PICKFOLDERS, FileOpenDialog, IFileOpenDialog, IShellItem, SHCreateItemFromParsingName,
    SIGDN_FILESYSPATH, ShellExecuteW,
};
use windows::Win32::UI::WindowsAndMessaging::{
    EnumWindows, GetForegroundWindow, GetWindowTextLengthW, GetWindowThreadProcessId, IsIconic, IsWindowVisible,
    SW_RESTORE, SW_SHOWNORMAL, SetForegroundWindow, ShowWindow,
};
use windows::core::{BOOL, GUID, HSTRING, PCWSTR, w};

use crate::claude;
use crate::tree::Proc;

/// Keeps a console program started from the windowless release build from flashing a console.
const CREATE_NO_WINDOW: u32 = 0x0800_0000;
/// The Down arrow's virtual-key code.
const VK_DOWN: u16 = 0x28;

/// Brings forward the window a live session runs in: VS Code's window of its
/// folder when VS Code started it, else the first window of the session or of
/// a program that started it (Windows Terminal), in z-order.
pub fn open_session(procs: &[Proc], pid: u32, cwd: &str) -> Result<(), String> {
    let chain = ancestors(procs, pid);
    if let Some(code) = chain.iter().find(|p| p.name.eq_ignore_ascii_case("Code.exe")) {
        // shortcut: a terminal session started in a subfolder of the workspace opens a new window there
        let exe = code.exe.as_deref().ok_or("VS Code's program path could not be read")?;
        return spawn(Command::new(exe).arg(cwd));
    }
    let windows = windows();
    let hwnd = chain
        .iter()
        // a shell started from Start or Win+R has Explorer for parent, and its
        // terminal window elsewhere: Explorer's own windows would be the wrong ones
        .take_while(|p| !p.name.eq_ignore_ascii_case("explorer.exe"))
        .find_map(|p| windows.iter().find(|w| w.1 == p.pid))
        .map(|w| w.0)
        .ok_or("no window found for this session or the programs that started it")?;
    // SAFETY: a window handle just listed; a closed window only makes the calls fail
    let b_done = unsafe {
        if IsIconic(hwnd).as_bool() {
            _ = ShowWindow(hwnd, SW_RESTORE);
        }
        // allowed: the click that asks for it makes this window the foreground one
        SetForegroundWindow(hwnd).as_bool()
    };
    // SetForegroundWindow sets no last error to report
    b_done.then_some(()).ok_or_else(|| "Windows did not bring its window forward".into())
}

/// Resumes an ended session in a new Windows Terminal tab, in its folder.
pub fn resume(id: &str, cwd: &str) -> Result<(), String> {
    spawn(standalone(Command::new("wt").args(["-d", cwd, "claude", "--resume", id])))
}

/// Starts a new session in a new Windows Terminal window running PowerShell,
/// in `cwd`, under a new session id, returned: its session file and
/// transcript will carry it. Through Windows Terminal, not pwsh directly: its
/// window is then the session's ancestor's, for Open, and pwsh gets that
/// window's console, not the handles cagentmon was started with.
pub fn start(cwd: &Path) -> Result<String, String> {
    let id = uuid(&GUID::new().map_err(|e| format!("no session id: {e}"))?);
    let mut wt = Command::new("wt");
    wt.args(["-w", "new", "-d"]).arg(cwd).args(["pwsh", "-NoExit", "-Command", "claude", "--session-id", &id]);
    spawn(standalone(&mut wt))?;
    Ok(id)
}

/// `cmd` without the variables Claude Code gives the commands it runs, which
/// cagentmon has when started from a session: with them, a `claude` takes
/// itself for that session's child, and saves no transcript.
/// shortcut: drops every CLAUDE* variable, a user's own included; read the
/// user's environment from the registry if one is ever set there.
fn standalone(cmd: &mut Command) -> &mut Command {
    for (name, _) in std::env::vars_os().filter(|(n, _)| n.to_string_lossy().to_ascii_uppercase().starts_with("CLAUDE"))
    {
        cmd.env_remove(name);
    }
    cmd
}

/// `g` as Claude Code takes a session id: lower case, without braces.
fn uuid(g: &GUID) -> String {
    let tail: String = g.data4[2..].iter().map(|b| format!("{b:02x}")).collect();
    format!("{:08x}-{:04x}-{:04x}-{:02x}{:02x}-{tail}", g.data1, g.data2, g.data3, g.data4[0], g.data4[1])
}

/// The folder picked in Windows' folder dialog, opened over `owner` (a raw
/// `HWND`) at `from`; None on Cancel. Blocks until it closes: call it off
/// the UI thread.
pub fn pick_folder(owner: isize, from: &Path) -> Result<Option<PathBuf>, String> {
    let fail = |e: windows::core::Error| format!("the folder dialog failed: {e}");
    // SAFETY: COM set up on this thread for the dialog's lifetime; the shell item's name is freed once copied
    unsafe {
        CoInitializeEx(None, COINIT_APARTMENTTHREADED).ok().map_err(fail)?;
        let picked = (|| {
            let dialog: IFileOpenDialog = CoCreateInstance(&FileOpenDialog, None, CLSCTX_INPROC_SERVER)?;
            dialog.SetOptions(dialog.GetOptions()? | FOS_PICKFOLDERS | FOS_FORCEFILESYSTEM)?;
            // else Windows opens it where it was last used
            if from.is_dir()
                && let Ok(item) =
                    SHCreateItemFromParsingName::<_, _, IShellItem>(&HSTRING::from(from.as_os_str()), None)
            {
                _ = dialog.SetFolder(&item);
            }
            match dialog.Show(Some(HWND(owner as _))) {
                Err(e) if e.code() == ERROR_CANCELLED.to_hresult() => return Ok(None),
                shown => shown?,
            }
            let name = dialog.GetResult()?.GetDisplayName(SIGDN_FILESYSPATH)?;
            let path = name.to_string();
            CoTaskMemFree(Some(name.0 as _));
            Ok(Some(PathBuf::from(path.map_err(|e| windows::core::Error::new(E_FAIL, e.to_string()))?)))
        })();
        CoUninitialize();
        picked.map_err(fail)
    }
}

/// The window in front, as a raw `HWND`: cagentmon's own, right after a click in it.
pub fn foreground() -> isize {
    // SAFETY: a plain query
    unsafe { GetForegroundWindow() }.0 as isize
}

/// Opens a file with its default program.
pub fn open_file(path: &Path) -> Result<(), String> {
    spawn(Command::new("explorer").arg(path))
}

/// Opens a web address in the default browser, in a new tab of its window. Only a web
/// address: a transcript holds text from anywhere, and Windows would run a program's path.
pub fn open_url(url: &str) -> Result<(), String> {
    if !is_web(url) {
        return Err(format!("Not a web address: {url}"));
    }
    // SAFETY: the strings live until the call returns
    let r = unsafe { ShellExecuteW(None, w!("open"), &HSTRING::from(url), None, None, SW_SHOWNORMAL) };
    // over 32 on success, as its documentation says
    if r.0 as isize > 32 { Ok(()) } else { Err(format!("Windows did not open {url} (error {})", r.0 as isize)) }
}

/// Whether `url` is http or https, and holds nothing that could end it in the browser's
/// command line, where the rest would be read as options.
fn is_web(url: &str) -> bool {
    let scheme = url.split_once("://").map_or("", |(scheme, _)| scheme);
    ["http", "https"].iter().any(|s| scheme.eq_ignore_ascii_case(s))
        && !url.contains(|c: char| c == '"' || c.is_whitespace() || c.is_control())
}

/// Opens Explorer on the folder of `path`, with the file selected.
pub fn show_in_folder(path: &Path) -> Result<(), String> {
    // Explorer reads `/select,"<path>"` as one argument, which the standard quoting would split
    spawn(Command::new("explorer").raw_arg(format!("/select,\"{}\"", path.display())))
}

/// Ends a process and every process it started, at once, once sure that
/// `pid` is still the process that started at `start`.
pub fn close_tree(pid: u32, start: u64) -> Result<(), String> {
    if !is_same_process(pid, start)? {
        return Err("it has already ended".into());
    }
    let out = Command::new("taskkill")
        .args(["/PID", &pid.to_string(), "/T", "/F"])
        .creation_flags(CREATE_NO_WINDOW)
        .output()
        .map_err(|e| format!("taskkill did not start: {e}"))?;
    if out.status.success() {
        return Ok(());
    }
    // Windows' own message, in the language of its UI
    let text = oem(&out.stderr);
    Err(text.trim().lines().last().unwrap_or("taskkill failed").to_string())
}

/// Types `text` on one line, then Enter, into a session's terminal, under
/// `when_idle`'s checks.
pub fn send(pid: u32, start: u64, text: &str) -> Result<(), String> {
    // Enter on its own: in the same burst, a prompt could read it as part of a paste
    when_idle(pid, start, &[keys(&one_line(text)), keys("\r")])
}

/// Pastes each non-empty one of `pastes` into a session's prompt as a
/// terminal pastes text (bracketed: a line break does not submit), then
/// types Enter when `b_enter`, 150 ms apart. Claude Code 2.1.334 attaches an
/// image when a whole paste is the absolute path of a PNG, JPEG, GIF or WebP
/// file. Once sure that `pid` is still the process that started at `start`,
/// each paste and the Enter go only while its session file says idle or
/// busy (a turn or a compaction running: Claude Code holds a message until
/// it can take it), never into a dialog, whose keys they would be. On a
/// failure: how many of the non-empty pastes and the Enter it typed first,
/// and why.
/// shortcut: a dialog that opens before the session file records it still takes the next paste
/// or Enter; check right before each write if a stray key ever answers a dialog.
pub fn paste(pid: u32, start: u64, pastes: &[String], b_enter: bool) -> Result<(), (usize, String)> {
    let mut batches: Vec<_> = pastes.iter().filter(|t| !t.is_empty()).map(|t| keys(&bracketed(t))).collect();
    if b_enter {
        batches.push(keys("\r"));
    }
    if !is_same_process(pid, start).map_err(|e| (0, e))? {
        return Err((0, "it has already ended".into()));
    }
    for (i, batch) in batches.iter().enumerate() {
        if i > 0 {
            std::thread::sleep(Duration::from_millis(150));
        }
        match claude::state_now(pid).map(|s| s.0).as_deref() {
            Some("idle" | "busy") => type_into(pid, std::slice::from_ref(batch)).map_err(|e| (i, e))?,
            Some(status) => return Err((i, format!("the session is {status} now"))),
            None => return Err((i, "its session file could not be read".into())),
        }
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

/// Types `batches` into a session's terminal if `pid` is still the process
/// that started at `start` and its session file still says idle, else says
/// why it typed nothing: since the sample, the session may have started a
/// turn, or opened a dialog the keys would answer.
fn when_idle(pid: u32, start: u64, batches: &[Vec<INPUT_RECORD>]) -> Result<(), String> {
    if !is_same_process(pid, start)? {
        return Err("it has already ended".into());
    }
    match claude::state_now(pid).map(|s| s.0).as_deref() {
        Some("idle") => type_into(pid, batches),
        Some(status) => Err(format!("the session is {status} now")),
        None => Err("its session file could not be read".into()),
    }
}

/// One step of typing into Claude's question dialog.
#[derive(Clone, Debug, PartialEq)]
pub enum Key {
    /// Characters, on one line as `send` types them.
    Text(String),
    Down,
    Enter,
}

/// Time between two keys of an answer: the dialog drops a pick that comes
/// too soon after the last one (about 250 ms in 2.1.332's sibling dialogs).
const STEP: Duration = Duration::from_millis(350);

/// Types `plan` into the question dialog of session `pid`, once sure it is
/// still the process that started at `start`; each key only while its
/// session file still says it waits on a question, so that no key lands in
/// the prompt once the dialog has closed. On a failure: how many keys it
/// typed first, and why.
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
    if !is_same_process(pid, start).map_err(|e| (0, e))? {
        return Err((0, "it has already ended".into()));
    }
    for (i, key) in plan.iter().enumerate() {
        let state = claude::state_now(pid);
        if !state.is_some_and(|(status, waiting)| status == "waiting" && waiting == claude::WAITING_QUESTION) {
            return Err(match i {
                0 => (0, "the session no longer waits on its question".into()),
                _ => (i, format!("its question closed after {i} of {} keys: check its terminal", plan.len())),
            });
        }
        let records = match key {
            Key::Text(text) => keys(&one_line(text)),
            Key::Down => arrow(VK_DOWN),
            Key::Enter => keys("\r"),
        };
        type_into(pid, &[records]).map_err(|e| (i, e))?;
        std::thread::sleep(STEP);
    }
    Ok(())
}

/// Whether `pid` is still the process that started at `start`: the sample is
/// up to 2 s old, and Windows may have reused the PID of one that ended.
fn is_same_process(pid: u32, start: u64) -> Result<bool, String> {
    let mut sys = System::new().map_err(|e| format!("could not read the processes: {e}"))?;
    let id = Pid::from_u32(pid);
    sys.refresh_processes_specifics(ProcessesToUpdate::Some(&[id]), false, ProcessRefreshKind::nothing());
    Ok(sys.process(id).is_some_and(|p| p.start_time() == start))
}

/// Writes each batch of key events into the console of `pid`, as if typed
/// there, 150 ms apart: a session started in a terminal reads them as typed
/// at its prompt, after any text already there.
fn type_into(pid: u32, batches: &[Vec<INPUT_RECORD>]) -> Result<(), String> {
    // one typing at a time, the prompt's or an answer's: their keys would mix
    static TYPING: Mutex<()> = Mutex::new(());
    let _one = TYPING.lock().unwrap_or_else(|e| e.into_inner());
    in_child(TYPE, pid, &encode(batches)).map(drop)
}

/// The lines the console of `pid` shows now, top to bottom, without their
/// trailing blanks: what a terminal session draws only there, its spinner.
pub fn screen(pid: u32) -> Result<Vec<String>, String> {
    Ok(in_child(SCREEN, pid, "")?.lines().map(String::from).collect())
}

/// The flags of `in_child`: cagentmon prints the lines of a console, or types
/// the key batches of its standard input into it (`encode`), then exits.
pub const SCREEN: &str = "--screen";
pub const TYPE: &str = "--type";

/// Runs `cagentmon <flag> <pid>` with `input` on its standard input, and
/// returns its output. A child does what attaches to a session's console:
/// Windows ends every process attached to a console that closes, whatever its
/// control handler returns, and the sampler reads a busy one every 2 s.
fn in_child(flag: &str, pid: u32, input: &str) -> Result<String, String> {
    let exe = std::env::current_exe().map_err(|e| format!("cannot find cagentmon itself: {e}"))?;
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
    let batches = decode(&input)?;
    // SAFETY: the console is attached while it writes
    in_console(pid, "type into", || unsafe { write_keys(&batches) }).map(|()| String::new())
}

/// Key batches as text, one batch a line, each key `down,vk,char,state`.
fn encode(batches: &[Vec<INPUT_RECORD>]) -> String {
    let key = |r: &INPUT_RECORD| {
        // SAFETY: `record` makes only key events
        let k = unsafe { r.Event.KeyEvent };
        let c = unsafe { k.uChar.UnicodeChar };
        format!("{},{},{c},{} ", k.bKeyDown.0, k.wVirtualKeyCode, k.dwControlKeyState)
    };
    batches.iter().map(|b| b.iter().map(key).collect::<String>() + "\n").collect()
}

/// The key batches of `encode`'s text.
fn decode(text: &str) -> Result<Vec<Vec<INPUT_RECORD>>, String> {
    let key = |k: &str| {
        let n: Vec<u32> = k.split(',').map(str::parse).collect::<Result<_, _>>().ok()?;
        let [down, vk, c, state] = n[..] else { return None };
        Some(record(down != 0, u16::try_from(vk).ok()?, u16::try_from(c).ok()?, state))
    };
    text.lines()
        .map(|line| line.split_whitespace().map(|k| key(k).ok_or_else(|| format!("not a key: {k}"))).collect())
        .collect()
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

/// Writes each batch into the attached console's input, 150 ms apart.
unsafe fn write_keys(batches: &[Vec<INPUT_RECORD>]) -> windows::core::Result<()> {
    // SAFETY: the caller attached a console; the handle is closed on every path
    unsafe {
        let input = open(w!("CONIN$"))?;
        let mut n = 0;
        let mut typed = Ok(());
        for (i, batch) in batches.iter().enumerate() {
            if i > 0 {
                std::thread::sleep(Duration::from_millis(150));
            }
            typed = WriteConsoleInputW(input, batch, &mut n);
            if typed.is_err() {
                break;
            }
        }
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

/// Text a console program wrote in the OEM code page (850 on a French Windows).
fn oem(bytes: &[u8]) -> String {
    let mut wide = vec![0u16; bytes.len()];
    // SAFETY: both slices carry their own lengths; a byte gives at most one UTF-16 unit
    let n = unsafe { MultiByteToWideChar(CP_OEMCP, MULTI_BYTE_TO_WIDE_CHAR_FLAGS(0), bytes, Some(&mut wide)) };
    String::from_utf16_lossy(&wide[..n.max(0) as usize])
}

fn spawn(cmd: &mut Command) -> Result<(), String> {
    cmd.spawn().map(drop).map_err(|e| format!("{:?} did not start: {e}", cmd.get_program()))
}

/// `pid`, then the process that started it, and so on up.
fn ancestors(procs: &[Proc], pid: u32) -> Vec<&Proc> {
    let by_pid: HashMap<u32, &Proc> = procs.iter().map(|p| (p.pid, p)).collect();
    let mut chain = Vec::new();
    let mut at = by_pid.get(&pid).copied();
    // the step limit guards against a parent loop
    while let Some(p) = at
        && chain.len() < 32
    {
        chain.push(p);
        // a parent that started after its child holds a reused PID
        at = p.parent.and_then(|q| by_pid.get(&q).copied()).filter(|q| q.start <= p.start);
    }
    chain
}

/// The visible, titled top-level windows with their process, front first.
fn windows() -> Vec<(HWND, u32)> {
    unsafe extern "system" fn add(hwnd: HWND, list: LPARAM) -> BOOL {
        // SAFETY: `list` is the Vec passed to EnumWindows below, alive for its whole call
        unsafe {
            if IsWindowVisible(hwnd).as_bool() && GetWindowTextLengthW(hwnd) > 0 {
                let mut pid = 0;
                GetWindowThreadProcessId(hwnd, Some(&mut pid));
                (*(list.0 as *mut Vec<(HWND, u32)>)).push((hwnd, pid));
            }
        }
        BOOL(1)
    }
    let mut list: Vec<(HWND, u32)> = Vec::new();
    // SAFETY: the callback only pushes to `list`, which outlives the call
    unsafe {
        _ = EnumWindows(Some(add), LPARAM(&mut list as *mut _ as isize));
    }
    list
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::tree::Stats;

    fn p(pid: u32, parent: u32, start: u64) -> Proc {
        Proc { pid, parent: Some(parent), start, name: String::new(), cmd: vec![], exe: None, stats: Stats::default() }
    }

    #[test]
    fn ancestors_go_up_to_the_first_missing_or_younger_parent() {
        // claude 3 <- pwsh 2 <- terminal 1 <- 0, not sampled
        let procs = [p(1, 0, 10), p(2, 1, 20), p(3, 2, 30)];
        let pids = |v: Vec<&Proc>| v.iter().map(|p| p.pid).collect::<Vec<_>>();
        assert_eq!(pids(ancestors(&procs, 3)), [3, 2, 1]);
        // 1 started after 2: a reused PID, not its parent
        let reused = [p(1, 0, 25), p(2, 1, 20), p(3, 2, 30)];
        assert_eq!(pids(ancestors(&reused, 3)), [3, 2]);
        // a loop stops too
        let looped = [p(1, 2, 10), p(2, 1, 10)];
        assert_eq!(ancestors(&looped, 1).len(), 32);
        assert!(ancestors(&procs, 9).is_empty());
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
            let type_line = |text: &str| {
                let batches = decode(&encode(&[keys(text), keys("\r")]))?;
                in_console(pid, "type into", || write_keys(&batches))
            };
            let typed = type_line(&format!("echo typed> \"{}\"", out.display()))
                .and_then(|()| type_line("echo ✽ Caramelizing… (1s)"));
            std::thread::sleep(Duration::from_millis(300));
            let verb = in_console(pid, "read", || read_screen()).map(|lines| claude::spinner_verb(&lines));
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
    fn key_batches_go_to_the_child_and_back_as_they_were() {
        let batches = [keys("é\\\r"), arrow(VK_DOWN), Vec::new()];
        let text = encode(&batches);
        assert_eq!(encode(&decode(&text).unwrap()), text);
        assert_eq!(decode(&text).unwrap().len(), 3);
        assert!(decode("1,2,3").err().is_some_and(|e| e.contains("1,2,3")));
    }

    #[test]
    fn only_a_web_address_opens() {
        assert!(is_web("https://a.b/c?d=e&f") && is_web("HTTP://localhost:3000"));
        for url in ["file:///C:/x.exe", r"C:\x.exe", "src/main.rs", "https://a.b/\" --option", "https://a.b/ c"] {
            assert!(!is_web(url), "{url}");
        }
    }

    #[test]
    fn a_session_id_is_a_lower_case_uuid() {
        let g = GUID::from_u128(0x0193A1B2_C3D4_7E5F_8A9B_0C1D2E3F4A5B);
        assert_eq!(uuid(&g), "0193a1b2-c3d4-7e5f-8a9b-0c1d2e3f4a5b");
    }

    #[test]
    fn oem_reads_the_accents_of_a_console_message() {
        // "Accès refusé" in code page 850, as in 437
        assert_eq!(oem(b"Acc\x8as refus\x82"), "Accès refusé");
        assert_eq!(oem(b""), "");
    }
}
