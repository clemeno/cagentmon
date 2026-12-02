//! The agent trees as a pannable, zoomable graph: one box per process or
//! subagent, laid out left to right from each Claude session; and its legend.

use std::collections::HashMap;
use std::sync::Arc;
use std::sync::atomic::{AtomicBool, Ordering};

use eframe::egui::{self, Align2, Color32, FontId, Rect, Sense, Stroke, StrokeKind, Ui, pos2, vec2};

use crate::claude::Context;
use crate::sample::Snapshot;
use crate::tree::{self, Item, Node, Stats};
use crate::{age, since, size, started};

const NODE: egui::Vec2 = vec2(300.0, 74.0);
/// The box's corner radius and border width.
const RADIUS: f32 = 6.0;
const BORDER: f32 = 1.5;
const COL: f32 = NODE.x + 50.0;
const ROW: f32 = NODE.y + 12.0;
const BUSY: Color32 = Color32::from_rgb(80, 200, 120);
const IDLE: Color32 = Color32::from_rgb(130, 130, 130);
const AGENT: Color32 = Color32::from_rgb(170, 120, 230);
const DOCKER: Color32 = Color32::from_rgb(80, 150, 230);
const WARN: Color32 = Color32::from_rgb(230, 160, 60);
const ALERT: Color32 = Color32::from_rgb(210, 70, 70);
/// Context fill, in percent of the window, that turns orange, then red.
const CTX_WARN: f32 = 50.0;
const CTX_ALERT: f32 = 80.0;
/// CPU, in percent of the machine, at which the bottom bar is fully red.
const HEAT_FULL: f32 = 25.0;

/// What the box borders, the context fill and the bottom bar mean.
pub fn legend(ui: &mut Ui) {
    let weak = ui.visuals().weak_text_color();
    for (color, text) in [
        (BUSY, "Claude session, busy"),
        (IDLE, "Claude session idle, or a top-level claude.exe with no session file"),
        (AGENT, "subagent (runs inside its session's claude.exe)"),
        (DOCKER, "Docker / WSL VM"),
        (weak, "any other process"),
    ] {
        // wrapped, or a long line would widen the side panel
        ui.horizontal_wrapped(|ui| {
            let (r, _) = ui.allocate_exact_size(vec2(24.0, 12.0), Sense::hover());
            ui.painter().rect_stroke(r, 3.0, Stroke::new(1.5, color), StrokeKind::Inside);
            ui.label(text);
        });
    }
    ui.horizontal(|ui| {
        let normal = ui.visuals().text_color();
        for (color, text) in [(normal, "ctx 30%"), (WARN, "ctx 50%"), (ALERT, "ctx 80%"), (weak, "ctx 199k")] {
            ui.label(egui::RichText::new(text).monospace().color(color));
        }
    });
    ui.label(format!(
        "Context fill: orange from {CTX_WARN:.0}%, red from {CTX_ALERT:.0}%; tokens alone while the model's window is unknown."
    ));
    ui.horizontal_wrapped(|ui| {
        for cpu in [0.0, HEAT_FULL / 2.0, HEAT_FULL] {
            let (r, _) = ui.allocate_exact_size(vec2(16.0, 4.0), Sense::hover());
            ui.painter().rect_filled(r, 0.0, heat(cpu));
        }
        ui.label(format!(
            "bottom bar: CPU (the subtree's, for a box with children), full width = the whole machine, red from {HEAT_FULL:.0}%"
        ));
    });
}

/// How long, in seconds, a box takes to glide to its new place, or to fade in or out.
pub const GLIDE: f64 = 0.3;

/// What the user set on the graph, kept between frames.
pub struct View {
    /// The part of the graph in view: Fit sets it to `bounds`.
    pub scene: Rect,
    /// Fit the graph in view after a refresh that resized it.
    pub b_auto_fit: bool,
    /// Pack the layout tight at each refresh: read by the sampling thread, so
    /// compaction comes before the auto-fit check of the same refresh.
    pub compact: Arc<AtomicBool>,
}

/// Whether `new` draws a larger or smaller area than `old`.
pub fn resized(old: &Snapshot, new: &Snapshot) -> bool {
    bounds(&old.nodes, &old.rows) != bounds(&new.nodes, &new.rows)
}

