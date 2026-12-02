//! What the graph's right-click menu does outside the window: bring a
//! session's window forward, resume an ended session, open a transcript or a
//! program's folder, end a process tree.

use std::collections::HashMap;
use std::os::windows::process::CommandExt;
use std::path::Path;
use std::process::Command;

use sysinfo::{Pid, ProcessRefreshKind, ProcessesToUpdate, System};
use windows::Win32::Foundation::{HWND, LPARAM};
use windows::Win32::Globalization::{CP_OEMCP, MULTI_BYTE_TO_WIDE_CHAR_FLAGS, MultiByteToWideChar};
use windows::Win32::UI::WindowsAndMessaging::{
    EnumWindows, GetWindowTextLengthW, GetWindowThreadProcessId, IsIconic, IsWindowVisible, SW_RESTORE,
    SetForegroundWindow, ShowWindow,
};
use windows::core::BOOL;

use crate::tree::Proc;

/// Keeps a console program started from the windowless release build from flashing a console.
const CREATE_NO_WINDOW: u32 = 0x0800_0000;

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
    spawn(Command::new("wt").args(["-d", cwd, "claude", "--resume", id]))
}

/// Opens a file with its default program.
pub fn open_file(path: &Path) -> Result<(), String> {
    spawn(Command::new("explorer").arg(path))
}

/// Opens Explorer on the folder of `path`, with the file selected.
pub fn show_in_folder(path: &Path) -> Result<(), String> {
    // Explorer reads `/select,"<path>"` as one argument, which the standard quoting would split
    spawn(Command::new("explorer").raw_arg(format!("/select,\"{}\"", path.display())))
}

/// Ends a process and every process it started, at once, once sure that
/// `pid` is still the process that started at `start`.
pub fn close_tree(pid: u32, start: u64) -> Result<(), String> {
    // the sample is up to 2 s old: its process may have ended, and Windows reused its PID
    let mut sys = System::new().map_err(|e| format!("could not read the processes: {e}"))?;
    let id = Pid::from_u32(pid);
    sys.refresh_processes_specifics(ProcessesToUpdate::Some(&[id]), false, ProcessRefreshKind::nothing());
    if sys.process(id).is_none_or(|p| p.start_time() != start) {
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
        Proc {
            pid,
            parent: Some(parent),
            start,
            name: String::new(),
            cmd: vec![],
            exe: None,
            stats: Stats::default(),
        }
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
    fn oem_reads_the_accents_of_a_console_message() {
        // "Accès refusé" in code page 850, as in 437
        assert_eq!(oem(b"Acc\x8as refus\x82"), "Accès refusé");
        assert_eq!(oem(b""), "");
    }
}
