//! Pure logic of the agent graph: which processes form the trees, their
//! totals, where each node sits, and the short label of a process.

use std::collections::{HashMap, HashSet};
use std::ops::AddAssign;
use std::path::PathBuf;
use std::time::{Duration, Instant};

/// How long a subtree keeps rows it no longer needs: boxes that come and go
/// every few seconds then do not move the rest of the graph.
const HOLD: Duration = Duration::from_secs(60);
/// Blank rows kept at the bottom of each tree for its next boxes.
const SLACK: u32 = 2;
/// Rows a box with an illustration takes, which its children share.
pub const ART_ROWS: u32 = 5;

/// Resources one process uses, or a whole subtree once summed.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Stats {
    /// Share of the whole machine's CPU, in percent.
    pub cpu: f32,
    /// Private bytes: the commit charge held.
    pub private: u64,
    /// Disk bytes read per second.
    pub read: u64,
    /// Disk bytes written per second.
    pub write: u64,
    /// GPU usage, in percent.
    pub gpu: f32,
    /// Processes counted.
    pub procs: u32,
}

impl AddAssign for Stats {
    fn add_assign(&mut self, o: Self) {
        self.cpu += o.cpu;
        self.private += o.private;
        self.read += o.read;
        self.write += o.write;
        self.gpu += o.gpu;
        self.procs += o.procs;
    }
}

/// One process as sampled.
pub struct Proc {
    pub pid: u32,
    pub parent: Option<u32>,
    /// Start time in seconds: a child older than its parent holds a reused PID.
    pub start: u64,
    pub name: String,
    pub cmd: Vec<String>,
    /// Its program's path, when Windows lets it be read.
    pub exe: Option<PathBuf>,
    pub stats: Stats,
}

/// What a graph node stands for: a process, or a subagent (by index).
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Item {
    Proc(usize),
    Agent(usize),
}

/// A node of the graph. A parent always comes before its children.
#[derive(Debug, PartialEq)]
pub struct Node {
    pub item: Item,
    pub parent: Option<usize>,
    pub depth: usize,
    pub children: Vec<usize>,
    /// A session whose spinner verb has an illustration, shown under its text.
    pub b_art: bool,
    /// A session whose spinner verb shows as one more line of text instead.
    pub b_verb: bool,
}

/// The agent trees, depth-first: each process `is_root` accepts that has no
/// such ancestor, then all its descendants.
pub fn forest(procs: &[Proc], is_root: impl Fn(&Proc) -> bool) -> Vec<Node> {
    let by_pid: HashMap<u32, usize> = procs.iter().enumerate().map(|(i, p)| (p.pid, i)).collect();
    let parent_of = |i: usize| {
        procs[i].parent.and_then(|pp| by_pid.get(&pp).copied()).filter(|&j| j != i && procs[j].start <= procs[i].start)
    };
    let mut kids = vec![Vec::new(); procs.len()];
    for i in 0..procs.len() {
        if let Some(j) = parent_of(i) {
            kids[j].push(i);
        }
    }
    // oldest first, so a new child goes last and its siblings keep their rows
    for k in &mut kids {
        k.sort_by_key(|&i| (procs[i].start, procs[i].pid));
    }
    let has_root_ancestor = |mut i: usize| {
        // the step limit guards against a parent loop of processes started in the same second
        for _ in 0..procs.len() {
            match parent_of(i) {
                Some(j) if is_root(&procs[j]) => return true,
                Some(j) => i = j,
                None => return false,
            }
        }
        false
    };
    let mut roots: Vec<usize> = (0..procs.len()).filter(|&i| is_root(&procs[i]) && !has_root_ancestor(i)).collect();
    roots.sort_by_key(|&i| (procs[i].start, procs[i].pid));

    let mut nodes = Vec::new();
    let mut seen = vec![false; procs.len()];
    for r in roots {
        push(&mut nodes, &kids, &mut seen, r, None, 0);
    }
    nodes
}

