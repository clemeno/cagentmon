//! The colors the graph, the transcripts and the side panel share.

use eframe::egui::Color32;

use crate::claude::{Compaction, Status};

pub const ALERT: Color32 = Color32::from_rgb(210, 70, 70);
pub const BUSY: Color32 = Color32::from_rgb(80, 200, 120);
pub const IDLE: Color32 = Color32::from_rgb(130, 130, 130);
/// A session compacting its context on `/compact`.
pub const COMPACTING: Color32 = Color32::from_rgb(235, 130, 45);
/// A session compacting by itself, mid-turn mostly.
pub const COMPACTING_AUTO: Color32 = Color32::from_rgb(230, 185, 40);

/// The color of a session in `status`: its box's border, its state over its transcript.
pub fn status(status: &Status) -> Color32 {
    match status {
        Status::Idle => IDLE,
        Status::Compacting(Compaction::Manual) => COMPACTING,
        Status::Compacting(Compaction::Auto) => COMPACTING_AUTO,
        Status::Busy | Status::Shell | Status::Question | Status::Waiting(_) | Status::Unknown(_) => BUSY,
    }
}
