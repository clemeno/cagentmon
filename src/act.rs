//! What the graph's right-click menu and the transcripts do outside the
//! window: bring a session's window forward, resume an ended session or
//! start a new one in a picked folder, open a transcript, a program's folder
//! or a web address, end a process tree.

use std::collections::HashMap;
use std::os::windows::process::CommandExt;
use std::path::{Path, PathBuf};
use std::process::Command;

use sysinfo::{Pid, ProcessRefreshKind, ProcessesToUpdate, System};
use windows::Win32::Foundation::{E_FAIL, ERROR_CANCELLED, HWND, LPARAM};
use windows::Win32::Globalization::{CP_OEMCP, MULTI_BYTE_TO_WIDE_CHAR_FLAGS, MultiByteToWideChar};
use windows::Win32::System::Com::{
    CLSCTX_INPROC_SERVER, COINIT_APARTMENTTHREADED, CoCreateInstance, CoInitializeEx, CoTaskMemFree, CoUninitialize,
};
use windows::Win32::UI::Shell::{
    FOS_FORCEFILESYSTEM, FOS_PICKFOLDERS, FileOpenDialog, IFileOpenDialog, IShellItem, SHCreateItemFromParsingName,
    SIGDN_FILESYSPATH, ShellExecuteW,
};
use windows::Win32::UI::WindowsAndMessaging::{
    EnumWindows, GetForegroundWindow, GetWindowTextLengthW, GetWindowThreadProcessId, IsIconic, IsWindowVisible,
    SW_RESTORE, SW_SHOWNORMAL, SetForegroundWindow, ShowWindow,
};
use windows::core::{BOOL, GUID, HSTRING, w};

use crate::tree::Proc;

/// Keeps a console program started from the windowless release build from flashing a console.
pub const CREATE_NO_WINDOW: u32 = 0x0800_0000;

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

/// Whether `pid` is still the process that started at `start`: the sample is
/// up to 2 s old, and Windows may have reused the PID of one that ended.
pub fn is_same_process(pid: u32, start: u64) -> Result<bool, String> {
    let mut sys = System::new().map_err(|e| format!("could not read the processes: {e}"))?;
    let id = Pid::from_u32(pid);
    sys.refresh_processes_specifics(ProcessesToUpdate::Some(&[id]), false, ProcessRefreshKind::nothing());
    Ok(sys.process(id).is_some_and(|p| p.start_time() == start))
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
