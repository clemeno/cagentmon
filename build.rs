//! Embeds one illustration per Claude Code spinner verb, `resources/ing_illu_v3/<verb>.svg`,
//! as the table `graph::ILLUSTRATIONS` includes: (file stem, SVG bytes), by name.

use std::path::Path;
use std::{env, fs};

fn main() {
    let dir = Path::new(&env::var("CARGO_MANIFEST_DIR").unwrap()).join("resources/ing_illu_v3");
    println!("cargo::rerun-if-changed={}", dir.display());
    let mut svgs: Vec<_> = fs::read_dir(&dir)
        .unwrap()
        .flatten()
        .map(|e| e.path())
        .filter(|p| p.extension().is_some_and(|x| x == "svg"))
        .collect();
    svgs.sort();
    let rows: String =
        svgs.iter().map(|p| format!("({:?}, include_bytes!({:?}).as_slice()),\n", p.file_stem().unwrap(), p)).collect();
    fs::write(Path::new(&env::var("OUT_DIR").unwrap()).join("illustrations.rs"), format!("&[\n{rows}]")).unwrap();
}
