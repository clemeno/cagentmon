//! Pure logic of the agent graph: which processes and subagents form the
//! trees, their totals, where each node sits, and the short label of a process.

use std::collections::{HashMap, HashSet};
use std::ops::AddAssign;
use std::path::PathBuf;
use std::time::{Duration, Instant};

use crate::art;
use crate::claude::{Agent, Session};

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

/// Process names that start a tree: Claude sessions, and the Docker / WSL VM.
const ROOTS: [&str; 3] = ["claude.exe", "vmmemwsl", "vmmem"];

/// What a graph node stands for: a process, or a subagent (by index).
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Item {
    Proc(usize),
    Agent(usize),
}

/// A node of the graph. A parent always comes before its children.
#[derive(Debug)]
pub struct Node {
    pub item: Item,
    /// The same from one sample to the next.
    pub key: String,
    pub parent: Option<usize>,
    pub depth: usize,
    /// Oldest first, processes and subagents alike.
    pub children: Vec<usize>,
    /// The resources of its whole subtree.
    pub total: Stats,
    /// Its row in the graph.
    pub row: f32,
    /// A session whose spinner verb has an illustration, shown under its text.
    pub b_art: bool,
    /// A session whose spinner verb shows as one more line of text instead.
    pub b_verb: bool,
}

/// The rows a subtree takes, remembered from one sample to the next.
struct Band {
    rows: u32,
    /// The last time it had no more blank rows than it keeps on purpose.
    used_at: Instant,
}

/// Builds the agent trees, sample after sample.
#[derive(Default)]
pub struct Trees {
    /// The rows of each subtree, by its node's key.
    bands: HashMap<String, Band>,
}

impl Trees {
    /// The agent trees at `now`, depth-first, each node placed: every process
    /// of `ROOTS` with no such ancestor, then all its descendants, then the
    /// subagents of each session in it (`sessions` is by PID).
    /// `b_animations`: a busy session shows its illustration, when its verb
    /// has one. `b_compact`: every subtree packed tight.
    pub fn build(
        &mut self,
        procs: &[Proc],
        sessions: &HashMap<u32, Session>,
        agents: &[Agent],
        now: Instant,
        b_animations: bool,
        b_compact: bool,
    ) -> Vec<Node> {
        let mut nodes = forest(procs);
        // every session box gets its subagents, a session nested in another one's tree included
        for i in 0..nodes.len() {
            let Item::Proc(p) = nodes[i].item else { continue };
            let pid = procs[p].pid;
            let Some(s) = sessions.get(&pid) else { continue };
            nodes[i].b_art = b_animations && s.art().and_then(art::illustration).is_some();
            nodes[i].b_verb = !nodes[i].b_art && s.verb.is_some();
            let depth = nodes[i].depth + 1;
            for (a, agent) in agents.iter().enumerate().filter(|(_, a)| a.session == pid) {
                attach(&mut nodes, Some(i), depth, Item::Agent(a), agent.id.clone(), Stats::default());
            }
        }
        // so a new box goes below its siblings
        let start = |item| match item {
            Item::Proc(i) => procs[i].start,
            Item::Agent(a) => agents[a].started,
        };
        for i in 0..nodes.len() {
            let mut kids = std::mem::take(&mut nodes[i].children);
            // stable: processes of the same second keep forest's PID order
            kids.sort_by_key(|&k| start(nodes[k].item));
            nodes[i].children = kids;
        }
        for i in (0..nodes.len()).rev() {
            if let Some(p) = nodes[i].parent {
                let own = nodes[i].total;
                nodes[p].total += own;
            }
        }
        self.place(&mut nodes, now, b_compact);
        nodes
    }

