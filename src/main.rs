// a release build opens no console window beside its own
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]
//! cagentmon: the Claude sessions, their processes and running subagents as a
//! live graph, beside the plan's quotas and the PC's CPU, memory, disk and
//! GPU load.

mod act;
mod art;
mod ask;
mod claude;
mod colors;
mod config;
mod dialog;
mod graph;
mod lines;
mod marks;
mod outbox;
mod panel;
mod paste;
mod redact;
mod sample;
mod tasks;
mod terminal;
mod transcript;
mod tree;

use std::path::PathBuf;
use std::sync::atomic::AtomicBool;
use std::sync::{Arc, Mutex};
use std::thread::JoinHandle;
use std::time::{Duration, SystemTime, UNIX_EPOCH};

use windows::Win32::Foundation::{FILETIME, SYSTEMTIME};
use windows::Win32::System::Time::{FileTimeToSystemTime, SystemTimeToTzSpecificLocalTime};

use eframe::egui;

struct App {
    shared: sample::Shared,
    sampler: JoinHandle<()>,
    /// The graph's view and toggles, kept between frames.
    view: graph::View,
    /// The snapshot shown, the one before it, and when the shown one came (egui time).
    shown: Option<Arc<sample::Snapshot>>,
    prev: Option<Arc<sample::Snapshot>>,
    shown_at: f64,
    /// The shown snapshot moved, added or removed a box.
    b_glide: bool,
    /// The config as it is now, the one last written, and when they started to differ.
    config: config::Config,
    saved: config::Config,
    changed_at: Option<f64>,
    /// Where the window goes at the first frame, in desktop pixels.
    place: Option<[i32; 2]>,
    /// The transcripts followed at the last close, reopened at the first
    /// snapshot when their session or subagent still runs.
    reopen: Option<Vec<(String, PathBuf)>>,
}

impl App {
    /// Writes the config; a failure goes to the log, once.
    fn save(&mut self) {
        if let Err(e) = config::save(&self.config) {
            _ = std::fs::write(log_path(), format!("cagentmon.json not written: {e}"));
        }
        self.saved = self.config.clone();
        self.changed_at = None;
    }
}

/// Whether a point of the desktop, in pixels, is on a monitor plugged in now.
fn on_screen([x, y]: [i32; 2]) -> bool {
    use windows::Win32::Foundation::POINT;
    use windows::Win32::Graphics::Gdi::{MONITOR_DEFAULTTONULL, MonitorFromPoint};
    // SAFETY: a plain query, with no pointer
    !unsafe { MonitorFromPoint(POINT { x, y }, MONITOR_DEFAULTTONULL) }.is_invalid()
}

impl eframe::App for App {
    fn on_exit(&mut self, _gl: Option<&eframe::glow::Context>) {
        if self.config != self.saved {
            self.save();
        }
    }

