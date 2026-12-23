//! Reads the PC every `INTERVAL` on its own thread: processes, Claude sessions
//! and their running subagents, memory, disks and GPUs.

use std::collections::{HashMap, VecDeque};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Mutex};
use std::thread::JoinHandle;
use std::time::{Duration, Instant, SystemTime};

use sysinfo::{DiskKind, Disks, Gpus, ProcessRefreshKind, ProcessesToUpdate, System, UpdateKind};
use windows::Win32::System::SystemInformation::{GlobalMemoryStatusEx, MEMORYSTATUSEX};

use crate::claude::{Agent, Claude, Quota, Session};
use crate::tree::{self, Band, Item, Node, Proc, Stats};

/// Process names that start a tree: Claude sessions, and the Docker / WSL VM.
const ROOTS: [&str; 3] = ["claude.exe", "vmmemwsl", "vmmem"];
/// Time between two samples.
pub const INTERVAL: Duration = Duration::from_secs(2);
/// Samples of history behind the side panel's charts: two minutes.
pub const HISTORY: usize = (120 / INTERVAL.as_secs()) as usize;

pub struct Disk {
    pub mount: String,
    pub b_ssd: bool,
    pub total: u64,
    pub free: u64,
    pub read: u64,
    pub write: u64,
}

pub struct Gpu {
    pub name: String,
    /// None when Windows' GPU counters cannot be read.
    pub usage: Option<f32>,
    pub vram_total: u64,
    pub vram_used: u64,
}

/// One sample of the side panel's charts, each value a fraction of its total.
#[derive(Clone)]
pub struct Point {
    pub cpu: f32,
    pub ram: f32,
    pub commit: f32,
    pub gpus: Vec<f32>,
}

pub struct Snapshot {
    pub procs: Vec<Proc>,
    pub nodes: Vec<Node>,
    /// Each node's key, the same from one snapshot to the next.
    pub keys: Vec<String>,
    /// The row of each node in the graph.
    pub rows: Vec<f32>,
    pub totals: Vec<Stats>,
    /// By the PID of their claude.exe.
    pub sessions: HashMap<u32, Session>,
    pub agents: Vec<Agent>,
    pub quotas: Vec<Quota>,
    /// When the status line the quotas come from was drawn.
    pub quotas_at: Option<SystemTime>,
    pub cpu: f32,
    pub cores: usize,
    pub ram_total: u64,
    pub ram_used: u64,
    pub commit_limit: u64,
    pub commit_used: u64,
    pub disks: Vec<Disk>,
    pub gpus: Vec<Gpu>,
    pub history: Vec<Point>,
    /// When it was taken, and how long that took.
    pub at: Instant,
    pub took: Duration,
}

pub type Shared = Arc<Mutex<Option<Arc<Snapshot>>>>;

struct Sampler {
    sys: System,
    disks: Disks,
    gpus: Gpus,
    claude: Claude,
    /// The graph's layout memory, by node key.
    bands: HashMap<String, Band>,
    /// The graph's Auto-compact toggle.
    compact: Arc<AtomicBool>,
    /// The graph's Animations toggle.
    animations: Arc<AtomicBool>,
    history: VecDeque<Point>,
    last: Instant,
}

/// Starts the sampling thread; each new snapshot lands in the returned slot
/// and repaints `ctx`. While `compact` is set, each sample packs the graph's
/// layout tight; while `animations` is, busy sessions get their illustration.
/// The thread only ends by a panic, which main's hook logs.
pub fn spawn(
    ctx: eframe::egui::Context,
    compact: Arc<AtomicBool>,
    animations: Arc<AtomicBool>,
) -> (Shared, JoinHandle<()>) {
    let shared: Shared = Arc::default();
    let slot = shared.clone();
    // built on its own thread: sysinfo's GPU query handle cannot move between threads
    let thread = std::thread::spawn(move || {
        let mut s = Sampler::new(compact, animations).expect("sysinfo starts");
        // the first sample only sets the baselines of the per-second rates
        s.sample();
        s.history.clear();
        loop {
            std::thread::sleep(INTERVAL);
            let snap = Arc::new(s.sample());
            *slot.lock().unwrap_or_else(|e| e.into_inner()) = Some(snap);
            ctx.request_repaint();
        }
    });
    (shared, thread)
}

impl Sampler {
    fn new(compact: Arc<AtomicBool>, animations: Arc<AtomicBool>) -> Result<Self, sysinfo::Error> {
        Ok(Sampler {
            sys: System::new()?,
            disks: Disks::new_with_refreshed_list()?,
            gpus: Gpus::new_with_refreshed_list()?,
            claude: Claude::new(std::env::home_dir().expect("a home folder").join(".claude")),
            bands: HashMap::new(),
            compact,
            animations,
            history: VecDeque::with_capacity(HISTORY),
            last: Instant::now(),
        })
    }

