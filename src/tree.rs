//! Pure logic of the agent graph: which processes form the trees, their
//! totals, where each node sits, and the short label of a process.

use std::collections::HashMap;
use std::ops::AddAssign;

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
}

/// The agent trees, depth-first: each process `is_root` accepts that has no
/// such ancestor, then all its descendants.
pub fn forest(procs: &[Proc], is_root: impl Fn(&Proc) -> bool) -> Vec<Node> {
    let by_pid: HashMap<u32, usize> = procs.iter().enumerate().map(|(i, p)| (p.pid, i)).collect();
    let parent_of = |i: usize| {
        procs[i]
            .parent
            .and_then(|pp| by_pid.get(&pp).copied())
            .filter(|&j| j != i && procs[j].start <= procs[i].start)
    };
    let mut kids = vec![Vec::new(); procs.len()];
    for i in 0..procs.len() {
        if let Some(j) = parent_of(i) {
            kids[j].push(i);
        }
    }
    let key = |&i: &usize| (procs[i].name.to_lowercase(), procs[i].pid);
    for k in &mut kids {
        k.sort_by_key(key);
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
    let mut roots: Vec<usize> =
        (0..procs.len()).filter(|&i| is_root(&procs[i]) && !has_root_ancestor(i)).collect();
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
    nodes.push(Node { item, parent, depth, children: Vec::new() });
    if let Some(p) = parent {
        nodes[p].children.push(me);
    }
    me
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

/// Row of each node: a leaf takes the next free row, a parent sits midway
/// between its first and last child, and one blank row separates the trees.
pub fn rows(nodes: &[Node]) -> Vec<f32> {
    fn place(nodes: &[Node], i: usize, next: &mut f32, rows: &mut [f32]) {
        let c = &nodes[i].children;
        if c.is_empty() {
            rows[i] = *next;
            *next += 1.0;
        } else {
            for &k in c {
                place(nodes, k, next, rows);
            }
            rows[i] = (rows[c[0]] + rows[c[c.len() - 1]]) / 2.0;
        }
    }
    let mut rows = vec![0.0; nodes.len()];
    let mut next = 0.0;
    for i in (0..nodes.len()).filter(|&i| nodes[i].parent.is_none()) {
        place(nodes, i, &mut next, &mut rows);
        next += 1.0;
    }
    rows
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
        .or_else(|| {
            args.iter()
                .find(|a| !is_flag(a))
                .map(|a| a.rsplit(['/', '\\']).next().unwrap_or(a).to_string())
        });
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
        Proc { pid, parent: Some(parent), start, name: name.into(), cmd: vec![], stats }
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
        assert_eq!(
            order,
            [(Item::Proc(0), 0), (Item::Proc(1), 1), (Item::Proc(3), 2), (Item::Proc(2), 2)]
        );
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

    #[test]
    fn rows_center_parents_and_gap_trees() {
        let procs = vec![
            p(10, 1, 100, "claude.exe"),
            p(20, 10, 101, "a"),
            p(30, 10, 102, "b"),
            p(40, 1, 200, "claude.exe"),
        ];
        let nodes = forest(&procs, is_claude);
        assert_eq!(rows(&nodes), [0.5, 0.0, 1.0, 3.0]);
    }

    #[test]
    fn label_shows_what_the_process_runs() {
        let cmd = |s: &[&str]| s.iter().map(|a| a.to_string()).collect::<Vec<_>>();
        assert_eq!(
            label("node.exe", &cmd(&["node", "--max-old", r"C:\x\tsserver.js"])),
            "node.exe  tsserver.js"
        );
        assert_eq!(label("bash.exe", &cmd(&["bash", "-c", "cargo build\nls"])), "bash.exe  cargo build");
        assert_eq!(label("cmd.exe", &cmd(&["cmd", "/d", "/s", "/c", "npx x"])), "cmd.exe  npx x");
        assert_eq!(label("bash.exe", &cmd(&["bash", "/c/tools/run.sh"])), "bash.exe  run.sh");
        assert_eq!(label("claude.exe", &[]), "claude.exe");
    }
}