/// The area the boxes take, with a margin: what Fit shows, given as is to the
/// scene. `Rect::ZERO`, the scene's own fit, draws one frame zoomed in first.
pub fn bounds(nodes: &[Node], rows: &[f32]) -> Rect {
    if nodes.is_empty() {
        return Rect::ZERO;
    }
    let all = (0..nodes.len()).fold(Rect::NOTHING, |r, i| r.union(place(nodes[i].depth, rows[i])));
    all.expand(10.0)
}

/// Where the box of a node at `depth` and `row` sits.
fn place(depth: usize, row: f32) -> Rect {
    Rect::from_min_size(pos2(depth as f32 * COL, row * ROW), NODE)
}

/// The graph of `snap`. `prev` is the snapshot before it, and `t` the time
/// since `snap` came, as a fraction of `GLIDE`: boxes glide from their places
/// in `prev`, new ones fade in, and those gone since fade out.
pub fn show(ui: &mut Ui, snap: Option<&Snapshot>, prev: Option<&Snapshot>, t: f32, view: &mut View) {
    ui.horizontal(|ui| {
        ui.heading("Agents");
        if let Some(s) = snap {
            let roots: Vec<usize> = (0..s.nodes.len()).filter(|&i| s.nodes[i].parent.is_none()).collect();
            let mut sum = Stats::default();
            for &i in &roots {
                sum += s.totals[i];
            }
            ui.label(format!(
                "{} trees, {} processes, {} subagents: CPU {:.1}%, private {}",
                roots.len(),
                sum.procs,
                s.agents.len(),
                sum.cpu,
                size(sum.private)
            ));
        }
        let fit = snap.map_or(Rect::ZERO, |s| bounds(&s.nodes, &s.rows));
        if ui.button("Fit").on_hover_text("Fit the whole graph in view").clicked() {
            view.scene = fit;
        }
        let fit_hint = "Fit the whole graph in view after each refresh that makes it larger or smaller";
        if ui.checkbox(&mut view.b_auto_fit, "Auto-fit").on_hover_text(fit_hint).changed() && view.b_auto_fit {
            view.scene = fit;
        }
        let mut b_compact = view.compact.load(Ordering::Relaxed);
        let compact_hint = "At each refresh, pack the boxes tight: no spare rows, no space kept for boxes that ended";
        if ui.checkbox(&mut b_compact, "Auto-compact").on_hover_text(compact_hint).changed() {
            view.compact.store(b_compact, Ordering::Relaxed);
        }
    });
    let Some(s) = snap else {
        ui.label("Reading…");
        return;
    };
    if s.nodes.is_empty() {
        ui.label("No Claude session or Docker VM is running.");
        return;
    }
    // ease out: quick, then settling
    let k = 1.0 - (1.0 - t.clamp(0.0, 1.0)).powi(3);
    let rect_of = |s: &Snapshot, i: usize| place(s.nodes[i].depth, s.rows[i]);
    let now = index(s);
    let before = prev.map(index).unwrap_or_default();
    // where each box is drawn, and how opaque
    let placed: Vec<(Rect, f32)> = (0..s.nodes.len())
        .map(|i| match (prev, before.get(s.keys[i].as_str())) {
            (Some(p), Some(&j)) => (Rect::from_min_size(rect_of(p, j).min.lerp(rect_of(s, i).min, k), NODE), 1.0),
            _ => (rect_of(s, i), k),
        })
        .collect();
    let gone: Vec<usize> = match prev {
        Some(p) if k < 1.0 => (0..p.nodes.len()).filter(|&j| !now.contains_key(p.keys[j].as_str())).collect(),
        _ => Vec::new(),
    };
    egui::Scene::new().zoom_range(0.1..=2.0).show(ui, &mut view.scene, |ui| {
        let edge = |ui: &Ui, from: Rect, to: Rect, alpha: f32| {
            let (a, b) = (from.right_center(), to.left_center());
            let mid = (a.x + b.x) / 2.0;
            let stroke = Stroke::new(1.5, ui.visuals().weak_text_color().gamma_multiply(alpha));
            ui.painter().line(vec![a, pos2(mid, a.y), pos2(mid, b.y), b], stroke);
        };
        if let Some(p) = prev {
            for &j in &gone {
                if let Some(pj) = p.nodes[j].parent {
                    // from where its parent is drawn now, when the parent is still there
                    let from = now.get(p.keys[pj].as_str()).map_or(rect_of(p, pj), |&i| placed[i].0);
                    edge(ui, from, rect_of(p, j), 1.0 - k);
                }
            }
        }
        for (i, n) in s.nodes.iter().enumerate() {
            if let Some(p) = n.parent {
                edge(ui, placed[p].0, placed[i].0, placed[i].1);
            }
        }
        if let Some(p) = prev {
            for &j in &gone {
                node(ui, p, j, rect_of(p, j), 1.0 - k, None);
            }
        }
        for (i, &(rect, alpha)) in placed.iter().enumerate() {
            // hover and Fit use the box's final place, not the one it glides through
            node(ui, s, i, rect, alpha, Some(rect_of(s, i)));
        }
    });
}

