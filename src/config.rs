//! What cagentmon keeps between runs, in `cagentmon.json` beside its exe, so the
//! folder carries it when copied: the window's size and place, the transcripts
//! panel's layout and its size in each, the tasks panel's height, the followed
//! transcripts and the graph's toggles.

use std::path::PathBuf;

use serde_json::{Value, json};

use crate::art::Animations;

/// How long, in seconds, a change holds before it is written: a window being
/// resized changes at each frame.
pub const SAVE_AFTER: f64 = 1.0;
/// The window's size at the first run, in points.
const SIZE: [f32; 2] = [1500.0, 900.0];
/// The smallest side read back, in points: a broken file still opens a usable window.
const MIN_SIDE: f32 = 200.0;
/// The transcripts panel's height at the bottom at the first run, in points.
const TRANSCRIPTS: f32 = 320.0;
/// The transcripts panel's width at the right at the first run, in points.
const TRANSCRIPTS_WIDTH: f32 = 480.0;
/// The transcripts panel's smallest height, or width at the right, in points.
pub const TRANSCRIPTS_MIN: f32 = 120.0;
/// The tasks panel's height at the first run, in points.
const TASKS: f32 = 420.0;
/// The tasks panel's smallest height, in points.
pub const TASKS_MIN: f32 = 80.0;

/// The window's size, the transcripts panel's height and width and the tasks
/// panel's height in points at zoom 1, the window's place, the transcripts
/// panel's layout, the followed transcripts, Auto-fit, Auto-compact and Animations.
#[derive(Clone, PartialEq, Debug)]
pub struct Config {
    pub size: [f32; 2],
    /// The window's top-left corner on the desktop, in pixels: monitors may
    /// scale differently. None until the window has been seen.
    pub pos: Option<[i32; 2]>,
    /// The transcripts panel's height at the bottom.
    pub transcripts: f32,
    /// The transcripts panel's width at the right.
    pub transcripts_width: f32,
    /// The transcripts panel at the right, between Trees and the side panel, not at the bottom.
    pub b_transcripts_right: bool,
    /// The tasks panel's height.
    pub tasks: f32,
    /// The followed transcripts' titles and paths, in the panel's order.
    pub follow: Vec<(String, PathBuf)>,
    pub b_auto_fit: bool,
    pub b_auto_compact: bool,
    pub animations: Animations,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            size: SIZE,
            pos: None,
            transcripts: TRANSCRIPTS,
            transcripts_width: TRANSCRIPTS_WIDTH,
            b_transcripts_right: false,
            tasks: TASKS,
            follow: Vec::new(),
            b_auto_fit: false,
            b_auto_compact: false,
            animations: Animations::Off,
        }
    }
}

fn path() -> std::io::Result<PathBuf> {
    Ok(std::env::current_exe()?.with_file_name("cagentmon.json"))
}

/// The saved config; the default of each missing or invalid field, and of
/// all of them without a readable file.
pub fn load() -> Config {
    let v = path().and_then(std::fs::read).ok().and_then(|b| serde_json::from_slice(&b).ok());
    parse(&v.unwrap_or_default())
}

/// Writes `c` to the file.
pub fn save(c: &Config) -> std::io::Result<()> {
    std::fs::write(path()?, text(c))
}

fn parse(v: &Value) -> Config {
    let d = Config::default();
    let side =
        |k: &str, min: f32, d: f32| v[k].as_f64().map(|x| x as f32).filter(|x| x.is_finite() && *x >= min).unwrap_or(d);
    let coord = |k: &str| v[k].as_i64().and_then(|x| i32::try_from(x).ok());
    // an entry without its title or path is left out
    let watch = |w: &Value| Some((w["title"].as_str()?.to_string(), PathBuf::from(w["path"].as_str()?)));
    Config {
        size: [side("width", MIN_SIDE, d.size[0]), side("height", MIN_SIDE, d.size[1])],
        pos: coord("x").zip(coord("y")).map(|(x, y)| [x, y]),
        transcripts: side("transcripts_height", TRANSCRIPTS_MIN, d.transcripts),
        transcripts_width: side("transcripts_width", TRANSCRIPTS_MIN, d.transcripts_width),
        b_transcripts_right: v["transcripts_layout"].as_str() == Some("right"),
        tasks: side("tasks_height", TASKS_MIN, d.tasks),
        follow: v["follow"].as_array().map(|a| a.iter().filter_map(watch).collect()).unwrap_or_default(),
        b_auto_fit: v["auto_fit"].as_bool().unwrap_or(d.b_auto_fit),
        b_auto_compact: v["auto_compact"].as_bool().unwrap_or(d.b_auto_compact),
        animations: match &v["animations"] {
            // as written before Activity came
            Value::Bool(true) => Animations::Verb,
            name => {
                let is = |a: &Animations| name.as_str().is_some_and(|s| s.eq_ignore_ascii_case(a.name()));
                Animations::ALL.into_iter().find(is).unwrap_or(d.animations)
            }
        },
    }
}

fn text(c: &Config) -> String {
    let follow: Vec<Value> =
        c.follow.iter().map(|(title, path)| json!({ "title": title, "path": path.to_string_lossy() })).collect();
    let mut v = json!({
        "width": c.size[0],
        "height": c.size[1],
        "transcripts_height": c.transcripts,
        "transcripts_width": c.transcripts_width,
        "transcripts_layout": if c.b_transcripts_right { "right" } else { "bottom" },
        "tasks_height": c.tasks,
        "follow": follow,
        "auto_fit": c.b_auto_fit,
        "auto_compact": c.b_auto_compact,
        "animations": c.animations.name().to_lowercase(),
    });
    if let Some([x, y]) = c.pos {
        v["x"] = x.into();
        v["y"] = y.into();
    }
    format!("{v:#}\n")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_config_reads_back_and_a_bad_field_falls_back() {
        let c = Config {
            size: [1200.0, 700.0],
            // a monitor left of the main one
            pos: Some([-2400, 760]),
            transcripts: 150.0,
            transcripts_width: 500.0,
            b_transcripts_right: true,
            tasks: 250.0,
            follow: vec![("cagentmon".into(), PathBuf::from(r"C:\Users\x\.claude\projects\p\1.jsonl"))],
            b_auto_fit: true,
            b_auto_compact: true,
            animations: Animations::Activity,
        };
        assert_eq!(parse(&serde_json::from_str(&text(&c)).unwrap()), c);
        let bad = json!({
            "width": 0,
            "height": "tall",
            "x": 10,
            "transcripts_height": 50,
            "transcripts_width": "wide",
            "transcripts_layout": "left",
            "tasks_height": 50,
            "follow": [{ "title": "no path" }, { "title": "kept", "path": "a.jsonl" }],
            "auto_fit": true,
            "auto_compact": 1,
        });
        let kept = vec![("kept".into(), PathBuf::from("a.jsonl"))];
        assert_eq!(parse(&bad), Config { follow: kept, b_auto_fit: true, ..Config::default() });
        assert_eq!(parse(&Value::Null), Config::default());
        let animations = |v: Value| parse(&json!({ "animations": v })).animations;
        assert_eq!(animations(true.into()), Animations::Verb, "a file from before Activity");
        assert_eq!(animations(false.into()), Animations::Off);
        assert_eq!(animations("new".into()), Animations::Off);
    }
}