    fn ui(&mut self, ui: &mut egui::Ui, _frame: &mut eframe::Frame) {
        let time = ui.input(|i| i.time);
        // the window opens where Windows puts it: then moved, in pixels, where it was left
        let ppp = ui.ctx().pixels_per_point();
        // the title bar, past the invisible resize border: a monitor unplugged since leaves the window where it opened
        if let Some(p) = self.place.take().filter(|&[x, y]| on_screen([x + 100, y + 15])) {
            ui.ctx()
                .send_viewport_cmd(egui::ViewportCommand::OuterPosition(egui::pos2(p[0] as f32, p[1] as f32) / ppp));
        }
        // a minimized or maximized window keeps the size and place it had before
        let (inner, outer) = ui.input(|i| {
            let v = i.viewport();
            let b_normal = v.minimized != Some(true) && v.maximized != Some(true);
            (v.inner_rect.filter(|_| b_normal), v.outer_rect.filter(|_| b_normal))
        });
        // at zoom 1, as the window opens: Ctrl+Plus shrinks inner_rect, not the window
        if let Some(r) = inner.map(|r| r.size() * ui.ctx().zoom_factor()) {
            self.config.size = [r.x.round(), r.y.round()];
        }
        if let Some(p) = outer.map(|r| r.min * ppp) {
            self.config.pos = Some([p.x.round() as i32, p.y.round() as i32]);
        }
        // the toggles and the transcripts layout as the last frame left them
        self.config.b_auto_fit = self.view.b_auto_fit;
        self.config.b_transcripts_right = self.view.b_transcripts_right;
        self.config.b_auto_compact = self.view.compact.load(std::sync::atomic::Ordering::Relaxed);
        self.config.animations = *self.view.animations.lock().unwrap_or_else(|e| e.into_inner());
        let snap = self.shared.lock().unwrap_or_else(|e| e.into_inner()).clone();
        // the first snapshot tells which of the saved transcripts still run: the others are dropped
        if let Some(s) = snap.as_deref()
            && let Some(saved) = self.reopen.take()
        {
            let live = saved.into_iter().filter(|(_, path)| transcript::is_live(s, path));
            self.view.follow.extend(live.map(|(title, path)| transcript::Watch::new(title, path)));
        }
        // until then, the saved ones stay in the file
        if self.reopen.is_none() {
            // a new session's cell, before its first message, has no transcript to reopen
            let known = self.view.follow.iter().filter(|w| w.has_path());
            self.config.follow = known.map(|w| (w.title.clone(), w.path.clone())).collect();
        }
        if self.config == self.saved {
            self.changed_at = None;
        } else if time - *self.changed_at.get_or_insert(time) >= config::SAVE_AFTER {
            self.save();
        }
        if let Some(s) = &snap
            && !self.shown.as_ref().is_some_and(|c| Arc::ptr_eq(c, s))
        {
            // most samples move no box: they need one frame, not a glide's worth
            self.b_glide = self.shown.as_deref().is_none_or(|c| !graph::same_layout(c, s));
            self.prev = self.shown.replace(s.clone());
            self.shown_at = time;
        }
        let t = ((time - self.shown_at) / graph::GLIDE) as f32;
        if self.b_glide && t < 1.0 {
            // every frame while the boxes glide
            ui.ctx().request_repaint();
        }
        let side = egui::Panel::right("pc")
            .resizable(true)
            // without a floor, the panel keeps the width of its first frame's "Reading…"
            .min_size(320.0)
            .show(ui, |ui| panel::show(ui, snap.as_deref(), self.sampler.is_finished()))
            .response
            .rect
            .width();
        // at the bottom, under the graph and Trees only: the side panel keeps its full height;
        // at the right, between Trees and the side panel
        if !self.view.follow.is_empty() {
            let b_right = self.view.b_transcripts_right;
            // one id per layout: egui keeps each one's own size after its first frame
            let (panel, saved) = if b_right {
                (egui::Panel::right("transcripts_right"), &mut self.config.transcripts_width)
            } else {
                (egui::Panel::bottom("transcripts"), &mut self.config.transcripts)
            };
            // the saved size is at zoom 1, as the window's size
            let zoom = ui.ctx().zoom_factor();
            let rect = panel
                .resizable(true)
                .default_size(*saved / zoom)
                .min_size(config::TRANSCRIPTS_MIN)
                .show(ui, |ui| {
                    // ids apart from the panel's: a layout switch keeps each cell's scroll and prompt state
                    let scope = egui::UiBuilder::new().scope_id(egui::Id::unique("transcripts"));
                    ui.scope_builder(scope, |ui| transcript::show(ui, &mut self.view.follow, snap.as_deref()));
                })
                .response
                .rect;
            let length = if b_right { rect.width() } else { rect.height() };
            // zoomed out, the 120-point floor saves below it, and the file would not read it back
            *saved = (length * zoom).round().max(config::TRANSCRIPTS_MIN);
        }
        // between the graph and the side panel or the transcripts at the right, above those at the bottom;
        // as wide as the side panel at start
        egui::Panel::right("roots").resizable(true).default_size(side).min_size(120.0).show(ui, |ui| {
            // saved at zoom 1 and never below the floor, as the transcripts panel's size
            let zoom = ui.ctx().zoom_factor();
            let rect = egui::Panel::bottom("tasks")
                .resizable(true)
                .default_size(self.config.tasks / zoom)
                .min_size(config::TASKS_MIN)
                // level with Trees above, inside the same margins
                .frame(egui::Frame::NONE)
                .show(ui, |ui| tasks::show(ui, snap.as_deref()))
                .response
                .rect;
            self.config.tasks = (rect.height() * zoom).round().max(config::TASKS_MIN);
            graph::roots(ui, snap.as_ref(), &mut self.view);
        });
        egui::CentralPanel::default_margins()
            .show(ui, |ui| graph::show(ui, snap.as_ref(), self.prev.as_deref(), t, &mut self.view));
        // repaints on its own too, so a stopped sampler shows up
        ui.ctx().request_repaint_after(Duration::from_secs(1));
    }
}