/// Whether every box of `a` sits where it does in `b`, and no box came or went.
pub fn same_layout(a: &Snapshot, b: &Snapshot) -> bool {
    a.keys == b.keys && a.rows == b.rows && a.nodes.iter().map(|n| n.depth).eq(b.nodes.iter().map(|n| n.depth))
}

/// Each node's index by its key.
fn index(s: &Snapshot) -> HashMap<&str, usize> {
    s.keys.iter().enumerate().map(|(i, k)| (k.as_str(), i)).collect()
}

/// What one box shows.
struct Card<'a> {
    border: Color32,
    title: String,
    line2: String,
    line3: String,
    /// When it started, and how long ago.
    line4: String,
    hover: String,
    /// CPU of the bar along the bottom, in percent of the machine.
    cpu: f32,
    ctx: Option<&'a Context>,
}

/// One box: a title and the context fill, two lines of figures, its start,
/// a CPU bar, and the details on hover over `hover_rect`; none for a box
/// already gone.
fn node(ui: &mut Ui, s: &Snapshot, i: usize, rect: Rect, alpha: f32, hover_rect: Option<Rect>) {
    let card = card(ui, s, i);
    let mut painter = ui.painter().with_clip_rect(rect);
    painter.multiply_opacity(alpha);
    painter.rect_filled(rect, RADIUS, ui.visuals().extreme_bg_color);
    // inside the border, clear of its rounded corners, 1 px above its bottom edge
    let track = rect.shrink2(vec2(RADIUS, BORDER + 1.0));
    let bar = Rect::from_min_max(
        pos2(track.left(), track.bottom() - 4.0),
        pos2(track.left() + track.width() * (card.cpu / 100.0).clamp(0.0, 1.0), track.bottom()),
    );
    painter.rect_filled(bar, 0.0, heat(card.cpu));
    painter.rect_stroke(rect, RADIUS, Stroke::new(BORDER, card.border), StrokeKind::Inside);

    let at = |row: f32| rect.min + vec2(8.0, 5.0 + row * 16.0);
    let mut title_end = rect.right();
    let mut hover = card.hover;
    if let Some(c) = card.ctx {
        let (text, color) = match c.percent() {
            Some(p) if p >= CTX_ALERT => (format!("ctx {p:.0}%"), ALERT),
            Some(p) if p >= CTX_WARN => (format!("ctx {p:.0}%"), WARN),
            Some(p) => (format!("ctx {p:.0}%"), ui.visuals().text_color()),
            None => (format!("ctx {}k", c.tokens / 1000), ui.visuals().weak_text_color()),
        };
        let drawn = painter.text(rect.right_top() + vec2(-8.0, 6.0), Align2::RIGHT_TOP, text, FontId::monospace(12.0), color);
        title_end = drawn.left() - 6.0;
        let window = c.window.map_or("an unknown window (no status line seen for this model yet)".into(), |w| w.to_string());
        hover += &format!("\nContext: {} tokens of {window}, {}", c.tokens, c.model);
    }
    let title_clip = Rect::from_min_max(rect.min, pos2(title_end, rect.bottom()));
    painter.with_clip_rect(title_clip).text(
        at(0.0),
        Align2::LEFT_TOP,
        &card.title,
        FontId::proportional(14.0),
        ui.visuals().strong_text_color(),
    );
    painter.text(at(1.0), Align2::LEFT_TOP, &card.line2, FontId::monospace(11.0), ui.visuals().text_color());
    painter.text(at(2.0), Align2::LEFT_TOP, &card.line3, FontId::monospace(11.0), ui.visuals().weak_text_color());
    painter.text(at(3.0), Align2::LEFT_TOP, &card.line4, FontId::monospace(11.0), ui.visuals().weak_text_color());
    if let Some(r) = hover_rect {
        ui.allocate_rect(r, Sense::hover()).on_hover_text(hover);
    }
}

