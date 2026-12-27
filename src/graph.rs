//! The agent trees as a pannable, zoomable graph: one box per process or
//! subagent, laid out left to right from each Claude session; and its legend.

use std::collections::HashMap;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Mutex};

use std::f32::consts::{FRAC_PI_2, TAU};
use std::path::Path;
use std::time::{Duration, UNIX_EPOCH};

use eframe::egui::{
    self, Align2, Button, Color32, FontId, Id, Painter, Popup, PopupCloseBehavior, Pos2, Rect, Response, Sense, Shape,
    Stroke, StrokeKind, Ui, emath::TSTransform, epaint::TextShape, pos2, vec2,
};

use crate::art::{self, Animations, Illustration};
use crate::claude::{Compaction, Context, INTERRUPTED_KEEP, Status};
use crate::colors::{self, ALERT, BUSY, COMPACTING, COMPACTING_AUTO, IDLE};
use crate::sample::Snapshot;
use crate::transcript::Watch;
use crate::tree::{self, Item, Node, Stats};
use crate::{act, age, at, since, size, started, terminal};

const NODE: egui::Vec2 = vec2(300.0, 74.0);
/// The box's corner radius and border width.
const RADIUS: f32 = 6.0;
const BORDER: f32 = 1.5;
/// The height of a line of text, a session's spinner verb without an illustration included.
const LINE: f32 = 16.0;
/// The side of a session's illustration, between its text and the CPU bar, as wide as that
/// bar: clear of the border.
const ART: f32 = NODE.x - 2.0 * RADIUS;
/// The side of the badge over its top right corner, saying what Claude is at ("still thinking").
const BADGE: f32 = 0.42 * ART;
const COL: f32 = NODE.x + 50.0;
const ROW: f32 = NODE.y + 12.0;
// a box with an illustration fits in its rows, with the gap between two boxes
const _: () = assert!(tree::ART_ROWS as f32 * ROW >= ART + ROW);
const AGENT: Color32 = Color32::from_rgb(170, 120, 230);
/// A subagent interrupted mid-turn: AGENT at half strength.
const DIMMED_AGENT: Color32 = Color32::from_rgb(95, 70, 125);
const DOCKER: Color32 = Color32::from_rgb(80, 150, 230);
/// Seconds per fade in and out of a breathing border: a busy or compacting
/// session's, a running subagent's.
const BREATH: f64 = 3.0;
/// The context fill's color from each step up, in percent of the window;
/// white below the first.
const CTX_STEPS: [(f32, &str, Color32); 4] = [
    (25.0, "yellow", Color32::from_rgb(240, 230, 90)),
    (35.0, "gold", Color32::from_rgb(230, 185, 40)),
    (50.0, "orange", Color32::from_rgb(235, 130, 45)),
    (70.0, "red", ALERT),
];
/// CPU, in percent of the machine, at which the bottom bar is fully red.
const HEAT_FULL: f32 = 25.0;
/// The radius and ring width of the context fill's donut.
const DONUT: f32 = 6.0;
const RING: f32 = 2.5;