    /// Gives each node its row. Each subtree takes a band of rows: the node on
    /// its first row, its children's bands stacked below in order, one blank row
    /// between trees; a box with an illustration takes `ART_ROWS` at least, a
    /// nested one with a verb 2. A band grows at once when it overflows (a tree
    /// with `SLACK` spare rows), and shrinks only after `HOLD` with rows to
    /// spare: a new box mostly lands in space already there, and one that ends
    /// leaves its space a while. `b_compact` packs every band tight, without
    /// spare or held rows.
    fn place(&mut self, nodes: &mut [Node], now: Instant, b_compact: bool) {
        let mut height = vec![0; nodes.len()];
        // children come after their parent, so backward gives each child's height first
        for (i, n) in nodes.iter().enumerate().rev() {
            let kids = n.children.iter().map(|&k| height[k]).sum::<u32>();
            let own = match n {
                n if n.b_art => ART_ROWS,
                // a root's verb line fits in the blank row under its tree
                n if n.b_verb && n.parent.is_some() => 2,
                _ => 1,
            };
            let need = kids.max(own);
            let slack = if n.parent.is_none() && !b_compact { SLACK } else { 0 };
            // the rows beside an illustration are spare already
            let full = (kids.max(1) + slack).max(own);
            let b = self.bands.entry(n.key.clone()).or_insert(Band { rows: full, used_at: now });
            if b_compact || need > b.rows || (full < b.rows && now.duration_since(b.used_at) > HOLD) {
                *b = Band { rows: full, used_at: now };
            } else if full >= b.rows {
                b.used_at = now;
            }
            height[i] = b.rows;
        }
        let live: HashSet<&String> = nodes.iter().map(|n| &n.key).collect();
        self.bands.retain(|k, _| live.contains(k));

        let mut rows = vec![0; nodes.len()];
        let mut next = 0;
        for (i, n) in nodes.iter_mut().enumerate() {
            if n.parent.is_none() {
                rows[i] = next;
                next += height[i] + 1;
            }
            n.row = rows[i] as f32;
            let mut r = rows[i];
            for &k in &n.children {
                rows[k] = r;
                r += height[k];
            }
        }
    }
}

/// The processes of the trees, depth-first: each one of `ROOTS` that has no
/// such ancestor, then all its descendants, with its own stats as its total.
fn forest(procs: &[Proc]) -> Vec<Node> {
    let is_root = |p: &Proc| ROOTS.iter().any(|r| p.name.eq_ignore_ascii_case(r));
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
        push(&mut nodes, procs, &kids, &mut seen, r, None);
    }
    nodes
}

fn push(
    nodes: &mut Vec<Node>,
    procs: &[Proc],
    kids: &[Vec<usize>],
    seen: &mut [bool],
    proc: usize,
    parent: Option<usize>,
) {
    if std::mem::replace(&mut seen[proc], true) {
        return;
    }
    let p = &procs[proc];
    let depth = parent.map_or(0, |i| nodes[i].depth + 1);
    // a reused PID comes with another start time, so it gets a new key
    let me = attach(nodes, parent, depth, Item::Proc(proc), format!("{}@{}", p.pid, p.start), p.stats);
    for &k in &kids[proc] {
        push(nodes, procs, kids, seen, k, Some(me));
    }
}

