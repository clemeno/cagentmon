//! The illustration of each Claude Code spinner verb, from resources/ing_illu_v4, as
//! the textures a busy session's box shows: a part wrapped in
//! `<g><animateTransform …/>…</g>` moves as that SMIL says, in the one form
//! its draw.py lets through.

use std::collections::HashMap;
use std::time::Duration;

use eframe::egui::{self, ColorImage, Id, TextureHandle, TextureId, TextureOptions};
use resvg::{tiny_skia, usvg};

/// Each spinner verb's illustration under its file stem (build.rs).
static ILLUSTRATIONS: &[(&str, &str)] = include!(concat!(env!("OUT_DIR"), "/illustrations.rs"));
/// Frames drawn per second of an animation.
pub const FPS: f32 = 30.0;
/// How an animated part starts: its `<g>`, then the animation saying how it moves.
const ANIM: &str = r#"<g><animateTransform attributeName="transform" type=""#;
/// Seconds a set of frames is kept once no longer shown: a set takes tens of MB.
const KEEP: f64 = 2.0;
/// The largest side drawn, in pixels.
// shortcut: stretched past it when zoomed in, raise it if that looks blurry; memory grows with its square
const MAX_PX: u32 = 450;

/// The illustration of a spinner `verb` and its file stem: the verb in lower
/// case with only its a-z, 0-9 and hyphens (Flambéing, `flambing`).
pub fn illustration(verb: &str) -> Option<(&'static str, &'static str)> {
    let stem: String =
        verb.to_lowercase().chars().filter(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || *c == '-').collect();
    ILLUSTRATIONS.iter().find(|(s, _)| *s == stem).copied()
}

/// The texture of illustration `stem` to show now, `px` pixels a side, `MAX_PX`
/// at most, drawn on first use; while it moves, it asks for a repaint at its next frame.
pub fn texture(ctx: &egui::Context, stem: &'static str, svg: &str, px: u32) -> Option<TextureId> {
    let px = px.min(MAX_PX);
    let parts = parts(svg);
    let count = parts.first().map_or(1, |p| (p.dur * FPS).round().max(1.0) as usize);
    let now = ctx.input(|i| i.time);
    let i = (now * f64::from(FPS)) as usize % count;
    if count > 1 {
        ctx.request_repaint_after(Duration::from_secs_f32(1.0 / FPS));
    }
    let id = Id::unique("art frames");
    let drawn = ctx.data_mut(|d| {
        let frames = &mut d.get_temp_mut_or_default::<Frames>(id).0;
        frames.retain(|_, (shown_at, _)| now - *shown_at < KEEP);
        let (shown_at, set) = frames.entry((stem, px)).or_insert_with(|| (now, vec![None; count]));
        *shown_at = now;
        set[i].clone()
    });
    if let Some(texture) = drawn {
        return Some(texture.id());
    }
    let texture = ctx.load_texture(
        format!("{stem} {px} {i}"),
        render(&at(svg, &parts, i as f32 / FPS), px)?,
        TextureOptions::LINEAR,
    );
    ctx.data_mut(|d| {
        if let Some((_, set)) = d.get_temp_mut_or_default::<Frames>(id).0.get_mut(&(stem, px)) {
            set[i] = Some(texture.clone());
        }
    });
    Some(texture.id())
}

