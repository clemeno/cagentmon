//! The illustration of each Claude Code spinner verb and of each activity of a session,
//! from resources/ing_illu_v4, as the textures a session's box shows: a part wrapped in
//! `<g><animateTransform …/>…</g>` moves as that SMIL says, in the one form
//! its draw.py lets through.

use std::collections::HashMap;
use std::time::{Duration, SystemTime};

use eframe::egui::{self, ColorImage, Id, TextureHandle, TextureId, TextureOptions};
use resvg::{tiny_skia, usvg};

use crate::claude::{Compaction, Session, Status};
use crate::lines::Call;

/// A file of resources/ing_illu_v4, and what its character does in it.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Illustration {
    pub stem: &'static str,
    svg: &'static str,
    /// One of actions.py's, "reading"; none for the scene's own gesture.
    pub act: Option<&'static str>,
}

/// The SVG text of each illustration under its file stem (build.rs).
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
/// How long a tool call shows at least, its result come or not: past the 2 s between two samples, as a
/// file is read in a few ms.
const CALL_SHOWN: Duration = Duration::from_secs(3);
/// How long a result shows after it came, a quick call's own time included.
const RESULT_SHOWN: Duration = Duration::from_secs(6);

/// Which illustrations the sessions' boxes show.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Animations {
    Off,
    /// A busy session's spinner verb, or that of the turn before a wait on a shell ("Worked").
    Verb,
    /// What any session is at: the tool it uses, a result, a wait on the user or a shell, idle.
    Activity,
    /// The same, done by the character of its last spinner verb, in that verb's scene.
    Full,
}

impl Animations {
    pub const ALL: [Self; 4] = [Self::Off, Self::Verb, Self::Activity, Self::Full];

    /// Its name in the graph's list and, in lower case, in `cagentmon.json`.
    pub fn name(self) -> &'static str {
        match self {
            Self::Off => "Off",
            Self::Verb => "Verb",
            Self::Activity => "Activity",
            Self::Full => "Full",
        }
    }
}

/// The illustration of session `s` that `animations` asks for.
pub fn of(s: &Session, animations: Animations) -> Option<Illustration> {
    let verb = || s.art().and_then(illustration);
    match animations {
        Animations::Off => return None,
        Animations::Verb if s.status != Status::Shell => return verb(),
        Animations::Verb | Animations::Activity | Animations::Full => {}
    }
    let last = s.last_verb.as_deref().filter(|_| animations != Animations::Activity).and_then(illustration);
    let act = match &s.status {
        Status::Idle => Some("idle"),
        Status::Shell => Some("waiting"),
        Status::Question | Status::Waiting(_) => Some("asking"),
        // by its status: a session in VS Code has no spinner to say it
        Status::Compacting(Compaction::Manual) => return illustration("/compact"),
        Status::Compacting(Compaction::Auto) => return illustration("Compacting conversation"),
        Status::Busy => s.call.as_ref().and_then(|c| activity(c, SystemTime::now())),
        Status::Unknown(_) => return None,
    };
    match act {
        Some(_) if last.is_some() => last.map(|i| Illustration { act, ..i }),
        Some(act) => illustration(&format!("activity-{act}")),
        // between two tools, its verb, or Thinking for a todo or no terminal to read
        None => verb().or(last).or_else(|| illustration("Thinking")),
    }
}

/// What a busy session is at by its last tool `call`; none once its result has shown.
fn activity(call: &Call, now: SystemTime) -> Option<&'static str> {
    let b_within = |t, shown| now.duration_since(t).unwrap_or_default() < shown;
    if call.done_at.is_some() && !b_within(call.at, CALL_SHOWN) {
        return call.done_at.filter(|&t| b_within(t, RESULT_SHOWN)).map(|_| "receiving");
    }
    Some(match call.tool.as_str() {
        "Read" => "reading",
        "Grep" | "Glob" | "ToolSearch" | "LSP" => "searching",
        "Edit" | "MultiEdit" | "Write" | "NotebookEdit" => "editing",
        "Bash" | "PowerShell" => "running",
        "WebFetch" | "WebSearch" => "browsing",
        // named Task in older versions
        "Agent" | "Task" => "delegating",
        _ => "using",
    })
}

