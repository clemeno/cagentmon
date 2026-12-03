//! What cagentmon keeps between runs, in `cagentmon.json` beside its exe, so the
//! folder carries it when copied: the window's size, the transcripts panel's
//! height and the graph's toggles.

use std::path::PathBuf;

use serde_json::{Value, json};

/// How long, in seconds, a change holds before it is written: a window being
/// resized changes at each frame.
pub const SAVE_AFTER: f64 = 1.0;
/// The window's size at the first run, in points.
const SIZE: [f32; 2] = [1500.0, 900.0];
/// The smallest side read back, in points: a broken file still opens a usable window.
const MIN_SIDE: f32 = 200.0;
/// The transcripts panel's height at the first run, in points.
const TRANSCRIPTS: f32 = 320.0;
/// The transcripts panel's smallest height, in points.
pub const TRANSCRIPTS_MIN: f32 = 120.0;

/// The window's size and the transcripts panel's height in points at zoom 1,
/// Auto-fit and Auto-compact.
#[derive(Clone, Copy, PartialEq, Debug)]
pub struct Config {
    pub size: [f32; 2],
    pub transcripts: f32,
    pub b_auto_fit: bool,
    pub b_auto_compact: bool,
}

impl Default for Config {
    fn default() -> Self {
        Self { size: SIZE, transcripts: TRANSCRIPTS, b_auto_fit: false, b_auto_compact: false }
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
    let side = |k: &str, min: f32, d: f32| {
        v[k].as_f64().map(|x| x as f32).filter(|x| x.is_finite() && *x >= min).unwrap_or(d)
    };
    Config {
        size: [side("width", MIN_SIDE, d.size[0]), side("height", MIN_SIDE, d.size[1])],
        transcripts: side("transcripts_height", TRANSCRIPTS_MIN, d.transcripts),
        b_auto_fit: v["auto_fit"].as_bool().unwrap_or(d.b_auto_fit),
        b_auto_compact: v["auto_compact"].as_bool().unwrap_or(d.b_auto_compact),
    }
}

fn text(c: &Config) -> String {
    let v = json!({
        "width": c.size[0],
        "height": c.size[1],
        "transcripts_height": c.transcripts,
        "auto_fit": c.b_auto_fit,
        "auto_compact": c.b_auto_compact,
    });
    format!("{v:#}\n")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_config_reads_back_and_a_bad_field_falls_back() {
        let c = Config { size: [1200.0, 700.0], transcripts: 150.0, b_auto_fit: true, b_auto_compact: true };
        assert_eq!(parse(&serde_json::from_str(&text(&c)).unwrap()), c);
        let bad = json!({ "width": 0, "height": "tall", "transcripts_height": 50, "auto_fit": true, "auto_compact": 1 });
        assert_eq!(parse(&bad), Config { b_auto_fit: true, ..Config::default() });
        assert_eq!(parse(&Value::Null), Config::default());
    }
}