/// The frames drawn so far, by illustration and size in pixels, and when each set was last shown.
#[derive(Clone, Default)]
struct Frames(HashMap<(&'static str, u32), (f64, Set)>);

/// One illustration's frames at one size, none where not drawn yet.
type Set = Vec<Option<TextureHandle>>;

/// One animated part: the bytes of its `<g>` and animation in the SVG, and its motion.
struct Part {
    span: std::ops::Range<usize>,
    /// "rotate", "translate" or "scale".
    kind: String,
    values: Vec<Vec<f32>>,
    /// When each value is reached, in fractions of `dur`.
    times: Vec<f32>,
    /// Seconds per cycle.
    dur: f32,
}

/// The animated parts of `svg`; one draw.py would refuse is left still.
fn parts(svg: &str) -> Vec<Part> {
    svg.match_indices(ANIM)
        .filter_map(|(at, _)| {
            let end = at + svg[at..].find("/>")? + 2;
            let tag = &svg[at..end];
            let attr = |name: &str| {
                let key = format!(" {name}=\"");
                let from = tag.find(&key)? + key.len();
                Some(&tag[from..from + tag[from..].find('"')?])
            };
            let numbers = |list: &str| list.split_whitespace().map(|x| x.parse().ok()).collect::<Option<Vec<f32>>>();
            let values: Vec<Vec<f32>> = attr("values")?.split(';').map(numbers).collect::<Option<_>>()?;
            let times = match attr("keyTimes") {
                Some(list) => numbers(&list.replace(';', " "))?,
                None => (0..values.len()).map(|i| i as f32 / (values.len() - 1) as f32).collect(),
            };
            let dur: f32 = attr("dur")?.strip_suffix('s')?.parse().ok()?;
            let kind = attr("type")?.to_owned();
            (values.len() >= 2 && times.len() == values.len() && dur > 0.0).then_some(Part {
                span: at..end,
                kind,
                values,
                times,
                dur,
            })
        })
        .collect()
}

/// `svg` at `t` seconds: each animated part's `<g>` takes the transform its
/// values reach then, linearly between two.
fn at(svg: &str, parts: &[Part], t: f32) -> String {
    let mut out = String::with_capacity(svg.len());
    let mut from = 0;
    for p in parts {
        let f = t % p.dur / p.dur;
        let i = (0..p.times.len() - 1).rev().find(|&i| p.times[i] <= f).unwrap_or(0);
        let span = p.times[i + 1] - p.times[i];
        let k = if span > 0.0 { (f - p.times[i]) / span } else { 0.0 };
        let v: Vec<String> =
            p.values[i].iter().zip(&p.values[i + 1]).map(|(a, b)| (a + (b - a) * k).to_string()).collect();
        out += &svg[from..p.span.start];
        out += &format!(r#"<g transform="{}({})">"#, p.kind, v.join(" "));
        from = p.span.end;
    }
    out + &svg[from..]
}

/// `svg` drawn `px` pixels a side.
fn render(svg: &str, px: u32) -> Option<ColorImage> {
    let tree = usvg::Tree::from_str(svg, &usvg::Options::default()).ok()?;
    let mut pixmap = tiny_skia::Pixmap::new(px, px)?;
    let scale = px as f32 / tree.size().width();
    resvg::render(&tree, tiny_skia::Transform::from_scale(scale, scale), &mut pixmap.as_mut());
    Some(ColorImage::from_rgba_premultiplied([px as usize; 2], pixmap.data()))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_spinner_verb_finds_its_illustration_by_file_stem() {
        // the 187 verbs, the 3 statuses and the 9 states of docs/spinner-verbs.md, each checked by resources/ing_illu_v4/draw.py
        assert_eq!(ILLUSTRATIONS.len(), 199);
        assert_eq!(illustration("Flambéing").map(|i| i.0), Some("flambing"));
        assert_eq!(illustration("Beboppin'").map(|i| i.0), Some("beboppin"));
        assert_eq!(illustration("Dilly-dallying").map(|i| i.0), Some("dilly-dallying"));
        assert!(illustration("Caramelizing").is_some_and(|i| i.1.starts_with("<svg")));
        assert_eq!(illustration("Waiting for API response").map(|i| i.0), Some("waitingforapiresponse"));
        assert_eq!(illustration("Compacting conversation").map(|i| i.0), Some("compactingconversation"));
        assert_eq!(illustration("/compact").map(|i| i.0), Some("compact"));
        for state in crate::claude::STATES {
            assert!(illustration(&format!("state-{state}")).is_some(), "{state}");
        }
        // a verb added by the spinnerVerbs setting
        assert_eq!(illustration("Refactoring"), None);
    }

    #[test]
    fn a_part_takes_the_transform_its_values_reach_at_that_time() {
        let svg = r#"<a/><g><animateTransform attributeName="transform" type="rotate" values="0 10 10;90 10 10;0 10 10" keyTimes="0;0.25;1" dur="2s" repeatCount="indefinite"/><b/></g>"#;
        let moving = parts(svg);
        let frame = |t| at(svg, &moving, t);
        assert_eq!(frame(0.0), r#"<a/><g transform="rotate(0 10 10)"><b/></g>"#);
        // halfway to 90°, then halfway back, and the same a cycle later
        assert_eq!(frame(0.25), r#"<a/><g transform="rotate(45 10 10)"><b/></g>"#);
        assert_eq!(frame(1.25), r#"<a/><g transform="rotate(45 10 10)"><b/></g>"#);
        assert_eq!(frame(2.25), frame(0.25));
        // values evenly spread when no keyTimes say when
        let svg = r#"<g><animateTransform attributeName="transform" type="translate" values="0 0;10 -4" dur="1s" repeatCount="indefinite"/></g>"#;
        assert_eq!(at(svg, &parts(svg), 0.5), r#"<g transform="translate(5 -2)"></g>"#);
    }

    #[test]
    fn every_illustration_draws_at_any_time() {
        for (stem, svg) in ILLUSTRATIONS {
            let parts = parts(svg);
            assert_eq!(parts.len(), svg.matches("<animateTransform").count(), "{stem}: a part it cannot play");
            let dur = parts.first().map_or(1.0, |p| p.dur);
            assert!(render(&at(svg, &parts, dur / 3.0), 24).is_some(), "{stem}");
        }
    }
}