    fn sample(&mut self) -> Snapshot {
        let at = Instant::now();
        let secs = self.last.elapsed().as_secs_f64().max(0.001);
        self.last = at;
        let per_sec = |bytes: u64| (bytes as f64 / secs) as u64;

        self.sys.refresh_cpu_usage();
        let kind = ProcessRefreshKind::nothing()
            .with_cpu()
            .with_memory()
            .with_disk_usage()
            .with_gpu_usage()
            .with_cmd(UpdateKind::OnlyIfNotSet)
            .with_exe(UpdateKind::OnlyIfNotSet);
        self.sys.refresh_processes_specifics(ProcessesToUpdate::All, true, kind);
        let cores = self.sys.cpus().len().max(1);
        let procs: Vec<Proc> = self
            .sys
            .processes()
            .values()
            .map(|p| Proc {
                pid: p.pid().as_u32(),
                parent: p.parent().map(|x| x.as_u32()),
                start: p.start_time(),
                name: p.name().to_string_lossy().into_owned(),
                cmd: p.cmd().iter().map(|a| a.to_string_lossy().into_owned()).collect(),
                exe: p.exe().map(|e| e.to_path_buf()),
                stats: Stats {
                    cpu: p.cpu_usage() / cores as f32,
                    // on Windows sysinfo's virtual memory is the private bytes
                    private: p.virtual_memory(),
                    // every I/O of the process: disk, but also network and pipes
                    read: per_sec(p.disk_usage().read_bytes),
                    write: per_sec(p.disk_usage().written_bytes),
                    gpu: p.gpu_usage().unwrap_or(0.0),
                    procs: 1,
                },
            })
            .collect();

        // first: the status line also gives the context window size of its model
        let (quotas, quotas_at) = self.claude.quotas();
        let claudes: HashMap<u32, u64> =
            procs.iter().filter(|p| p.name.eq_ignore_ascii_case("claude.exe")).map(|p| (p.pid, p.start)).collect();
        let is_live =
            |pid, start: Option<u64>| claudes.get(&pid).is_some_and(|&s| start.is_none_or(|t| t.abs_diff(s) <= 1));
        let sessions = self.claude.sessions(is_live, crate::terminal::screen);
        let mut nodes = tree::forest(&procs, |p| ROOTS.iter().any(|r| p.name.eq_ignore_ascii_case(r)));
        // every session box gets its subagents, a session nested in another one's tree included
        let mut agents = Vec::new();
        for i in 0..nodes.len() {
            let Item::Proc(p) = nodes[i].item else { continue };
            if let Some(s) = sessions.get(&procs[p].pid) {
                nodes[i].b_art =
                    self.animations.load(Ordering::Relaxed) && s.art().and_then(crate::art::illustration).is_some();
                nodes[i].b_verb = !nodes[i].b_art && s.verb.is_some();
                let depth = nodes[i].depth + 1;
                for a in self.claude.agents(&s.id) {
                    tree::attach(&mut nodes, Some(i), Item::Agent(agents.len()), depth);
                    agents.push(a);
                }
            }
        }
        tree::sort_children(&mut nodes, |item| match item {
            Item::Proc(i) => procs[i].start,
            Item::Agent(a) => agents[a].started,
        });
        let totals = tree::totals(&nodes, |item| match item {
            Item::Proc(i) => procs[i].stats,
            Item::Agent(_) => Stats::default(),
        });
        // a reused PID comes with another start time, so it gets a new key
        let keys: Vec<String> = nodes
            .iter()
            .map(|n| match n.item {
                Item::Proc(i) => format!("{}@{}", procs[i].pid, procs[i].start),
                Item::Agent(a) => agents[a].id.clone(),
            })
            .collect();
        let rows = tree::rows(&nodes, &keys, &mut self.bands, at, self.compact.load(Ordering::Relaxed));

        let mem = memory();
        self.disks.refresh(true);
        let disks = self
            .disks
            .iter()
            .map(|d| Disk {
                mount: d.mount_point().display().to_string(),
                b_ssd: d.kind() == DiskKind::SSD,
                total: d.total_space(),
                free: d.available_space(),
                read: per_sec(d.usage().read_bytes),
                write: per_sec(d.usage().written_bytes),
            })
            .collect();
        self.gpus.refresh(false);
        let gpus: Vec<Gpu> = self
            .gpus
            .iter()
            .map(|g| Gpu {
                name: g.model().unwrap_or("GPU").to_string(),
                usage: g.usage(),
                vram_total: g.total_memory().unwrap_or(0),
                vram_used: g.used_memory().unwrap_or(0),
            })
            .collect();

        let cpu = self.sys.global_cpu_usage();
        let frac = |used: u64, total: u64| used as f32 / total.max(1) as f32;
        if self.history.len() == HISTORY {
            self.history.pop_front();
        }
        self.history.push_back(Point {
            cpu: cpu / 100.0,
            ram: frac(mem.ram_used, mem.ram_total),
            commit: frac(mem.commit_used, mem.commit_limit),
            gpus: gpus.iter().map(|g| g.usage.unwrap_or(0.0) / 100.0).collect(),
        });

        Snapshot {
            procs,
            nodes,
            keys,
            rows,
            totals,
            sessions,
            agents,
            quotas,
            quotas_at,
            cpu,
            cores,
            ram_total: mem.ram_total,
            ram_used: mem.ram_used,
            commit_limit: mem.commit_limit,
            commit_used: mem.commit_used,
            disks,
            gpus,
            history: self.history.iter().cloned().collect(),
            at,
            took: at.elapsed(),
        }
    }
}

struct Memory {
    ram_total: u64,
    ram_used: u64,
    commit_limit: u64,
    commit_used: u64,
}

/// RAM and commit charge (RAM plus the pagefile's current size), as Task
/// Manager counts them; all zero if Windows refuses the call, which turns the
/// commit bar red.
fn memory() -> Memory {
    let mut m = MEMORYSTATUSEX { dwLength: size_of::<MEMORYSTATUSEX>() as u32, ..Default::default() };
    if unsafe { GlobalMemoryStatusEx(&mut m) }.is_err() {
        m = MEMORYSTATUSEX::default();
    }
    Memory {
        ram_total: m.ullTotalPhys,
        ram_used: m.ullTotalPhys - m.ullAvailPhys,
        commit_limit: m.ullTotalPageFile,
        commit_used: m.ullTotalPageFile - m.ullAvailPageFile,
    }
}
