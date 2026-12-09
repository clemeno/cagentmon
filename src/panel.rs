//! The side panel: the Claude plan's quotas, then CPU, RAM, commit charge,
//! disks and GPUs, each used over available, with two minutes of history;
//! last, the graph's legend.

use std::time::SystemTime;

use eframe::egui::{self, Color32, Sense, Stroke, Ui, pos2, vec2};

use crate::graph;
use crate::sample::{HISTORY, INTERVAL, Point, Snapshot};
use crate::{age, log_path, since, size};

/// The limits of ~/.claude/rules/heavy-runs.md: a heavy run waits while more
/// than 25 GB of RAM is in use or less than 6 GB of commit charge is free.
const RAM_USED_MAX: u64 = 25 << 30;
const COMMIT_FREE_MIN: u64 = 6 << 30;
const ALERT: Color32 = Color32::from_rgb(210, 70, 70);
/// A snapshot older than this means the sampling thread is late: over two
/// samples' time, with a margin.
const STALE_SECS: u64 = 2 * INTERVAL.as_secs() + 1;

/// `b_stopped`: the sampling thread has ended, which only a panic does.
pub fn show(ui: &mut Ui, snap: Option<&Snapshot>, b_stopped: bool) {
    ui.heading("PC");
    // above the scroll area, so it is never out of view
    if b_stopped {
        ui.colored_label(ALERT, format!("Sampling stopped: see {}", log_path().display()));
    } else if let Some(late) = snap.map(|s| s.at.elapsed()).filter(|d| d.as_secs() > STALE_SECS) {
        ui.colored_label(ALERT, format!("Sampling is late: last sample {} ago", age(late)));
    }
    let Some(s) = snap else {
        ui.label("Reading…");
        return;
    };
    egui::ScrollArea::vertical().show(ui, |ui| {
        plan(ui, s);

        ui.strong(format!("CPU  {} cores", s.cores));
        bar(ui, s.cpu / 100.0, format!("{:.0}% used, {:.0}% idle", s.cpu, 100.0 - s.cpu), false);
        chart(ui, s, |p| p.cpu);

        ui.strong("RAM");
        used_of(ui, s.ram_used, s.ram_total, s.ram_used > RAM_USED_MAX);
        chart(ui, s, |p| p.ram);

        ui.strong("Commit charge (RAM + pagefile)").on_hover_text(
            "What Windows has promised to all processes. An allocation fails at the limit, however much RAM is free.",
        );
        let commit_free = s.commit_limit.saturating_sub(s.commit_used);
        used_of(ui, s.commit_used, s.commit_limit, commit_free < COMMIT_FREE_MIN);
        chart(ui, s, |p| p.commit);

        for d in &s.disks {
            ui.strong(format!("Disk {}  {}", d.mount, if d.b_ssd { "SSD" } else { "HDD" }));
            used_of(ui, d.total.saturating_sub(d.free), d.total, false);
            ui.label(format!("read {}/s, write {}/s", size(d.read), size(d.write)));
        }

        for (g, gpu) in s.gpus.iter().enumerate() {
            ui.strong(&gpu.name);
            match gpu.usage {
                Some(u) => bar(ui, u / 100.0, format!("{u:.0}% used, all engines summed"), false),
                None => _ = ui.label("usage n/a: Windows' GPU counters cannot be read"),
            }
            chart(ui, s, |p| p.gpus.get(g).copied().unwrap_or(0.0));
            ui.label("VRAM");
            used_of(ui, gpu.vram_used, gpu.vram_total, false);
        }

        ui.separator();
        ui.weak(format!("Sampled {} ago, in {} ms", age(s.at.elapsed()), s.took.as_millis()));
        egui::CollapsingHeader::new("Graph legend").default_open(true).show(ui, graph::legend);
    });
}

