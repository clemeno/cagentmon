//! The side panel: the Claude plan's quotas, then CPU, RAM, commit charge,
//! disks and GPUs, each used over available, with two minutes of history;
//! last, the graph's legend.

use std::time::SystemTime;

use eframe::egui::{self, Color32, ProgressBar, Sense, Stroke, Ui, pos2, vec2};

use crate::graph;
use crate::sample::{HISTORY, INTERVAL, Point, Snapshot};
use crate::{age, log_path, since, size};

/// The limits of ~/.claude/rules/heavy-runs.md: a heavy run waits while more
/// than 25 GB of RAM is in use or less than 6 GB of commit charge is free.
const RAM_USED_MAX: u64 = 25 << 30;
const COMMIT_FREE_MIN: u64 = 6 << 30;
/// A quota this used (in percent) turns red.
const QUOTA_ALERT: f32 = 90.0;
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
                bar(ui, q.used / 100.0, text, q.used >= QUOTA_ALERT);
            }
            None => bar(ui, q.used / 100.0, format!("{:.0}% used", q.used), q.used >= QUOTA_ALERT),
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

fn bar(ui: &mut Ui, fraction: f32, text: String, b_alert: bool) {
    let mut b = ProgressBar::new(fraction.clamp(0.0, 1.0)).text(text);
    if b_alert {
        b = b.fill(ALERT);
    }
    ui.add(b);
}

/// The last `HISTORY` samples of one value, 0 at the bottom and 1 at the top.
fn chart(ui: &mut Ui, s: &Snapshot, value: impl Fn(&Point) -> f32) {
    let (rect, _) = ui.allocate_exact_size(vec2(ui.available_width(), 36.0), Sense::hover());
    let painter = ui.painter();
    painter.rect_filled(rect, 2.0, ui.visuals().extreme_bg_color);
    let step = rect.width() / (HISTORY - 1) as f32;
    let skip = HISTORY - s.history.len();
    let points = s
        .history
        .iter()
        .enumerate()
        .map(|(i, p)| {
            let x = rect.left() + (skip + i) as f32 * step;
            pos2(x, rect.bottom() - value(p).clamp(0.0, 1.0) * rect.height())
        })
        .collect();
    painter.line(points, Stroke::new(1.5, ui.visuals().selection.bg_fill));
    ui.add_space(4.0);
}