fn push(
    nodes: &mut Vec<Node>,
    kids: &[Vec<usize>],
    seen: &mut [bool],
    proc: usize,
    parent: Option<usize>,
    depth: usize,
) {
    if std::mem::replace(&mut seen[proc], true) {
        return;
    }
    let me = attach(nodes, parent, Item::Proc(proc), depth);
    for &k in &kids[proc] {
        push(nodes, kids, seen, k, Some(me), depth + 1);
    }
}

/// Appends a node under `parent` and returns its index.
pub fn attach(nodes: &mut Vec<Node>, parent: Option<usize>, item: Item, depth: usize) -> usize {
    let me = nodes.len();
    nodes.push(Node { item, parent, depth, children: Vec::new(), b_art: false, b_verb: false });
    if let Some(p) = parent {
        nodes[p].children.push(me);
    }
    me
}

/// Orders each node's children oldest first, `start` giving an item's start in
/// Unix seconds, so a new box goes below its siblings: once the subagents are
/// attached after the processes.
pub fn sort_children(nodes: &mut [Node], start: impl Fn(Item) -> u64) {
    for i in 0..nodes.len() {
        let mut c = std::mem::take(&mut nodes[i].children);
        // stable: processes of the same second keep forest's PID order
        c.sort_by_key(|&k| start(nodes[k].item));
        nodes[i].children = c;
    }
}

/// Each node's stats summed over its subtree, `own` giving a node's own stats.
pub fn totals(nodes: &[Node], own: impl Fn(Item) -> Stats) -> Vec<Stats> {
    let mut t: Vec<Stats> = nodes.iter().map(|n| own(n.item)).collect();
    for i in (0..nodes.len()).rev() {
        if let Some(p) = nodes[i].parent {
            let s = t[i];
            t[p] += s;
        }
    }
    t
}

/// The rows a subtree takes, remembered from one sample to the next.
pub struct Band {
    rows: u32,
    /// The last time it had no more blank rows than it keeps on purpose.
    used_at: Instant,
}

/// Row of each node. Each subtree takes a band of rows: the node on its first
/// row, its children's bands stacked below in order, one blank row between
/// trees; a box with an illustration takes `ART_ROWS` at least, a nested one
/// with a verb 2. A band grows at once when it overflows (a tree with `SLACK` spare
/// rows), and shrinks only after `HOLD` with rows to spare: a new box mostly
/// lands in space already there, and one that ends leaves its space a while.
/// `keys` name the nodes across samples; `bands` is their memory. `b_compact`
/// packs every band tight, without spare or held rows.
pub fn rows(
    nodes: &[Node],
    keys: &[String],
    bands: &mut HashMap<String, Band>,
    now: Instant,
    b_compact: bool,
) -> Vec<f32> {
    let mut height = vec![0; nodes.len()];
    // children come after their parent, so backward gives each child's height first
    for i in (0..nodes.len()).rev() {
        let kids = nodes[i].children.iter().map(|&k| height[k]).sum::<u32>();
        let own = match &nodes[i] {
            n if n.b_art => ART_ROWS,
            // a root's verb line fits in the blank row under its tree
            n if n.b_verb && n.parent.is_some() => 2,
            _ => 1,
        };
        let need = kids.max(own);
        let slack = if nodes[i].parent.is_none() && !b_compact { SLACK } else { 0 };
        // the rows beside an illustration are spare already
        let full = (kids.max(1) + slack).max(own);
        let b = bands.entry(keys[i].clone()).or_insert(Band { rows: full, used_at: now });
        if b_compact || need > b.rows || (full < b.rows && now.duration_since(b.used_at) > HOLD) {
            *b = Band { rows: full, used_at: now };
        } else if full >= b.rows {
            b.used_at = now;
        }
        height[i] = b.rows;
    }
    let live: HashSet<&String> = keys.iter().collect();
    bands.retain(|k, _| live.contains(k));

    let mut rows = vec![0; nodes.len()];
    let mut next = 0;
    for (i, n) in nodes.iter().enumerate() {
        if n.parent.is_none() {
            rows[i] = next;
            next += height[i] + 1;
        }
        let mut r = rows[i];
        for &k in &n.children {
            rows[k] = r;
            r += height[k];
        }
    }
    rows.into_iter().map(|r| r as f32).collect()
}