/// The plan's quotas, as the last status line that carried them showed them.
fn plan(ui: &mut Ui, s: &Snapshot) {
    ui.strong("Claude plan");
    if s.quotas.is_empty() {
        ui.weak("No quotas yet: they come with a terminal session's status line (claude-hud).");
    }
    for q in &s.quotas {
        ui.label(&q.label);
        // the figure of a window that has reset since the status line is out of date
        match q.resets.map(|t| t.duration_since(SystemTime::now())) {
            Some(Err(past)) => {
                let text = format!("{:.0}% before its reset {} ago, out of date", q.used, age(past.duration()));
                bar(ui, 0.0, text, false);
            }
            Some(Ok(left)) => {
                let text = format!("{:.0}% used, resets in {}", q.used, age(left));
                bar(ui, q.used / 100.0, text, false);
            }
            None => bar(ui, q.used / 100.0, format!("{:.0}% used", q.used), false),
        }
    }
    if let Some(at) = s.quotas_at {
        ui.weak(format!("As of the last status line, {} ago", age(since(at))));
    }
    ui.add_space(6.0);
}

/// A bar of `used` over `total`, with both figures and what is free.
fn used_of(ui: &mut Ui, used: u64, total: u64, b_alert: bool) {
    let text = format!("{} / {}, {} free", size(used), size(total), size(total.saturating_sub(used)));
    bar(ui, used as f32 / total.max(1) as f32, text, b_alert);
}

/// A bar filled by `fraction` in the context fill's color for its rounded
/// percent, outlined in white when `b_alert`, with `text` dark over the fill
/// (white or yellow at its lowest) and light past it.
fn bar(ui: &mut Ui, fraction: f32, text: String, b_alert: bool) {
    let fraction = fraction.clamp(0.0, 1.0);
    let color = graph::ctx_color((fraction * 100.0).round());
    let (rect, response) =
        ui.allocate_exact_size(vec2(ui.available_width(), ui.spacing().interact_size.y), Sense::hover());
    // what egui's ProgressBar tells a screen reader
    response.widget_info(|| {
        let mut info = egui::WidgetInfo::labeled(egui::Role::ProgressIndicator, ui.is_enabled(), &text);
        info.value = Some((fraction as f64 * 100.0).floor());
        info
    });
    let painter = ui.painter();
    // as egui's ProgressBar: a pill, its fill at least a circle once above 0
    let radius = rect.height() / 2.0;
    painter.rect_filled(rect, radius, ui.visuals().extreme_bg_color);
    let width = if fraction > 0.0 { (rect.width() * fraction).max(rect.height()) } else { 0.0 };
    let (fill, rest) = rect.split_left_right_at_x(rect.left() + width);
    painter.rect_filled(fill, radius, color);
    // the scale is red from 70% already: a heavy-run limit needs a cue of its own
    if b_alert {
        painter.rect_stroke(rect, radius, Stroke::new(1.5, Color32::WHITE), egui::StrokeKind::Inside);
    }
    let font = egui::TextStyle::Button.resolve(ui.style());
    let galley = painter.layout_no_wrap(text, font, Color32::PLACEHOLDER);
    let at = rect.left_center() + vec2(ui.spacing().item_spacing.x, -galley.size().y / 2.0);
    painter.with_clip_rect(fill).galley(at, galley.clone(), Color32::BLACK);
    painter.with_clip_rect(rest).galley(at, galley, ui.visuals().text_color());
}

/// The last `HISTORY` samples of one value, 0 at the bottom and 1 at the top,
/// each step in the context fill's color for the higher of its two ends.
fn chart(ui: &mut Ui, s: &Snapshot, value: impl Fn(&Point) -> f32) {
    let (rect, _) = ui.allocate_exact_size(vec2(ui.available_width(), 36.0), Sense::hover());
    let painter = ui.painter();
    painter.rect_filled(rect, 2.0, ui.visuals().extreme_bg_color);
    let step = rect.width() / (HISTORY - 1) as f32;
    let skip = HISTORY - s.history.len();
    let points: Vec<_> = s
        .history
        .iter()
        .enumerate()
        .map(|(i, p)| {
            let v = value(p).clamp(0.0, 1.0);
            (v, pos2(rect.left() + (skip + i) as f32 * step, rect.bottom() - v * rect.height()))
        })
        .collect();
    for w in points.windows(2) {
        let color = graph::ctx_color(w[0].0.max(w[1].0) * 100.0);
        painter.line_segment([w[0].1, w[1].1], Stroke::new(1.5, color));
    }
    ui.add_space(4.0);
}