fn main() -> eframe::Result {
    // Claude Code's PreToolUse hook for AskUserQuestion: no window
    if std::env::args().nth(1).as_deref() == Some("--asked") {
        if let Err(e) = ask::save(std::io::stdin().lock()) {
            // Claude Code shows a hook's failure and goes on; exit code 2 would block the question
            eprintln!("cagentmon --asked: {e}");
            std::process::exit(1);
        }
        return Ok(());
    }
    // a Claude Code version's question dialog, for install.ps1 and for comparing two versions: no
    // window, and no console in a release build, so its output shows only redirected or captured
    if let Some(flag @ ("--dialog" | "--check-dialog")) = std::env::args().nth(1).as_deref() {
        let version = std::env::args().nth(2).unwrap_or_default();
        let r = match flag {
            "--dialog" => dialog::read(&version),
            _ => dialog::check(&version)
                .map(|()| format!("Claude Code {version}: cagentmon knows its question dialog\n")),
        };
        match r {
            // not print!, which panics on a pipe PowerShell has closed: it does not wait for a windowed exe
            Ok(text) => _ = std::io::Write::write_all(&mut std::io::stdout(), text.as_bytes()),
            Err(e) => {
                eprintln!("cagentmon {flag}: {e}");
                std::process::exit(1);
            }
        }
        return Ok(());
    }
    // act's child, reading or typing into a session's terminal: no window
    if let Some(flag @ (terminal::SCREEN | terminal::TYPE)) = std::env::args().nth(1).as_deref() {
        let pid = std::env::args().nth(2).unwrap_or_default();
        match pid.parse().map_err(|_| format!("not a PID: {pid}")).and_then(|pid| terminal::run_child(flag, pid)) {
            Ok(text) => _ = std::io::Write::write_all(&mut std::io::stdout(), text.as_bytes()),
            Err(e) => {
                eprintln!("cagentmon {flag}: {e}");
                std::process::exit(1);
            }
        }
        return Ok(());
    }
    // with no console in a release build, a panic or a failed start would leave no trace
    let default = std::panic::take_hook();
    std::panic::set_hook(Box::new(move |info| {
        _ = std::fs::write(log_path(), info.to_string());
        default(info);
    }));
    let config = config::load();
    let options = eframe::NativeOptions {
        viewport: egui::ViewportBuilder::default().with_title("cagentmon").with_inner_size(config.size),
        ..Default::default()
    };
    let result = eframe::run_native(
        "cagentmon",
        options,
        Box::new(|cc| {
            // the colors are chosen for a dark background: white figures vanish on a light one
            cc.egui_ctx.set_theme(egui::Theme::Dark);
            for font in windows_fonts() {
                cc.egui_ctx.add_font(font);
            }
            // before any font: a font's 🗐 blurs at the size of a code block's copy button
            let copy = |r: &egui::GlyphRasterizerRequest<'_>| (r.cluster == COPY).then(|| copy_icon(r.font_size_px));
            cc.egui_ctx.add_glyph_rasterizer(
                egui::GlyphRasterizer::new("cagentmon::copy_icon", copy).with_priority(egui::FontPriority::Highest),
            );
            let compact = Arc::new(AtomicBool::new(config.b_auto_compact));
            let animations = Arc::new(Mutex::new(config.animations));
            let (shared, sampler) = sample::spawn(cc.egui_ctx.clone(), compact.clone(), animations.clone());
            // opens on the first trees at full size; Fit shows them all
            let scene = egui::Rect::from_min_size(egui::pos2(-10.0, -10.0), egui::vec2(1150.0, 820.0));
            let view = graph::View {
                scene,
                b_auto_fit: config.b_auto_fit,
                fitted: egui::Rect::NOTHING,
                compact,
                animations,
                menu: None,
                follow: Vec::new(),
                b_transcripts_right: config.b_transcripts_right,
                roots: Vec::new(),
            };
            Ok(Box::new(App {
                shared,
                sampler,
                view,
                shown: None,
                prev: None,
                shown_at: 0.0,
                b_glide: false,
                place: config.pos,
                reopen: Some(config.follow.clone()),
                saved: config.clone(),
                config,
                changed_at: None,
            }))
        }),
    );
    if let Err(e) = &result {
        _ = std::fs::write(log_path(), e.to_string());
    }
    result
}