/// The illustration of a spinner `verb` and its file stem: the verb in lower
/// case with only its a-z, 0-9 and hyphens (Flambéing, `flambing`).
pub fn illustration(verb: &str) -> Option<Illustration> {
    let stem: String =
        verb.to_lowercase().chars().filter(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || *c == '-').collect();
    ILLUSTRATIONS.iter().find(|(s, _)| *s == stem).map(|&(stem, svg)| Illustration { stem, svg, act: None })
}

/// The texture of `illustration` to show now, `px` pixels a side, `MAX_PX`
/// at most, drawn on first use; while it moves, it asks for a repaint at its next frame.
pub fn texture(ctx: &egui::Context, illustration: Illustration, px: u32) -> Option<TextureId> {
    let Illustration { stem, svg, act } = illustration;
    let px = px.min(MAX_PX);
    let count = parts(svg).next().map_or(1, |p| (p.dur * FPS).round().max(1.0) as usize);
    let now = ctx.input(|i| i.time);
    let i = (now * f64::from(FPS)) as usize % count;
    if count > 1 {
        ctx.request_repaint_after(Duration::from_secs_f32(1.0 / FPS));
    }
    let id = Id::unique("art frames");
    let drawn = ctx.data_mut(|d| {
        let frames = &mut d.get_temp_mut_or_default::<Frames>(id).0;
        frames.retain(|_, (shown_at, _)| now - *shown_at < KEEP);
        let (shown_at, set) = frames.entry((stem, act, px)).or_insert_with(|| (now, vec![None; count]));
        *shown_at = now;
        set[i].clone()
    });
    if let Some(texture) = drawn {
        return Some(texture.id());
    }
    let texture = ctx.load_texture(
        format!("{stem} {act:?} {px} {i}"),
        render(&at(&pick(svg, act), i as f32 / FPS), px)?,
        TextureOptions::LINEAR,
    );
    ctx.data_mut(|d| {
        if let Some((_, set)) = d.get_temp_mut_or_default::<Frames>(id).0.get_mut(&(stem, act, px)) {
            set[i] = Some(texture.clone());
        }
    });
    Some(texture.id())
}

/// The frames drawn so far, by illustration (its stem and act) and size in pixels, and when each set was last shown.
#[derive(Clone, Default)]
struct Frames(HashMap<(&'static str, Option<&'static str>, u32), (f64, Set)>);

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