/// Appends a node under `parent`, with its `own` stats, and returns its index.
fn attach(nodes: &mut Vec<Node>, parent: Option<usize>, depth: usize, item: Item, key: String, own: Stats) -> usize {
    let me = nodes.len();
    nodes.push(Node {
        item,
        key,
        parent,
        depth,
        children: Vec::new(),
        total: own,
        row: 0.0,
        b_art: false,
        b_verb: false,
    });
    if let Some(p) = parent {
        nodes[p].children.push(me);
    }
    me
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
    use crate::claude::Status;
    use std::path::PathBuf;
    use std::time::SystemTime;

    fn p(pid: u32, parent: u32, start: u64, name: &str) -> Proc {
        let stats = Stats { cpu: 1.0, private: 10, procs: 1, ..Stats::default() };
        Proc { pid, parent: Some(parent), start, name: name.into(), cmd: vec![], exe: None, stats }
    }

    /// The session files of `pids`, each busy with the spinner's `verb`.
    fn busy(pids: &[u32], verb: &str) -> HashMap<u32, Session> {
        let session = || Session {
            id: String::new(),
            name: String::new(),
            cwd: String::new(),
            status: Status::Busy,
            entrypoint: "cli".into(),
            kind: String::new(),
            version: String::new(),
            transcript: None,
            since: SystemTime::UNIX_EPOCH,
            ctx: None,
            verb: Some(verb.into()),
            state: None,
        };
        pids.iter().map(|&pid| (pid, session())).collect()
    }

    fn agent(session: u32, id: &str, started: u64) -> Agent {
        Agent {
            session,
            id: id.into(),
            path: PathBuf::new(),
            started,
            kind: String::new(),
            description: String::new(),
            last_write: SystemTime::UNIX_EPOCH,
            b_interrupted: false,
            ctx: None,
        }
    }

    /// The trees of `procs` alone, sampled once.
    fn once(procs: &[Proc]) -> Vec<Node> {
        Trees::default().build(procs, &HashMap::new(), &[], Instant::now(), false, false)
    }

    #[test]
    fn a_tree_keeps_descendants_and_drops_reused_pids_and_nested_roots() {
        let procs = [
            p(10, 1, 100, "claude.exe"),
            p(20, 10, 101, "bash.exe"),
            p(30, 20, 102, "node.exe"),
            p(40, 20, 103, "claude.exe"), // nested session: stays in its parent's tree
            p(50, 10, 50, "old.exe"),     // older than pid 10: its parent PID was reused
            p(60, 1, 10, "code.exe"),     // not an agent
            p(70, 1, 200, "vmmemWSL"),
        ];
        let nodes = once(&procs);
        let order: Vec<_> = nodes.iter().map(|n| (n.item, n.depth)).collect();
        // children oldest first
        let tree = [(Item::Proc(0), 0), (Item::Proc(1), 1), (Item::Proc(2), 2), (Item::Proc(3), 2), (Item::Proc(6), 0)];
        assert_eq!(order, tree);
        assert_eq!(nodes[1].children, [2, 3]);
        // a reused PID comes with another start time: another key
        assert_eq!(nodes[0].key, "10@100");
    }

    #[test]
    fn subagents_go_under_their_session_among_its_processes_by_start() {
        // a session, two of its processes, one a session of its own
        let procs = [p(10, 1, 100, "claude.exe"), p(20, 10, 101, "a"), p(30, 10, 103, "claude.exe")];
        let agents = [agent(30, "agent-n", 104), agent(10, "agent-a", 102), agent(99, "agent-gone", 1)];
        let sessions = busy(&[10, 30], "Baking");
        let nodes = Trees::default().build(&procs, &sessions, &agents, Instant::now(), false, false);
        let kids = |i: usize| nodes[i].children.iter().map(|&k| nodes[k].key.as_str()).collect::<Vec<_>>();
        assert_eq!(kids(0), ["20@101", "agent-a", "30@103"]);
        assert_eq!(kids(2), ["agent-n"]);
        // that of no session here has no box
        assert_eq!(nodes.len(), 5);
        // each in its place, in that order
        let mut by_row: Vec<_> = nodes.iter().filter(|n| n.depth == 1).map(|n| (n.row, n.key.as_str())).collect();
        by_row.sort_by(|a, b| a.0.total_cmp(&b.0));
        assert_eq!(by_row, [(0.0, "20@101"), (1.0, "agent-a"), (2.0, "30@103")]);
    }

    #[test]
    fn a_node_s_total_is_its_subtree_s_a_subagent_adding_none() {
        let procs = [p(10, 1, 100, "claude.exe"), p(20, 10, 101, "a"), p(30, 20, 102, "b")];
        let agents = [agent(10, "agent-a", 102)];
        let sessions = busy(&[10], "Baking");
        let nodes = Trees::default().build(&procs, &sessions, &agents, Instant::now(), false, false);
        assert_eq!((nodes[0].total.procs, nodes[0].total.private), (3, 30));
        assert_eq!((nodes[1].total.procs, nodes[3].total), (2, Stats::default()));
    }

    /// Rows of the processes `(pid, parent, start)`, those under PID 1 being
    /// sessions, `secs` after `t0`, without compaction.
    fn layout(trees: &mut Trees, list: &[(u32, u32, u64)], t0: Instant, secs: u64) -> Vec<f32> {
        layout_as(trees, list, t0, secs, false)
    }

    fn layout_as(trees: &mut Trees, list: &[(u32, u32, u64)], t0: Instant, secs: u64, b_compact: bool) -> Vec<f32> {
        let procs: Vec<Proc> = list
            .iter()
            .map(|&(pid, parent, start)| p(pid, parent, start, if parent == 1 { "claude.exe" } else { "x" }))
            .collect();
        rows(&trees.build(&procs, &HashMap::new(), &[], t0 + Duration::from_secs(secs), false, b_compact))
    }

    fn rows(nodes: &[Node]) -> Vec<f32> {
        nodes.iter().map(|n| n.row).collect()
    }

    #[test]
    fn rows_keep_space_so_boxes_coming_and_going_move_nothing_else() {
        let t0 = Instant::now();
        let mut trees = Trees::default();
        let mut layout = |list: &[(u32, u32, u64)], secs: u64| layout(&mut trees, list, t0, secs);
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
        // a tree gone then back starts anew: its space was not kept
        assert_eq!(layout(&[s2], 221), [0.0]);
        assert_eq!(layout(&[s1, kid(20, 101), s2], 222), [0.0, 0.0, 4.0]);
    }

    #[test]
    fn rows_hold_the_height_of_inner_subtrees_too() {
        let t0 = Instant::now();
        let mut trees = Trees::default();
        // a session; its child a with two children; then b, a's younger sibling
        let (s, a, a1, a2, b) = ((10, 1, 100), (20, 10, 101), (21, 20, 102), (22, 20, 103), (30, 10, 104));
        assert_eq!(layout(&mut trees, &[s, a, a1, a2, b], t0, 0), [0.0, 0.0, 0.0, 1.0, 2.0]);
        // a2 ends: a keeps its 2 rows, so b stays
        assert_eq!(layout(&mut trees, &[s, a, a1, b], t0, 10), [0.0, 0.0, 0.0, 2.0]);
        // until HOLD runs out
        assert_eq!(layout(&mut trees, &[s, a, a1, b], t0, 61), [0.0, 0.0, 0.0, 1.0]);
    }

    #[test]
    fn rows_compact_drops_spare_and_held_rows_at_once() {
        let t0 = Instant::now();
        let mut trees = Trees::default();
        let (s1, a, b, s2) = ((10, 1, 100), (20, 10, 101), (30, 10, 102), (40, 1, 200));
        assert_eq!(layout(&mut trees, &[s1, a, b, s2], t0, 0), [0.0, 0.0, 1.0, 5.0]);
        // b ends: compaction takes back its row and the spare ones, within HOLD
        assert_eq!(layout_as(&mut trees, &[s1, a, s2], t0, 10, true), [0.0, 0.0, 2.0]);
        // compaction off: a band grows again, with its spare rows, when it overflows
        assert_eq!(layout(&mut trees, &[s1, a, b, s2], t0, 20), [0.0, 0.0, 1.0, 5.0]);
    }

    #[test]
    fn rows_make_room_for_an_illustration_which_children_share() {
        let kids = |n: u32| {
            let mut procs = vec![p(10, 1, 100, "claude.exe"), p(90, 1, 200, "claude.exe")];
            procs.extend((0..n).map(|i| p(20 + i, 10, 101, "x")));
            // the next tree's row
            let next = |verb: &str, b_animations: bool, b_compact: bool| {
                let sessions = busy(&[10], verb);
                let nodes = Trees::default().build(&procs, &sessions, &[], Instant::now(), b_animations, b_compact);
                assert_eq!(nodes[0].b_art, b_animations && verb == "Baking");
                nodes.last().unwrap().row
            };
            // a verb without its illustration takes no more room at a tree's root
            assert_eq!(next("Baking", false, true), n.max(1) as f32 + 1.0);
            assert_eq!(next("Running 2 tests", true, true), n.max(1) as f32 + 1.0);
            (next("Baking", true, false), next("Baking", true, true))
        };
        // one blank row after: spare rows only past the illustration's own
        assert_eq!(kids(0), (6.0, 6.0));
        assert_eq!(kids(3), (6.0, 6.0));
        assert_eq!(kids(6), (9.0, 7.0));
    }

    #[test]
    fn rows_make_room_for_a_verb_line_only_under_a_nested_session() {
        // a session, its two children, one a session too, then another session
        let procs = [
            p(10, 1, 100, "claude.exe"),
            p(20, 10, 101, "claude.exe"),
            p(30, 10, 102, "x"),
            p(40, 1, 200, "claude.exe"),
        ];
        let layout = |pids: &[u32]| {
            rows(&Trees::default().build(&procs, &busy(pids, "Baking"), &[], Instant::now(), false, true))
        };
        assert_eq!(layout(&[10]), [0.0, 0.0, 1.0, 3.0]);
        assert_eq!(layout(&[10, 20]), [0.0, 0.0, 2.0, 4.0]);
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