/// Windows' fonts, after egui's own, for what Claude's messages hold and they lack
/// (an empty box without them): Segoe UI Emoji's color emoji, then Segoe UI
/// Symbol's symbols; none for a missing file.
fn windows_fonts() -> Vec<egui::FontInsert> {
    let windows = std::env::var_os("WINDIR").map_or_else(|| PathBuf::from(r"C:\Windows"), PathBuf::from);
    [("Segoe UI Emoji", "seguiemj.ttf"), ("Segoe UI Symbol", "seguisym.ttf")]
        .into_iter()
        .filter_map(|(name, file)| {
            let font = std::fs::read(windows.join("Fonts").join(file)).ok()?;
            let families = [egui::FontFamily::Proportional, egui::FontFamily::Monospace]
                .map(|family| egui::InsertFontFamily { family, priority: egui::FontPriority::Lowest });
            Some(egui::FontInsert::new(name, egui::FontData::from_owned(font), families.into()))
        })
        .collect()
}

/// Where a panic, a failed start or an unwritten config is written:
/// `%TEMP%\cagentmon.log`.
pub fn log_path() -> PathBuf {
    std::env::temp_dir().join("cagentmon.log")
}

/// Bytes in the largest unit that keeps a number above 1.
pub fn size(bytes: u64) -> String {
    const GB: f64 = (1u64 << 30) as f64;
    const MB: f64 = (1u64 << 20) as f64;
    let b = bytes as f64;
    if b >= GB {
        format!("{:.1} GB", b / GB)
    } else if b >= MB {
        format!("{:.0} MB", b / MB)
    } else {
        format!("{:.0} KB", b / 1024.0)
    }
}

/// A duration as seconds, minutes, hours or days.
pub fn age(d: Duration) -> String {
    let s = d.as_secs();
    if s < 120 {
        format!("{s} s")
    } else if s < 7200 {
        format!("{} min", s / 60)
    } else if s < 172_800 {
        format!("{:.1} h", s as f64 / 3600.0)
    } else {
        format!("{:.1} d", s as f64 / 86_400.0)
    }
}

/// Time elapsed since `t`; zero for a time in the future.
pub fn since(t: SystemTime) -> Duration {
    SystemTime::now().duration_since(t).unwrap_or_default()
}

/// When a process or subagent started, `unix` seconds: its date and time on
/// the PC's clock, then how long ago, `started 2026-12-02 09:14 (12 min)`.
pub fn started(unix: u64) -> String {
    at("started", unix)
}

/// `what` happened at `unix` seconds: `<what> 2026-12-02 09:14 (12 min)`.
pub fn at(what: &str, unix: u64) -> String {
    match local(unix) {
        Some(t) if unix > 0 => {
            format!("{what} {} ({})", stamp(&t), age(since(UNIX_EPOCH + Duration::from_secs(unix))))
        }
        // sysinfo gives 0 for a start time it could not read
        _ => format!("{what} at an unknown time"),
    }
}

/// `unix` seconds on the PC's wall clock, by the daylight saving rules of that date.
fn local(unix: u64) -> Option<SYSTEMTIME> {
    // FILETIME counts 100 ns from 1601-01-01
    const FROM_1601: u64 = 11_644_473_600;
    let ticks = (unix + FROM_1601) * 10_000_000;
    let ft = FILETIME { dwLowDateTime: ticks as u32, dwHighDateTime: (ticks >> 32) as u32 };
    let (mut utc, mut loc) = (SYSTEMTIME::default(), SYSTEMTIME::default());
    // SAFETY: each pointer is to a local of the type the call expects
    unsafe {
        FileTimeToSystemTime(&ft, &mut utc).ok()?;
        SystemTimeToTzSpecificLocalTime(None, &utc, &mut loc).ok()?;
    }
    Some(loc)
}

/// The symbol of a copy button: a Markdown code block's, in egui_commonmark, and those of `marks`.
const COPY: &str = "🗐";