/// Process name plus what it runs: the first line of the command of `bash -c`
/// or `cmd /c`, or else the file name of its first argument that is not a
/// flag (`node.exe tsserver.js`).
pub fn label(name: &str, cmd: &[String]) -> String {
    let args = cmd.get(1..).unwrap_or_default();
    // a short /x is a Windows switch; a longer /c/Users/... is a Git Bash path
    let is_flag = |a: &String| a.starts_with('-') || (a.starts_with('/') && a.len() <= 3);
    let hint = args
        .iter()
        .position(|a| a == "-c" || a.eq_ignore_ascii_case("/c"))
        .and_then(|c| args.get(c + 1))
        .map(|c| c.lines().next().unwrap_or("").to_string())
        .or_else(|| args.iter().find(|a| !is_flag(a)).map(|a| a.rsplit(['/', '\\']).next().unwrap_or(a).to_string()));
    match hint {
        Some(h) if !h.is_empty() => format!("{name}  {h}"),
        _ => name.to_string(),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn p(pid: u32, parent: u32, start: u64, name: &str) -> Proc {
        let stats = Stats { cpu: 1.0, private: 10, procs: 1, ..Stats::default() };
        Proc { pid, parent: Some(parent), start, name: name.into(), cmd: vec![], exe: None, stats }
    }

    fn is_claude(p: &Proc) -> bool {
        p.name == "claude.exe"
    }

    #[test]
    fn forest_keeps_descendants_and_drops_reused_pids_and_nested_roots() {
        let procs = vec![
            p(10, 1, 100, "claude.exe"),
            p(20, 10, 101, "bash.exe"),
            p(30, 20, 102, "node.exe"),
            p(40, 20, 103, "claude.exe"), // nested session: stays in its parent's tree
            p(50, 10, 50, "old.exe"),     // older than pid 10: its parent PID was reused
            p(60, 1, 10, "code.exe"),     // not an agent
        ];
        let nodes = forest(&procs, is_claude);
        let order: Vec<_> = nodes.iter().map(|n| (n.item, n.depth)).collect();
        // children oldest first
        assert_eq!(order, [(Item::Proc(0), 0), (Item::Proc(1), 1), (Item::Proc(2), 2), (Item::Proc(3), 2)]);
        assert_eq!(nodes[1].children, [2, 3]);
    }

    #[test]
    fn totals_sum_each_subtree() {
        let procs = vec![p(10, 1, 100, "claude.exe"), p(20, 10, 101, "a"), p(30, 20, 102, "b")];
        let mut nodes = forest(&procs, is_claude);
        attach(&mut nodes, Some(0), Item::Agent(0), 1);
        let t = totals(&nodes, |item| match item {
            Item::Proc(i) => procs[i].stats,
            Item::Agent(_) => Stats::default(),
        });
        assert_eq!((t[0].procs, t[0].private), (3, 30));
        assert_eq!(t[1].procs, 2);
    }

    /// Rows of the processes `(pid, parent, start)`, those under PID 1 being
    /// sessions, `secs` after `t0`, without compaction; the PID is the key.
    fn layout(bands: &mut HashMap<String, Band>, list: &[(u32, u32, u64)], t0: Instant, secs: u64) -> Vec<f32> {
        layout_as(bands, list, t0, secs, false)
    }

    fn layout_as(
        bands: &mut HashMap<String, Band>,
        list: &[(u32, u32, u64)],
        t0: Instant,
        secs: u64,
        b_compact: bool,
    ) -> Vec<f32> {
        let procs: Vec<Proc> = list
            .iter()
            .map(|&(pid, parent, start)| p(pid, parent, start, if parent == 1 { "claude.exe" } else { "x" }))
            .collect();
        let nodes = forest(&procs, is_claude);
        let keys: Vec<String> = nodes
            .iter()
            .map(|n| match n.item {
                Item::Proc(i) => procs[i].pid.to_string(),
                Item::Agent(a) => format!("agent{a}"),
            })
            .collect();
        rows(&nodes, &keys, bands, t0 + Duration::from_secs(secs), b_compact)
    }

    #[test]
    fn rows_keep_space_so_boxes_coming_and_going_move_nothing_else() {
        let t0 = Instant::now();
        let mut bands = HashMap::new();
        let mut layout = |list: &[(u32, u32, u64)], secs: u64| layout(&mut bands, list, t0, secs);
        let (s1, s2) = ((10, 1, 100), (40, 1, 200));
        let kid = |pid: u32, start: u64| (pid, 10, start);

        // parent on its first child's row; 2 children + 2 spare rows + 1 blank row before the next tree
        assert_eq!(layout(&[s1, kid(20, 101), kid(30, 102), s2], 0), [0.0, 0.0, 1.0, 5.0]);
        // a box ends: its space stays
        assert_eq!(layout(&[s1, kid(20, 101), s2], 10), [0.0, 0.0, 5.0]);
        // new boxes fill the spare rows
        let full = [s1, kid(20, 101), kid(50, 103), kid(60, 104), kid(70, 105), s2];
        assert_eq!(layout(&full, 20), [0.0, 0.0, 1.0, 2.0, 3.0, 5.0]);
        // one more overflows: the tree grows by it and 2 fresh spare rows
        let over = [s1, kid(20, 101), kid(50, 103), kid(60, 104), kid(70, 105), kid(80, 106), s2];
        assert_eq!(layout(&over, 30), [0.0, 0.0, 1.0, 2.0, 3.0, 4.0, 8.0]);
        // the space stays while unused for up to HOLD, then the tree shrinks
        assert_eq!(layout(&[s1, kid(20, 101), s2], 80), [0.0, 0.0, 8.0]);
        assert_eq!(layout(&[s1, kid(20, 101), s2], 91), [0.0, 0.0, 4.0]);
        // a band in use restarts its HOLD: emptied 20 s after its last full sample, it stays
        layout(&over, 150);
        layout(&over, 200);
        assert_eq!(layout(&[s1, kid(20, 101), s2], 220), [0.0, 0.0, 8.0]);
        // the bands of boxes gone are dropped
        drop(layout);
        assert_eq!(bands.len(), 3);
    }

    #[test]
    fn rows_hold_the_height_of_inner_subtrees_too() {
        let t0 = Instant::now();
        let mut bands = HashMap::new();
        // a session; its child a with two children; then b, a's younger sibling
        let (s, a, a1, a2, b) = ((10, 1, 100), (20, 10, 101), (21, 20, 102), (22, 20, 103), (30, 10, 104));
        assert_eq!(layout(&mut bands, &[s, a, a1, a2, b], t0, 0), [0.0, 0.0, 0.0, 1.0, 2.0]);
        // a2 ends: a keeps its 2 rows, so b stays
        assert_eq!(layout(&mut bands, &[s, a, a1, b], t0, 10), [0.0, 0.0, 0.0, 2.0]);
        // until HOLD runs out
        assert_eq!(layout(&mut bands, &[s, a, a1, b], t0, 61), [0.0, 0.0, 0.0, 1.0]);
    }

    #[test]
    fn rows_compact_drops_spare_and_held_rows_at_once() {
        let t0 = Instant::now();
        let mut bands = HashMap::new();
        let (s1, a, b, s2) = ((10, 1, 100), (20, 10, 101), (30, 10, 102), (40, 1, 200));
        assert_eq!(layout(&mut bands, &[s1, a, b, s2], t0, 0), [0.0, 0.0, 1.0, 5.0]);
        // b ends: compaction takes back its row and the spare ones, within HOLD
        assert_eq!(layout_as(&mut bands, &[s1, a, s2], t0, 10, true), [0.0, 0.0, 2.0]);
        // compaction off: a band grows again, with its spare rows, when it overflows
        assert_eq!(layout(&mut bands, &[s1, a, b, s2], t0, 20), [0.0, 0.0, 1.0, 5.0]);
    }

    #[test]
    fn rows_make_room_for_an_illustration_which_children_share() {
        let kids = |n: usize| {
            let mut nodes = Vec::new();
            attach(&mut nodes, None, Item::Proc(0), 0);
            nodes[0].b_art = true;
            for i in 0..n {
                attach(&mut nodes, Some(0), Item::Proc(i + 1), 1);
            }
            attach(&mut nodes, None, Item::Proc(n + 1), 0);
            let keys: Vec<String> = (0..nodes.len()).map(|i| i.to_string()).collect();
            let next = |b_compact| *rows(&nodes, &keys, &mut HashMap::new(), Instant::now(), b_compact).last().unwrap();
            (next(false), next(true))
        };
        // the next tree's row, one blank row after: spare rows only past the illustration's own
        assert_eq!(kids(0), (6.0, 6.0));
        assert_eq!(kids(3), (6.0, 6.0));
        assert_eq!(kids(6), (9.0, 7.0));
    }

    #[test]
    fn rows_make_room_for_a_verb_line_only_under_a_nested_session() {
        // a session, its two children, then another session
        let mut nodes = Vec::new();
        for (i, parent) in [None, Some(0), Some(0), None].into_iter().enumerate() {
            attach(&mut nodes, parent, Item::Proc(i), usize::from(parent.is_some()));
        }
        let keys: Vec<String> = (0..nodes.len()).map(|i| i.to_string()).collect();
        let layout = |nodes: &[Node]| rows(nodes, &keys, &mut HashMap::new(), Instant::now(), true);
        nodes[0].b_verb = true;
        assert_eq!(layout(&nodes), [0.0, 0.0, 1.0, 3.0]);
        nodes[1].b_verb = true;
        assert_eq!(layout(&nodes), [0.0, 0.0, 2.0, 4.0]);
    }

    #[test]
    fn sort_children_puts_subagents_among_processes_by_start() {
        let procs = vec![p(10, 1, 100, "claude.exe"), p(20, 10, 101, "a"), p(30, 10, 103, "b")];
        let mut nodes = forest(&procs, is_claude);
        attach(&mut nodes, Some(0), Item::Agent(0), 1);
        sort_children(&mut nodes, |item| match item {
            Item::Proc(i) => procs[i].start,
            Item::Agent(_) => 102,
        });
        assert_eq!(nodes[0].children, [1, 3, 2]);
    }

    #[test]
    fn label_shows_what_the_process_runs() {
        let cmd = |s: &[&str]| s.iter().map(|a| a.to_string()).collect::<Vec<_>>();
        assert_eq!(label("node.exe", &cmd(&["node", "--max-old", r"C:\x\tsserver.js"])), "node.exe  tsserver.js");
        assert_eq!(label("bash.exe", &cmd(&["bash", "-c", "cargo build\nls"])), "bash.exe  cargo build");
        assert_eq!(label("cmd.exe", &cmd(&["cmd", "/d", "/s", "/c", "npx x"])), "cmd.exe  npx x");
        assert_eq!(label("bash.exe", &cmd(&["bash", "/c/tools/run.sh"])), "bash.exe  run.sh");
        assert_eq!(label("claude.exe", &[]), "claude.exe");
    }
}