fn card<'a>(ui: &Ui, s: &'a Snapshot, i: usize) -> Card<'a> {
    let n = &s.nodes[i];
    let t = &s.totals[i];
    let tree_line = format!("tree  {} procs  {:.1}%  {}", t.procs, t.cpu, size(t.private));
    let p = match n.item {
        Item::Agent(a) => {
            let a = &s.agents[a];
            let quiet = age(since(a.last_write));
            return Card {
                border: AGENT,
                title: format!("agent  {}", a.kind),
                line2: a.description.clone(),
                line3: format!("last write {quiet} ago, runs inside claude.exe"),
                line4: started(a.started),
                hover: format!("{}\n{}\nTranscript last written {quiet} ago", a.kind, a.description),
                cpu: 0.0,
                ctx: a.ctx.as_ref(),
            };
        }
        Item::Proc(p) => &s.procs[p],
    };
    let own = figures(&p.stats);
    let cmd = p.cmd.join(" ");
    let b_claude = p.name.eq_ignore_ascii_case("claude.exe");
    match s.sessions.get(&p.pid) {
        Some(ss) => Card {
            border: if ss.status == "idle" { IDLE } else { BUSY },
            title: format!("claude  {}", project(&ss.cwd)),
            line2: format!("{} for {}  {}", ss.status, age(since(ss.since)), ss.name),
            line3: tree_line,
            line4: started(p.start),
            hover: format!("Session {} ({})\n{}\nclaude.exe itself: {own}\n{cmd}", ss.id, ss.entrypoint, ss.cwd),
            cpu: t.cpu,
            ctx: ss.ctx.as_ref(),
        },
        None => Card {
            border: if p.name.to_ascii_lowercase().starts_with("vmmem") {
                DOCKER
            } else if b_claude && n.parent.is_none() {
                IDLE
            } else {
                ui.visuals().weak_text_color()
            },
            title: tree::label(&p.name, &p.cmd),
            // a session file is missing, or was caught mid-rewrite this second
            line2: if b_claude && n.parent.is_none() { format!("no session file  {own}") } else { own.clone() },
            line3: if n.children.is_empty() { String::new() } else { tree_line },
            line4: started(p.start),
            hover: format!("{cmd}\n{own}"),
            cpu: if n.children.is_empty() { p.stats.cpu } else { t.cpu },
            ctx: None,
        },
    }
}

/// CPU and private bytes of one process, then its I/O and GPU when busy. The
/// I/O counts disk, network and pipes alike, as Windows reports it per process.
fn figures(s: &Stats) -> String {
    let mut out = format!("{:.1}%  {}", s.cpu, size(s.private));
    if s.read + s.write > 0 {
        out += &format!("  io {}/s", size(s.read + s.write));
    }
    if s.gpu > 0.0 {
        out += &format!("  gpu {:.0}%", s.gpu);
    }
    out
}

/// The last two folders of a session's working directory, as claude-sessions.ps1 shows them.
fn project(cwd: &str) -> String {
    let parts: Vec<&str> = cwd.rsplit(['\\', '/']).filter(|p| !p.is_empty()).take(2).collect();
    parts.into_iter().rev().collect::<Vec<_>>().join("/")
}

/// Green at rest to red from `HEAT_FULL`% of the machine.
fn heat(cpu: f32) -> Color32 {
    let k = (cpu / HEAT_FULL).clamp(0.0, 1.0);
    Color32::from_rgb((80.0 + 175.0 * k) as u8, (200.0 - 120.0 * k) as u8, 80)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn nodes(depths: &[usize]) -> Vec<Node> {
        depths.iter().map(|&depth| Node { item: Item::Proc(0), parent: None, depth, children: vec![] }).collect()
    }

    #[test]
    fn bounds_change_with_the_columns_and_rows_drawn() {
        // 2 columns, 2 rows
        let old = bounds(&nodes(&[0, 1, 1]), &[0.0, 0.0, 1.0]);
        // other boxes over the same columns and rows: the same area
        assert_eq!(bounds(&nodes(&[0, 1, 0]), &[0.0, 1.0, 1.0]), old);
        // one row fewer, as after a compaction: smaller
        assert_ne!(bounds(&nodes(&[0, 1]), &[0.0, 0.0]), old);
        // one column fewer, as when the deepest process ends: smaller
        assert_ne!(bounds(&nodes(&[0, 0]), &[0.0, 1.0]), old);
        // one row more: larger
        assert_ne!(bounds(&nodes(&[0, 1, 1]), &[0.0, 0.0, 2.0]), old);
        assert_eq!(bounds(&[], &[]), Rect::ZERO);
    }
}