/// `COPY` drawn on whole pixels: two squares, the front one over the back one's
/// corner, standing on the baseline as epaint's own placeholder box does.
fn copy_icon(font_size_px: f32) -> egui::RasterizedGlyph {
    let side = (0.75 * font_size_px).round().max(7.0) as usize;
    let square = (0.7 * side as f32).round() as usize;
    let shift = side - square;
    let stroke = (font_size_px / 14.0).round().max(1.0) as usize;
    let bearing = (0.1 * font_size_px).round();
    // on the edge of the square whose top-left corner is (at, at)
    let edge = |x: usize, y: usize, at: usize| {
        let inside = (at..at + square).contains(&x) && (at..at + square).contains(&y);
        inside && (x < at + stroke || at + square - stroke <= x || y < at + stroke || at + square - stroke <= y)
    };
    let mut image = egui::ColorImage::filled([side, side], egui::Color32::TRANSPARENT);
    for y in 0..side {
        for x in 0..side {
            let b_behind = x >= shift && y >= shift;
            if edge(x, y, shift) || (edge(x, y, 0) && !b_behind) {
                image[(x, y)] = egui::Color32::WHITE;
            }
        }
    }
    egui::RasterizedGlyph {
        bitmap: egui::GlyphBitmap { image, offset_px: egui::vec2(bearing, -(side as f32)), is_color: false },
        advance_px: side as f32 + 2.0 * bearing,
    }
}

/// A wall clock date and time, `2026-12-02 09:14`.
fn stamp(t: &SYSTEMTIME) -> String {
    format!("{}-{:02}-{:02} {:02}:{:02}", t.wYear, t.wMonth, t.wDay, t.wHour, t.wMinute)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn an_emoji_is_drawn_in_color() {
        let mut fonts = egui::FontDefinitions::default();
        for font in windows_fonts() {
            for f in &font.families {
                fonts.families.entry(f.family.clone()).or_default().push(font.name.clone());
            }
            fonts.font_data.insert(font.name, Arc::new(font.data));
        }
        let mut fonts = egui::epaint::text::Fonts::new(Default::default(), fonts);
        let mut view = fonts.with_pixels_per_point(1.0);
        let mut width = |s: &str| {
            view.layout_no_wrap(s.into(), egui::FontId::proportional(32.0), egui::Color32::WHITE).rect.width()
        };
        // a skin tone and a ZWJ sequence make one emoji, as wide as one
        let one = width("😀");
        assert_eq!([width("👍🏽"), width("🧑‍💻")], [one, one]);
        // a one-color glyph is white in the atlas
        assert!(view.image().pixels.iter().any(|p| p.r() != p.g() || p.g() != p.b()));
    }

    #[test]
    fn copy_icon_is_two_squares_on_whole_pixels() {
        let icon = copy_icon(13.0);
        let image = &icon.bitmap.image;
        // 10 pixels: a 7-pixel back square, the front one 3 pixels down and right
        assert_eq!(image.size, [10, 10]);
        let on = |x, y| image[(x, y)] == egui::Color32::WHITE;
        let rows: Vec<String> = (0..10).map(|y| (0..10).map(|x| if on(x, y) { '#' } else { '.' }).collect()).collect();
        assert_eq!(
            rows,
            [
                "#######...",
                "#.....#...",
                "#.....#...",
                "#..#######",
                "#..#.....#",
                "#..#.....#",
                "####.....#",
                "...#.....#",
                "...#.....#",
                "...#######",
            ]
        );
        // standing on the baseline, a pixel from the previous glyph
        assert_eq!(icon.bitmap.offset_px, egui::vec2(1.0, -10.0));
    }

    #[test]
    fn stamp_writes_the_date_and_time() {
        let t = SYSTEMTIME { wYear: 2026, wMonth: 3, wDay: 9, wHour: 7, wMinute: 5, ..Default::default() };
        assert_eq!(stamp(&t), "2026-03-09 07:05");
    }

    #[test]
    fn local_gives_the_date_within_a_day_of_utc() {
        // 2026-12-02 08:14:00 UTC: the 1st, 2nd or 3rd, whichever zone runs the test
        let t = local(1_796_199_240).unwrap();
        assert_eq!((t.wYear, t.wMonth), (2026, 12));
        assert!((1..=3).contains(&t.wDay));
        assert_eq!(started(0), "started at an unknown time");
    }
}