/// What the box borders, the context fill and the bottom bar mean.
pub fn legend(ui: &mut Ui) {
    let weak = ui.visuals().weak_text_color();
    for (color, text) in [
        (
            BUSY,
            "Claude session busy or awaiting a shell: the border breathes; steady while it waits on you (a permission, \
             a question)",
        ),
        (COMPACTING, "Claude session compacting its context on /compact: the border breathes"),
        (COMPACTING_AUTO, "Claude session compacting its context by itself, as mid-turn: the border breathes"),
        (IDLE, "Claude session idle, or a top-level claude.exe with no session file"),
        (AGENT, "subagent (runs inside its session's claude.exe): the border breathes"),
        (DIMMED_AGENT, "subagent interrupted mid-turn, about to leave the graph"),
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
    // two fixed rows: a wrapped one would part a figure from its donut in the narrow panel
    for row in [&[10.0, 30.0, 40.0][..], &[60.0, 85.0]] {
        ui.horizontal(|ui| {
            for &p in row {
                let color = ctx_color(p);
                ui.label(egui::RichText::new(format!("ctx {p:.0}%")).monospace().color(color));
                let (r, _) = ui.allocate_exact_size(vec2(2.0 * DONUT + RING, 2.0 * DONUT + RING), Sense::hover());
                donut(ui.painter(), r.center(), p / 100.0, color, weak);
            }
            if row.len() == 2 {
                ui.label(egui::RichText::new("ctx 199k").monospace().color(weak));
            }
        });
    }
    let steps: Vec<String> = CTX_STEPS.iter().map(|(p, name, _)| format!("{name} from {p:.0}%")).collect();
    ui.label(format!(
        "Context fill, in figures and as a donut: white below {:.0}%, {}; tokens alone while the model's window is unknown.",
        CTX_STEPS[0].0,
        steps.join(", ")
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
    /// The area Auto-fit last fitted: it fits again once the drawn area differs.
    pub fitted: Rect,
    /// Pack the layout tight at each refresh: read by the sampling thread, so
    /// compaction comes before the auto-fit check of the same refresh.
    pub compact: Arc<AtomicBool>,
    /// The animated illustrations the sessions show: read by the sampling thread,
    /// as the layout makes room for them.
    pub animations: Arc<Mutex<Animations>>,
    /// The box whose right-click menu is open.
    pub menu: Option<Menu>,
    /// The transcripts followed in their panel.
    pub follow: Vec<Watch>,
    /// The transcripts panel at the right, between Trees and the side panel, not at the bottom.
    pub b_transcripts_right: bool,
    /// The list of roots beside the graph, in its order: each root's key and
    /// its last label.
    pub roots: Vec<(String, String)>,
}

/// The box whose right-click menu is open, from the graph or the list of roots.
/// It stays where it was, and once what it stands for has ended, it is drawn
/// from the last snapshot that had it.
pub struct Menu {
    key: String,
    /// The popup's id: the graph's box and the root's item each have their own.
    popup: Id,
    /// Where its box stays in the graph.
    rect: Rect,
    last: Arc<Snapshot>,
    /// Its index in `last`.
    at: usize,
    b_alive: bool,
    /// Send /compact was clicked once: the next click types it.
    b_compact_confirm: bool,
    close: CloseStep,
    /// Why the last action failed.
    error: Option<String>,
}

impl Menu {
    fn new(popup: Id, arc: &Arc<Snapshot>, i: usize, rect: Rect) -> Self {
        Menu {
            key: arc.nodes[i].key.clone(),
            popup,
            rect,
            last: arc.clone(),
            at: i,
            b_alive: true,
            b_compact_confirm: false,
            close: CloseStep::Ask,
            error: None,
        }
    }
}

/// Drops the menu once closed; while open, follows its box into `arc`, or
/// marks it ended.
fn sync_menu(ctx: &egui::Context, arc: &Arc<Snapshot>, now: &HashMap<&str, usize>, menu: &mut Option<Menu>) {
    if menu.as_ref().is_some_and(|m| !Popup::is_id_open(ctx, m.popup)) {
        *menu = None;
    }
    if let Some(m) = menu {
        m.b_alive = match now.get(m.key.as_str()) {
            Some(&i) => {
                (m.last, m.at) = (arc.clone(), i);
                true
            }
            None => false,
        };
    }
}

#[derive(PartialEq)]
enum CloseStep {
    Ask,
    Confirm,
    Sent,
}

/// The area the boxes take, with a margin: what Fit shows, given as is to the
/// scene. `Rect::ZERO`, the scene's own fit, draws one frame zoomed in first.
pub fn bounds(nodes: &[Node]) -> Rect {
    if nodes.is_empty() {
        return Rect::ZERO;
    }
    let all = nodes.iter().fold(Rect::NOTHING, |r, n| r.union(place(n)));
    all.expand(10.0)
}

/// Where the box of node `n` sits, taller with an illustration or a verb.
fn place(n: &Node) -> Rect {
    let more = match n {
        n if n.art.is_some() => ART,
        n if n.b_verb => LINE,
        _ => 0.0,
    };
    Rect::from_min_size(pos2(n.depth as f32 * COL, n.row * ROW), NODE + vec2(0.0, more))
}

/// The graph of `snap`. `prev` is the snapshot before it, and `t` the time
/// since `snap` came, as a fraction of `GLIDE`: boxes glide from their places
/// in `prev`, new ones fade in, and those gone since fade out.
pub fn show(ui: &mut Ui, arc: Option<&Arc<Snapshot>>, prev: Option<&Snapshot>, t: f32, view: &mut View) {
    let snap = arc.map(|a| a.as_ref());
    // none with no box: the scene would fit its empty content, zoomed in on the origin
    let fit = snap.filter(|s| !s.nodes.is_empty()).map(|s| bounds(&s.nodes));
    // wrapped: a narrow graph, beside the transcripts at the right, would clip its last items
    ui.horizontal_wrapped(|ui| {
        ui.heading("Agents");
        if let Some(s) = snap {
            let roots: Vec<usize> = (0..s.nodes.len()).filter(|&i| s.nodes[i].parent.is_none()).collect();
            let mut sum = Stats::default();
            for &i in &roots {
                sum += s.nodes[i].total;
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
        if ui.add_enabled(fit.is_some(), Button::new("Fit")).on_hover_text("Fit the whole graph in view").clicked()
            && let Some(f) = fit
        {
            view.scene = f;
        }
        let fit_hint = "Fit the whole graph in view after each refresh that makes it larger or smaller";
        if ui.toggle_value(&mut view.b_auto_fit, "Auto-fit").on_hover_text(fit_hint).changed()
            && view.b_auto_fit
            && let Some(f) = fit
        {
            view.scene = f;
            view.fitted = f;
        }
        let mut b_compact = view.compact.load(Ordering::Relaxed);
        let compact_hint = "At each refresh, pack the boxes tight: no spare rows, no space kept for boxes that ended";
        if ui.toggle_value(&mut b_compact, "Auto-compact").on_hover_text(compact_hint).changed() {
            view.compact.store(b_compact, Ordering::Relaxed);
        }
        ui.label("Animations");
        let mut animations = view.animations.lock().unwrap_or_else(|e| e.into_inner());
        egui::ComboBox::from_id_salt("animations")
            .selected_text(animations.name())
            .show_ui(ui, |ui| {
                for a in Animations::ALL {
                    ui.selectable_value(&mut *animations, a, a.name());
                }
            })
            .response
            .on_hover_text(
                "From the next refresh, what each session's box shows: the illustration of its spinner's verb while \
                 busy, that of its activity, the tool it uses, a result, a wait on you or a shell, or idle, or in \
                 full, the activity done by its last verb's character",
            );
        drop(animations);
        ui.label("Transcripts");
        egui::ComboBox::from_id_salt("transcripts_layout")
            .selected_text(if view.b_transcripts_right { "Right" } else { "Bottom" })
            .show_ui(ui, |ui| {
                ui.selectable_value(&mut view.b_transcripts_right, false, "Bottom");
                ui.selectable_value(&mut view.b_transcripts_right, true, "Right");
            })
            .response
            .on_hover_text(
                "Where the followed transcripts show: under the graph and Trees, or between Trees and the side panel",
            );
    });
    let Some(arc) = arc else {
        ui.label("Reading…");
        return;
    };
    let s: &Snapshot = arc;
    // the empty scene below still takes a right-click, for a new session
    if s.nodes.is_empty() {
        ui.label("No Claude session or Docker VM is running.");
    }
    let now = index(s);
    // a menu closed lets its box go back to its place
    sync_menu(ui.ctx(), arc, &now, &mut view.menu);
    // not while a menu is open: its box stays where it is on screen
    if view.b_auto_fit
        && view.menu.is_none()
        && let Some(f) = fit
        && f != view.fitted
    {
        view.scene = f;
        view.fitted = f;
    }
    // ease out: quick, then settling
    let k = 1.0 - (1.0 - t.clamp(0.0, 1.0)).powi(3);
    let rect_of = |s: &Snapshot, i: usize| place(&s.nodes[i]);
    let before = prev.map(index).unwrap_or_default();
    // the box of an open menu, alive: its index and where it stays
    let pinned = view
        .menu
        .as_ref()
        .filter(|m| m.b_alive)
        .map(|m| (m.at, Rect::from_min_size(m.rect.min, rect_of(s, m.at).size())));
    // where each box is drawn, and how opaque
    let placed: Vec<(Rect, f32)> = (0..s.nodes.len())
        .map(|i| match (pinned, prev, before.get(s.nodes[i].key.as_str())) {
            (Some((at, rect)), ..) if at == i => (rect, 1.0),
            (_, Some(p), Some(&j)) => (rect_of(p, j).lerp_towards(&rect_of(s, i), k), 1.0),
            _ => (rect_of(s, i), k),
        })
        .collect();
    let menu_key = view.menu.as_ref().map(|m| m.key.as_str());
    let gone: Vec<usize> = match prev {
        Some(p) if k < 1.0 => (0..p.nodes.len())
            .filter(|&j| !now.contains_key(p.nodes[j].key.as_str()) && menu_key != Some(p.nodes[j].key.as_str()))
            .collect(),
        _ => Vec::new(),
    };
    let View { scene, menu, follow, .. } = view;
    let back = egui::Scene::new().zoom_range(0.1..=2.0).show(ui, scene, |ui| {
        let edge = |ui: &Ui, from: Rect, to: Rect, alpha: f32| {
            // level with the text, whatever a box shows under it
            let y = NODE.y / 2.0;
            let (a, b) = (from.right_top() + vec2(0.0, y), to.left_top() + vec2(0.0, y));
            let mid = (a.x + b.x) / 2.0;
            let stroke = Stroke::new(1.5, ui.visuals().weak_text_color().gamma_multiply(alpha));
            ui.painter().line(vec![a, pos2(mid, a.y), pos2(mid, b.y), b], stroke);
        };
        if let Some(p) = prev {
            for &j in &gone {
                if let Some(pj) = p.nodes[j].parent {
                    // from where its parent is drawn now, when the parent is still there
                    let from = now.get(p.nodes[pj].key.as_str()).map_or(rect_of(p, pj), |&i| placed[i].0);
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
                node(ui, p, j, rect_of(p, j), 1.0 - k, false);
            }
        }
        // the tree of the transcript whose prompt has the focus, under its boxes
        let focused = follow.iter().find(|w| w.b_focused).and_then(|w| (0..s.nodes.len()).find(|&i| w.is_box(s, i)));
        if let Some(mut root) = focused {
            while let Some(p) = s.nodes[root].parent {
                root = p;
            }
            let stroke = Stroke::new(2.0, ui.visuals().selection.stroke.color);
            // inside the margin: a view fitted on the tree clips what lies past it
            ui.painter().rect_stroke(tree_rect(&s.nodes, root), 8.0, stroke, StrokeKind::Inside);
        }
        for (i, &(rect, alpha)) in placed.iter().enumerate() {
            let hover = node(ui, s, i, rect, alpha, false);
            // hover and the menu use the box's final place, not the one it glides through
            let at = pinned.filter(|p| p.0 == i).map_or(rect_of(s, i), |p| p.1);
            let resp = ui.interact(at, node_id(&s.nodes[i].key), Sense::click()).on_hover_text(hover);
            let popup = node_id(&s.nodes[i].key).with("menu");
            if resp.secondary_clicked() {
                *menu = Some(Menu::new(popup, arc, i, at));
            }
            // its cell's prompt takes the focus, the cell opened first when there is none
            if resp.clicked() {
                if let Some(w) = follow.iter_mut().find(|w| w.is_box(s, i)) {
                    w.b_focus = true;
                } else if let Some((path, name)) = target(s, i, true).follow {
                    let mut w = Watch::new(name, path.to_path_buf());
                    w.b_focus = true;
                    follow.push(w);
                }
                // the prompt is drawn, and focused, at the next frame
                ui.ctx().request_repaint();
            }
            context_menu(&resp, popup, s, i, true, menu, follow);
        }
        // the box of an open menu that has ended: where it was, as it last was
        if let Some((last, i, rect)) = menu.as_ref().filter(|m| !m.b_alive).map(|m| (m.last.clone(), m.at, m.rect)) {
            // without its illustration or verb
            let rect = Rect::from_min_size(rect.min, NODE);
            let hover = node(ui, &last, i, rect, 1.0, true);
            let resp = ui.interact(rect, node_id(&last.nodes[i].key), Sense::click()).on_hover_text(hover);
            let popup = node_id(&last.nodes[i].key).with("menu");
            // a right-click here takes over its menu opened from the list of roots
            if resp.secondary_clicked()
                && let Some(m) = menu.as_mut()
            {
                m.popup = popup;
            }
            context_menu(&resp, popup, &last, i, false, menu, follow);
        }
    });
    // a right-click on the graph's empty space: the boxes take their own
    // a fixed id: the scene's own moves as the "No Claude session" line comes or goes, closing the menu
    Popup::context_menu(&back.response).id(Id::unique("graph background menu")).show(|ui| {
        if ui
            .button("New Claude session")
            .on_hover_text("Pick its folder in a new cell of the transcripts panel")
            .clicked()
        {
            follow.push(Watch::launcher());
            ui.close();
        }
    });
}

/// The trees' roots in a column, for the panel beside the graph. A click fits
/// the graph on that tree and turns Auto-fit and Auto-compact off; a
/// right-click opens its box's menu. New roots come last, and none leaves
/// while a menu is open: an ended one turns black, so no item moves under the pointer.
pub fn roots(ui: &mut Ui, arc: Option<&Arc<Snapshot>>, view: &mut View) {
    ui.heading("Trees");
    // the panel keeps the width its content took on the first frame, before any sample
    ui.set_min_width(ui.available_width());
    let Some(arc) = arc else {
        return;
    };
    let s: &Snapshot = arc;
    let now = index(s);
    sync_menu(ui.ctx(), arc, &now, &mut view.menu);
    if view.menu.is_none() {
        view.roots.retain(|(k, _)| now.contains_key(k.as_str()));
    }
    for (i, n) in s.nodes.iter().enumerate() {
        if n.parent.is_none() && !view.roots.iter().any(|(k, _)| k == &s.nodes[i].key) {
            view.roots.push((s.nodes[i].key.clone(), String::new()));
        }
    }
    let View { scene, b_auto_fit, compact, menu, follow, roots, .. } = view;
    let item = |text: &str, border: Color32| Button::new(text).stroke(Stroke::new(BORDER, border)).truncate();
    // full width, text on the left, as a menu's items
    let column = egui::Layout::top_down_justified(egui::Align::LEFT);
    egui::ScrollArea::vertical().show(ui, |ui| {
        ui.with_layout(column, |ui| {
            // egui offsets each button state's own border width to keep its size, not
            // that of the border drawn here: none for all, or a hovered item resizes
            let w = &mut ui.visuals_mut().widgets;
            for state in [&mut w.noninteractive, &mut w.inactive, &mut w.hovered, &mut w.active, &mut w.open] {
                state.bg_stroke.width = 0.0;
            }
            for (key, label) in roots.iter_mut() {
                let popup = node_id(key).with("root menu");
                let Some(&i) = now.get(key.as_str()) else {
                    let resp = ui.add(item(label, Color32::BLACK));
                    let resp = resp.on_hover_text(format!("Ended: {label}"));
                    if let Some(m) = menu.as_mut().filter(|m| &m.key == key) {
                        // a right-click here takes over its menu opened from the graph
                        if resp.secondary_clicked() {
                            m.popup = popup;
                        }
                        if m.popup == popup {
                            let (last, at) = (m.last.clone(), m.at);
                            context_menu(&resp, popup, &last, at, false, menu, follow);
                        }
                    }
                    continue;
                };
                let c = card(ui, s, i);
                let name = match s.nodes[i].item {
                    Item::Proc(p) => s.sessions.get(&s.procs[p].pid).map(|ss| ss.name.as_str()),
                    Item::Agent(_) => None,
                };
                // one line, truncated: a new label moves nothing
                *label = name.map_or(c.title.clone(), |n| format!("{}  {n}", c.title));
                let resp = ui.add(item(label, c.border));
                let resp = resp.on_hover_text(format!("{}\n\nClick: fit the graph on this tree", c.hover));
                if resp.clicked() {
                    *scene = tree_rect(&s.nodes, i);
                    *b_auto_fit = false;
                    compact.store(false, Ordering::Relaxed);
                }
                if resp.secondary_clicked() {
                    *menu = Some(Menu::new(popup, arc, i, place(&s.nodes[i])));
                }
                context_menu(&resp, popup, s, i, true, menu, follow);
            }
        })
    });
}

/// The area of the tree under root `root`, with Fit's margin.
fn tree_rect(nodes: &[Node], root: usize) -> Rect {
    let mut all = Rect::NOTHING;
    let mut todo = vec![root];
    while let Some(i) = todo.pop() {
        all = all.union(place(&nodes[i]));
        todo.extend(&nodes[i].children);
    }
    all.expand(10.0)
}

/// The id of the box of `key`, the same wherever it is drawn.
fn node_id(key: &str) -> Id {
    Id::unique(("node", key))
}

/// The right-click menu of box `i` of `s`, while `popup` is open. `b_alive`:
/// what it stands for still runs; once ended, what no longer applies is grayed out.
fn context_menu(
    resp: &Response,
    popup: Id,
    s: &Snapshot,
    i: usize,
    b_alive: bool,
    menu: &mut Option<Menu>,
    follow: &mut Vec<Watch>,
) {
    let shown = Popup::context_menu(resp).id(popup).close_behavior(PopupCloseBehavior::CloseOnClickOutside);
    shown.show(|ui| {
        // opened this frame by a click on another box, before that box's menu state
        let Some(m) = menu.as_mut().filter(|m| m.popup == popup) else {
            return;
        };
        let title = card(ui, s, i).title;
        let t = target(s, i, b_alive);
        if ui.add_enabled(t.open.is_some(), Button::new(t.open_label)).clicked()
            && let Some(open) = t.open
        {
            match open() {
                Ok(()) => ui.close(),
                Err(e) => m.error = Some(e),
            }
        }
        let b_followed = t.follow.as_ref().is_some_and(|(path, _)| follow.iter().any(|w| &w.path == path));
        let label = if b_followed { "Following its transcript" } else { "Follow transcript" };
        if ui.add_enabled(t.follow.is_some() && !b_followed, Button::new(label)).clicked()
            && let Some((path, name)) = t.follow
        {
            follow.push(Watch::new(name, path.to_path_buf()));
            ui.close();
        }
        let label =
            if m.b_compact_confirm { format!("Confirm: send /compact to {}", t.name) } else { "Send /compact".into() };
        let compact = ui.add_enabled(t.compact.is_ok(), Button::new(label));
        let compact = match t.compact {
            Err(why) => compact.on_disabled_hover_text(why),
            Ok(_) => compact,
        };
        if compact.clicked()
            && let Ok((pid, start)) = t.compact
        {
            if !m.b_compact_confirm {
                m.b_compact_confirm = true;
            } else {
                match terminal::send(pid, start, "/compact") {
                    Ok(()) => ui.close(),
                    Err(e) => m.error = Some(e),
                }
                m.b_compact_confirm = false;
            }
        }
        ui.separator();
        for (label, text) in
            [("Copy title", Some(title)), ("Copy name", Some(t.name)), ("Copy pid", t.pid.map(|p| p.to_string()))]
        {
            if ui.add_enabled(text.is_some(), Button::new(label)).clicked() {
                ui.ctx().copy_text(text.unwrap_or_default());
                ui.close();
            }
        }
        ui.separator();
        let label = match m.close {
            CloseStep::Ask => "Close".to_string(),
            CloseStep::Confirm => format!("Confirm: close {} process{}", t.procs, if t.procs == 1 { "" } else { "es" }),
            CloseStep::Sent => "Closing…".to_string(),
        };
        let b_closable = b_alive && m.close != CloseStep::Sent && t.close.is_some();
        if ui.add_enabled(b_closable, Button::new(label)).clicked() {
            m.close = match (&m.close, t.close) {
                (CloseStep::Confirm, Some((pid, start))) => match act::close_tree(pid, start) {
                    // the menu stays open: its box turns black once the next sample misses it
                    Ok(()) => CloseStep::Sent,
                    Err(e) => {
                        m.error = Some(e);
                        CloseStep::Ask
                    }
                },
                _ => CloseStep::Confirm,
            };
        }
        if let Some(e) = &m.error {
            ui.colored_label(ALERT, e);
        }
    });
}

/// A menu action, run on click.
type Action<'a> = Box<dyn FnOnce() -> Result<(), String> + 'a>;

/// What the menu of box `i` can act on.
struct Target<'a> {
    open_label: &'static str,
    /// What Open does; none when nothing can be opened.
    open: Option<Action<'a>>,
    name: String,
    /// None for a subagent, which has no process of its own, and once ended.
    pid: Option<u32>,
    /// The PID and start of the process Close ends with its subtree; none for
    /// a subagent or the Docker VM.
    close: Option<(u32, u64)>,
    procs: u32,
    /// The transcript to follow, and the title of its cell; none for a process.
    follow: Option<(&'a Path, String)>,
    /// The PID and start of the session's process to type /compact into, or
    /// why it cannot be.
    compact: Result<(u32, u64), &'static str>,
}

fn target(s: &Snapshot, i: usize, b_alive: bool) -> Target<'_> {
    let procs = s.nodes[i].total.procs;
    match s.nodes[i].item {
        Item::Agent(a) => {
            let a = &s.agents[a];
            Target {
                open_label: "Open transcript",
                open: a.path.exists().then(|| Box::new(|| act::open_file(&a.path)) as Action<'_>),
                name: a.kind.clone(),
                pid: None,
                close: None,
                procs,
                follow: Some((&a.path, format!("agent {}  {}", a.kind, a.description))),
                compact: Err("a subagent shares its session's context: /compact its session"),
            }
        }
        Item::Proc(p) => {
            let p = &s.procs[p];
            let (open_label, open): (_, Option<Action<'_>>) = match s.sessions.get(&p.pid) {
                Some(ss) if b_alive => ("Open", Some(Box::new(|| act::open_session(&s.procs, p.pid, &ss.cwd)))),
                Some(ss) => ("Resume", Some(Box::new(|| act::resume(&ss.id, &ss.cwd)))),
                None => {
                    ("Open file location", p.exe.as_deref().map(|e| Box::new(|| act::show_in_folder(e)) as Action<'_>))
                }
            };
            let b_vm = p.name.to_ascii_lowercase().starts_with("vmmem");
            Target {
                open_label,
                open,
                name: s.sessions.get(&p.pid).map_or(p.name.clone(), |ss| ss.name.clone()),
                pid: b_alive.then_some(p.pid),
                // `wsl --shutdown` ends the Docker VM, not a kill
                close: (!b_vm).then_some((p.pid, p.start)),
                procs,
                follow: s.sessions.get(&p.pid).and_then(|ss| {
                    Some((ss.transcript.as_deref()?, format!("claude {}  {}", project(&ss.cwd), ss.name)))
                }),
                compact: match s.sessions.get(&p.pid) {
                    None => Err("only a Claude session can be compacted"),
                    Some(_) if !b_alive => Err("the session has ended"),
                    Some(ss) => ss.takes_typing().map(|()| (p.pid, p.start)),
                },
            }
        }
    }
}

/// Whether every box of `a` sits where it does in `b`, and no box came or went.
pub fn same_layout(a: &Snapshot, b: &Snapshot) -> bool {
    fn shape(n: &Node) -> (&str, f32, usize, bool, bool) {
        (&n.key, n.row, n.depth, n.art.is_some(), n.b_verb)
    }
    a.nodes.iter().map(shape).eq(b.nodes.iter().map(shape))
}

/// Each node's index by its key.
fn index(s: &Snapshot) -> HashMap<&str, usize> {
    s.nodes.iter().enumerate().map(|(i, n)| (n.key.as_str(), i)).collect()
}

/// What one box shows.
struct Card<'a> {
    border: Color32,
    title: String,
    line2: String,
    line3: String,
    /// When it started, and how long ago.
    line4: String,
    /// What its spinner says, when no illustration shows it.
    line5: String,
    hover: String,
    /// CPU of the bar along the bottom, in percent of the machine.
    cpu: f32,
    ctx: Option<&'a Context>,
    art: Option<Illustration>,
    /// What its spinner says Claude is at beside the verb, a badge over its illustration.
    state: Option<&'static str>,
}

/// One box: a title and the context fill, two lines of figures, its start
/// and a CPU bar; it returns the details shown on hover. `b_ended`: what it
/// stands for has ended, said in a black border and its status line.
fn node(ui: &mut Ui, s: &Snapshot, i: usize, rect: Rect, alpha: f32, b_ended: bool) -> String {
    let mut card = card(ui, s, i);
    if b_ended {
        card.border = Color32::BLACK;
        card.line2 = "ended".into();
        // its last figures, no longer true
        card.line3 = String::new();
        card.cpu = 0.0;
        card.art = None;
        card.line5 = String::new();
        card.hover = format!("Ended.\n{}", card.hover);
    }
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

    let at = |row: f32| rect.min + vec2(8.0, 5.0 + row * LINE);
    let zoom = ui.ctx().layer_transform_to_global(ui.layer_id()).map_or(1.0, |t| t.scaling);
    if let Some(scene) = card.art {
        // down to the CPU bar, whose place it leaves free
        let square = Rect::from_min_size(rect.min + vec2(RADIUS, NODE.y - BORDER - 5.0), egui::Vec2::splat(ART));
        // drawn at its size on screen, in quarter steps as `sharp_text`
        let z = (zoom * 4.0).ceil() / 4.0;
        let badge = card.state.and_then(|state| art::illustration(&format!("state-{state}")));
        let corner = Rect::from_min_size(square.right_top() - vec2(BADGE, 0.0), egui::Vec2::splat(BADGE));
        for (illustration, at) in [(scene, square)].into_iter().chain(badge.map(|b| (b, corner))) {
            let px = (at.width() * z * ui.ctx().pixels_per_point()).round() as u32;
            if ui.is_rect_visible(at)
                && let Some(texture) = art::texture(ui.ctx(), illustration, px)
            {
                painter.image(texture, at, Rect::from_min_max(Pos2::ZERO, pos2(1.0, 1.0)), Color32::WHITE);
            }
        }
    }
    let mut title_end = rect.right();
    let mut hover = card.hover;
    if let Some(c) = card.ctx {
        let (fill, color) = match c.percent() {
            // colored by the figure shown: 24.6% reads 25%, so yellow
            Some(p) => (format!("ctx {:.0}%", p.round()), ctx_color(p.round())),
            None => (format!("ctx {}k", c.tokens / 1000), ui.visuals().weak_text_color()),
        };
        let mut right = rect.right() - 8.0;
        if let Some(p) = c.percent() {
            // right after the figure, centered on its line
            donut(&painter, pos2(right - DONUT, rect.top() + 13.0), p / 100.0, color, ui.visuals().weak_text_color());
            right -= 2.0 * DONUT + 5.0;
        }
        let ctx_at = pos2(right, rect.top() + 6.0);
        let drawn = sharp_text(&painter, zoom, ctx_at, Align2::RIGHT_TOP, &fill, FontId::monospace(12.0), color);
        title_end = drawn.left() - 6.0;
        let window =
            c.window.map_or("an unknown window (no status line seen for this model yet)".into(), |w| w.to_string());
        hover += &format!("\nContext: {} tokens of {window}, {}", c.tokens, c.model);
    }
    let title_clip = Rect::from_min_max(rect.min, pos2(title_end, rect.bottom()));
    let title_font = FontId::proportional(14.0);
    let strong = ui.visuals().strong_text_color();
    sharp_text(&painter.with_clip_rect(title_clip), zoom, at(0.0), Align2::LEFT_TOP, &card.title, title_font, strong);
    let (normal, weak) = (ui.visuals().text_color(), ui.visuals().weak_text_color());
    let lines =
        [(1.0, &card.line2, normal), (2.0, &card.line3, weak), (3.0, &card.line4, weak), (4.0, &card.line5, normal)];
    for (row, line, color) in lines {
        sharp_text(&painter, zoom, at(row), Align2::LEFT_TOP, line, FontId::monospace(11.0), color);
    }
    hover
}

/// `Painter::text` in the scene, laid out at its size on screen when `zoom`
/// is past 100%: the scene zooms by scaling finished meshes, which would
/// stretch glyphs drawn for 100% into a blur (egui #4813).
fn sharp_text(
    painter: &Painter,
    zoom: f32,
    pos: Pos2,
    anchor: Align2,
    text: &str,
    font: FontId,
    color: Color32,
) -> Rect {
    if zoom <= 1.0 {
        return painter.text(pos, anchor, text, font, color);
    }
    // in quarter steps, never below the size shown: each size fills the font atlas with glyphs of its own
    let z = (zoom * 4.0).ceil() / 4.0;
    let galley = painter.layout_no_wrap(text.to_owned(), FontId::new(font.size * z, font.family), color);
    let rect = anchor.anchor_size(pos, galley.size() / z);
    let mut shape = TextShape::new(Pos2::ZERO, galley, color);
    // back to scene size here; the scene's own scaling brings it to z times that, as laid out
    shape.transform(TSTransform::from_scaling(1.0 / z));
    shape.pos = rect.min;
    painter.add(shape);
    rect
}

/// `color`, fading in and out once per `BREATH` seconds; it repaints while
/// a box breathes.
fn breathing(ui: &Ui, color: Color32) -> Color32 {
    ui.ctx().request_repaint_after(Duration::from_secs_f32(1.0 / art::FPS));
    let phase = (ui.input(|i| i.time) % BREATH / BREATH) as f32 * TAU;
    color.gamma_multiply(0.6 + 0.4 * phase.sin())
}

/// The color of a context fill of `percent`, by `CTX_STEPS`; the side panel's
/// gauges and curves take it too.
pub fn ctx_color(percent: f32) -> Color32 {
    CTX_STEPS.iter().rev().find(|s| percent >= s.0).map_or(Color32::WHITE, |s| s.2)
}

/// A ring at `center`, filled clockwise from the top by `frac` in `color`
/// over a faint track.
fn donut(painter: &Painter, center: Pos2, frac: f32, color: Color32, track: Color32) {
    painter.circle_stroke(center, DONUT, Stroke::new(RING, track.gamma_multiply(0.35)));
    let frac = frac.clamp(0.0, 1.0);
    let steps = (frac * 48.0).ceil() as usize;
    if steps > 0 {
        let points = (0..=steps)
            .map(|k| {
                let a = TAU * frac * k as f32 / steps as f32 - FRAC_PI_2;
                center + DONUT * vec2(a.cos(), a.sin())
            })
            .collect();
        painter.add(Shape::line(points, Stroke::new(RING, color)));
    }
}

fn card<'a>(ui: &Ui, s: &'a Snapshot, i: usize) -> Card<'a> {
    let n = &s.nodes[i];
    let t = &s.nodes[i].total;
    let tree_line = format!("tree  {} procs  {:.1}%  {}", t.procs, t.cpu, size(t.private));
    let p = match n.item {
        Item::Agent(a) => {
            let a = &s.agents[a];
            let quiet = age(since(a.last_write));
            let (border, line3, state) = if a.b_interrupted {
                let secs = a.last_write.duration_since(UNIX_EPOCH).map_or(0, |d| d.as_secs());
                let keep = age(INTERRUPTED_KEEP);
                (
                    DIMMED_AGENT,
                    at("interrupted", secs),
                    format!("Interrupted mid-turn: it leaves the graph {keep} after."),
                )
            } else {
                let line3 = format!("last write {quiet} ago, runs inside claude.exe");
                (breathing(ui, AGENT), line3, format!("Transcript last written {quiet} ago"))
            };
            return Card {
                border,
                title: format!("agent  {}", a.kind),
                line2: a.description.clone(),
                line3,
                line4: started(a.started),
                line5: String::new(),
                hover: format!("{}\n{}\n{state}", a.kind, a.description),
                cpu: 0.0,
                ctx: a.ctx.as_ref(),
                art: None,
                state: None,
            };
        }
        Item::Proc(p) => &s.procs[p],
    };
    let own = figures(&p.stats);
    let cmd = p.cmd.join(" ");
    let b_claude = p.name.eq_ignore_ascii_case("claude.exe");
    match s.sessions.get(&p.pid) {
        Some(ss) => Card {
            border: match (&ss.status, colors::status(&ss.status)) {
                (Status::Busy | Status::Shell | Status::Compacting(_), color) => breathing(ui, color),
                // steady: idle, waiting on the user, or unknown
                (_, color) => color,
            },
            title: format!("claude  {}", project(&ss.cwd)),
            line2: format!(
                "{}{} for {}  {}",
                ss.status,
                // mid-turn, `since` is the turn's: when the compaction began is not known
                if ss.status == Status::Compacting(Compaction::Auto) { ", busy" } else { "" },
                age(since(ss.since)),
                ss.name
            ),
            line3: tree_line,
            line4: started(p.start),
            line5: ss.spinner_text().filter(|_| n.b_verb).unwrap_or_default(),
            hover: format!(
                "Session {} ({})\n{}\nclaude.exe itself: {own}\n{cmd}{}{}",
                ss.id,
                ss.entrypoint,
                ss.cwd,
                match ss.status {
                    Status::Compacting(Compaction::Manual) => "\nCompacting on /compact",
                    Status::Compacting(Compaction::Auto) => "\nCompacting by itself",
                    _ => "",
                },
                ss.spinner_text().map_or(String::new(), |t| format!("\nSpinner: {t}")),
            ),
            cpu: t.cpu,
            ctx: ss.ctx.as_ref(),
            art: n.art,
            // an activity says it itself, where the badge would hide it
            state: ss.state.filter(|_| n.art.is_none_or(|i| i.act.is_none() && !i.stem.starts_with("activity-"))),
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
            line5: String::new(),
            hover: format!("{cmd}\n{own}"),
            cpu: if n.children.is_empty() { p.stats.cpu } else { t.cpu },
            ctx: None,
            art: None,
            state: None,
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

    /// Nodes of these depths and rows.
    fn nodes(at: &[(usize, f32)]) -> Vec<Node> {
        at.iter()
            .map(|&(depth, row)| Node {
                item: Item::Proc(0),
                key: String::new(),
                parent: None,
                depth,
                children: vec![],
                total: Stats::default(),
                row,
                art: None,
                b_verb: false,
            })
            .collect()
    }

    #[test]
    fn ctx_color_steps_start_at_each_bound() {
        let [yellow, gold, orange, red] = CTX_STEPS.map(|s| s.2);
        let cases = [(0.0, Color32::WHITE), (24.0, Color32::WHITE), (25.0, yellow), (34.0, yellow), (35.0, gold)];
        let more = [(49.0, gold), (50.0, orange), (69.0, orange), (70.0, red), (100.0, red)];
        for (p, color) in cases.into_iter().chain(more) {
            assert_eq!(ctx_color(p), color, "at {p}%");
        }
    }

    #[test]
    fn bounds_change_with_the_columns_and_rows_drawn() {
        // 2 columns, 2 rows
        let old = bounds(&nodes(&[(0, 0.0), (1, 0.0), (1, 1.0)]));
        // other boxes over the same columns and rows: the same area
        assert_eq!(bounds(&nodes(&[(0, 0.0), (1, 1.0), (0, 1.0)])), old);
        // one row fewer, as after a compaction: smaller
        assert_ne!(bounds(&nodes(&[(0, 0.0), (1, 0.0)])), old);
        // one column fewer, as when the deepest process ends: smaller
        assert_ne!(bounds(&nodes(&[(0, 0.0), (0, 1.0)])), old);
        // one row more: larger
        assert_ne!(bounds(&nodes(&[(0, 0.0), (1, 0.0), (1, 2.0)])), old);
        assert_eq!(bounds(&[]), Rect::ZERO);
    }

    #[test]
    fn sharp_text_takes_the_same_place_in_the_scene_at_any_zoom() {
        let ctx = egui::Context::default();
        let mut rects = Vec::new();
        let mut out = ctx.run_ui(egui::RawInput::default(), |ui| {
            let painter = ui.painter();
            for zoom in [1.0, 1.3, 2.0] {
                let font = FontId::monospace(11.0);
                rects.push(sharp_text(
                    painter,
                    zoom,
                    pos2(100.0, 10.0),
                    Align2::RIGHT_TOP,
                    "ctx 42%",
                    font,
                    Color32::WHITE,
                ));
            }
        });
        // no renderer takes the font atlas it drew: dropping it unhandled panics
        out.textures_delta.clear();
        let near = |a: Rect, b: Rect| (a.min - b.min).length() < 1.0 && (a.max - b.max).length() < 1.0;
        // laid out at 1.5 and 2 times the size, then scaled back: within a pixel of 100%
        for r in &rects[1..] {
            assert!(near(*r, rects[0]), "{r:?}");
        }
        assert_eq!(rects[0].max.x, 100.0);
        // and drawn there: the glyphs land where those of 100% do (no layer transform in this test)
        let drawn: Vec<Rect> = out
            .shapes
            .iter()
            .filter_map(|c| match &c.shape {
                Shape::Text(t) => Some(t.visual_bounding_rect()),
                _ => None,
            })
            .collect();
        assert_eq!(drawn.len(), 3);
        for d in &drawn[1..] {
            assert!(near(*d, drawn[0]), "drawn {d:?}, at 100% {:?}", drawn[0]);
        }
    }

    #[test]
    fn a_tree_rect_covers_its_root_and_descendants_only() {
        // tree 0: 0 -> 1 -> 2, and 0 -> 3; tree 4 alone, on the rows below
        let mut n = nodes(&[(0, 0.0), (1, 0.0), (2, 0.0), (1, 1.0), (0, 2.0)]);
        (n[0].children, n[1].children) = (vec![1, 3], vec![2]);
        let tree = tree_rect(&n, 0);
        assert_eq!(tree, place(&n[0]).union(place(&n[2])).union(place(&n[3])).expand(10.0));
        assert!(!tree.intersects(place(&n[4])));
        assert_eq!(tree_rect(&n, 4), place(&n[4]).expand(10.0));
    }
}