/// `svg` with its characters doing `act`: kit.py's `alt` writes, one after the other, the layers
/// `<!--not reading,idle-->…<!--/-->`, drawn but for these acts, and `<!--for idle--><g display="none">…</g><!--/-->`.
fn pick(svg: &str, act: Option<&str>) -> String {
    let mut out = String::with_capacity(svg.len());
    let mut rest = svg;
    while let Some((before, layer)) = rest.split_once("<!--")
        && let Some((head, layer)) = layer.split_once("-->")
        && let Some((body, after)) = layer.split_once("<!--/-->")
    {
        out += before;
        let (kind, acts) = head.split_once(' ').unwrap_or_default();
        if acts.split(',').any(|a| Some(a) == act) == (kind == "for") {
            out += &body.replacen(r#" display="none""#, "", 1);
        }
        rest = after;
    }
    out + rest
}

/// The animated parts of `svg`; one draw.py would refuse is left still.
fn parts(svg: &str) -> impl Iterator<Item = Part> {
    svg.match_indices(ANIM).filter_map(|(at, _)| {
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
}

/// `svg` at `t` seconds: each animated part's `<g>` takes the transform its
/// values reach then, linearly between two.
fn at(svg: &str, t: f32) -> String {
    let mut out = String::with_capacity(svg.len());
    let mut from = 0;
    for p in parts(svg) {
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
        // the 187 verbs, 3 statuses, 9 states and 11 activities of docs/spinner-verbs.md, each checked by resources/ing_illu_v4/draw.py
        assert_eq!(ILLUSTRATIONS.len(), 210);
        assert_eq!(illustration("Flambéing").map(|i| i.stem), Some("flambing"));
        assert_eq!(illustration("Beboppin'").map(|i| i.stem), Some("beboppin"));
        assert_eq!(illustration("Dilly-dallying").map(|i| i.stem), Some("dilly-dallying"));
        assert!(illustration("Caramelizing").is_some_and(|i| i.svg.starts_with("<svg")));
        assert_eq!(illustration("Waiting for API response").map(|i| i.stem), Some("waitingforapiresponse"));
        assert_eq!(illustration("Compacting conversation").map(|i| i.stem), Some("compactingconversation"));
        assert_eq!(illustration("/compact").map(|i| i.stem), Some("compact"));
        for state in crate::claude::STATES {
            assert!(illustration(&format!("state-{state}")).is_some(), "{state}");
        }
        // a verb added by the spinnerVerbs setting
        assert_eq!(illustration("Refactoring"), None);
    }

    #[test]
    fn an_activity_shows_the_tool_then_its_result_then_the_verb() {
        let now = SystemTime::now();
        let ago = |secs| now - Duration::from_secs(secs);
        let shown = |tool: &str, at, done: Option<u64>| {
            activity(&Call { tool: tool.into(), at: ago(at), done_at: done.map(ago) }, now)
        };
        // a long command, then its result for a while
        assert_eq!(shown("Bash", 600, None), Some("running"));
        assert_eq!(shown("Bash", 600, Some(5)), Some("receiving"));
        assert_eq!(shown("Bash", 600, Some(6)), None);
        // a quick read still shows before its result
        assert_eq!(shown("Read", 2, Some(2)), Some("reading"));
        assert_eq!(shown("Read", 3, Some(3)), Some("receiving"));
        for tool in ["Read", "Grep", "Edit", "Bash", "WebFetch", "Agent", "mcp__x__y"] {
            let act = shown(tool, 0, None).unwrap();
            assert!(illustration(&format!("activity-{act}")).is_some(), "{tool}");
        }
    }

    #[test]
    fn a_session_s_illustration_follows_its_status() {
        let stem = |status: Status, verb: Option<&str>, animations| {
            let s = Session { verb: verb.map(String::from), ..Session::sample(status) };
            of(&s, animations).map(|i| i.stem)
        };
        use Animations::{Activity, Off, Verb};
        for (status, verb, by_verb, by_activity) in [
            (Status::Idle, None, None, Some("activity-idle")),
            (Status::Shell, None, Some("activity-waiting"), Some("activity-waiting")),
            (Status::Question, None, None, Some("activity-asking")),
            (Status::Waiting("permission prompt".into()), None, None, Some("activity-asking")),
            (Status::Busy, Some("Baking"), Some("baking"), Some("baking")),
            (Status::Busy, Some("Running 2 tests"), None, Some("thinking")),
            (Status::Busy, None, None, Some("thinking")),
            (Status::Compacting(Compaction::Manual), None, None, Some("compact")),
            (Status::Compacting(Compaction::Auto), None, None, Some("compactingconversation")),
            (Status::Unknown("new".into()), None, None, None),
        ] {
            assert_eq!(stem(status.clone(), verb, Off), None);
            assert_eq!(stem(status.clone(), verb, Verb), by_verb, "{status:?}");
            assert_eq!(stem(status.clone(), verb, Activity), by_activity, "{status:?}");
        }
        let call = Call { tool: "Read".into(), at: SystemTime::now(), done_at: None };
        let reading = Session { call: Some(call), verb: Some("Baking".into()), ..Session::sample(Status::Busy) };
        assert_eq!(of(&reading, Activity).map(|i| i.stem), Some("activity-reading"));
        assert_eq!(of(&reading, Verb).map(|i| i.stem), Some("baking"));
        // "Worked", its shell still running
        let worked = Session { last_verb: Some("Working".into()), ..Session::sample(Status::Shell) };
        assert_eq!(of(&worked, Verb).map(|i| (i.stem, i.act)), Some(("working", Some("waiting"))));
        assert_eq!(of(&worked, Activity).map(|i| i.stem), Some("activity-waiting"));
    }

    #[test]
    fn in_full_the_last_verb_does_the_activity() {
        let shown = |status: Status, verb: Option<&str>, last: Option<&str>, call: Option<&str>| {
            let call = call.map(|tool| Call { tool: tool.into(), at: SystemTime::now(), done_at: None });
            let own = |v: Option<&str>| v.map(String::from);
            let s = Session { verb: own(verb), last_verb: own(last), call, ..Session::sample(status) };
            of(&s, Animations::Full).map(|i| (i.stem, i.act))
        };
        let baking = Some("Baking");
        assert_eq!(shown(Status::Busy, baking, baking, Some("Read")), Some(("baking", Some("reading"))));
        assert_eq!(shown(Status::Busy, baking, baking, None), Some(("baking", None)));
        // no spinner, or one without a verb: the last one
        assert_eq!(shown(Status::Idle, None, baking, None), Some(("baking", Some("idle"))));
        assert_eq!(shown(Status::Shell, None, baking, None), Some(("baking", Some("waiting"))));
        assert_eq!(shown(Status::Question, None, baking, None), Some(("baking", Some("asking"))));
        assert_eq!(shown(Status::Busy, Some("Running 2 tests"), baking, None), Some(("baking", None)));
        assert_eq!(shown(Status::Compacting(Compaction::Manual), None, baking, None), Some(("compact", None)));
        // no verb seen yet, as in VS Code: as on Activity
        assert_eq!(shown(Status::Idle, None, None, None), Some(("activity-idle", None)));
        assert_eq!(shown(Status::Busy, None, None, None), Some(("thinking", None)));
    }

    #[test]
    fn a_layer_shows_for_its_acts_only() {
        let svg = r#"<a/><!--not reading,idle--><b/><!--/--><!--for reading--><g display="none"><c/></g><!--/--><!--for idle--><g display="none"><d/></g><!--/--><e/>"#;
        assert_eq!(pick(svg, None), "<a/><b/><e/>");
        assert_eq!(pick(svg, Some("reading")), "<a/><g><c/></g><e/>");
        assert_eq!(pick(svg, Some("editing")), "<a/><b/><e/>");
    }

    #[test]
    fn a_part_takes_the_transform_its_values_reach_at_that_time() {
        let svg = r#"<a/><g><animateTransform attributeName="transform" type="rotate" values="0 10 10;90 10 10;0 10 10" keyTimes="0;0.25;1" dur="2s" repeatCount="indefinite"/><b/></g>"#;
        let frame = |t| at(svg, t);
        assert_eq!(frame(0.0), r#"<a/><g transform="rotate(0 10 10)"><b/></g>"#);
        // halfway to 90°, then halfway back, and the same a cycle later
        assert_eq!(frame(0.25), r#"<a/><g transform="rotate(45 10 10)"><b/></g>"#);
        assert_eq!(frame(1.25), r#"<a/><g transform="rotate(45 10 10)"><b/></g>"#);
        assert_eq!(frame(2.25), frame(0.25));
        // values evenly spread when no keyTimes say when
        let svg = r#"<g><animateTransform attributeName="transform" type="translate" values="0 0;10 -4" dur="1s" repeatCount="indefinite"/></g>"#;
        assert_eq!(at(svg, 0.5), r#"<g transform="translate(5 -2)"></g>"#);
    }

    #[test]
    fn every_illustration_draws_at_any_time() {
        const ACTS: [&str; 11] = [
            "reading",
            "searching",
            "editing",
            "running",
            "browsing",
            "delegating",
            "using",
            "receiving",
            "asking",
            "waiting",
            "idle",
        ];
        // the 187 verbs, whose characters do each act
        assert_eq!(ILLUSTRATIONS.iter().filter(|(_, svg)| svg.contains("<!--for ")).count(), 187);
        let draws = |stem: &str, svg: &str| {
            let parts: Vec<_> = parts(svg).collect();
            assert_eq!(parts.len(), svg.matches("<animateTransform").count(), "{stem}: a part it cannot play");
            let dur = parts.first().map_or(1.0, |p| p.dur);
            assert!(render(&at(svg, dur / 3.0), 24).is_some(), "{stem}");
        };
        // 2 000 drawings: on 8 threads
        std::thread::scope(|scope| {
            for some in ILLUSTRATIONS.chunks(ILLUSTRATIONS.len().div_ceil(8)) {
                scope.spawn(move || {
                    for (stem, svg) in some {
                        let own = pick(svg, None);
                        assert!(!own.contains("display"), "{stem}: a hidden layer left");
                        draws(stem, &own);
                        for act in ACTS.into_iter().filter(|_| svg.contains("<!--for ")) {
                            assert!(svg.contains(&format!("<!--for {act}-->")), "{stem} {act}");
                            draws(stem, &pick(svg, Some(act)));
                        }
                    }
                });
            }
        });
    }
}
