//! An image pasted into a followed transcript's prompt (Ctrl+V of a
//! screenshot): saved as a PNG file, whose path pasted into the session's
//! prompt makes Claude Code attach the image.

use std::fs::{self, File};
use std::io::BufWriter;
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::sync::atomic::{AtomicU64, Ordering};

use eframe::egui::{ColorImage, Context, TextureHandle, TextureOptions};

/// The longest side of a thumbnail, in pixels: shown small beside Send and
/// up to 480 by 360 on hover. Under any GPU's texture limit, which a
/// full-page screenshot can pass.
const THUMB: usize = 512;

/// One image pasted into a prompt, until its message goes.
pub struct Pasted {
    /// Its thumbnail, at most `THUMB` pixels a side.
    pub tex: TextureHandle,
    /// Its PNG file, deleted with it.
    pub path: PathBuf,
    /// Its path was pasted into the session's prompt, where Claude Code
    /// holds the image; nothing confirms Claude Code took it.
    pub b_typed: bool,
}

impl Pasted {
    /// Saves `image` as a PNG file under %LOCALAPPDATA%\cagentmon\pasted, full
    /// size, with a thumbnail of it.
    /// shortcut: a file whose cagentmon was killed stays there; clear the folder by hand.
    pub fn new(ctx: &Context, image: Arc<ColorImage>) -> Result<Self, String> {
        static NEXT: AtomicU64 = AtomicU64::new(0);
        let dir = std::env::var_os("LOCALAPPDATA")
            .map_or_else(std::env::temp_dir, PathBuf::from)
            .join("cagentmon")
            .join("pasted");
        fs::create_dir_all(&dir).map_err(|e| format!("cannot create {}: {e}", dir.display()))?;
        let n = NEXT.fetch_add(1, Ordering::Relaxed);
        // the process id keeps two cagentmon windows apart
        let path = dir.join(format!("{}-{n}.png", std::process::id()));
        save_png(&image, &path).map_err(|e| format!("cannot save the image as {}: {e}", path.display()))?;
        let tex = ctx.load_texture(format!("pasted {n}"), thumbnail(&image, THUMB), TextureOptions::LINEAR);
        Ok(Pasted { tex, path, b_typed: false })
    }
}

impl Drop for Pasted {
    fn drop(&mut self) {
        // Claude Code reads it within seconds of its path's paste (ATTACHING), or never will
        _ = fs::remove_file(&self.path);
    }
}

/// `image` shrunk by a whole step, nearest pixel, to at most `max` pixels a side.
fn thumbnail(image: &ColorImage, max: usize) -> ColorImage {
    let [w, h] = image.size;
    let step = w.max(h).div_ceil(max).max(1);
    let size = [w.div_ceil(step), h.div_ceil(step)];
    let pixels = (0..size[1]).flat_map(|y| (0..size[0]).map(move |x| image.pixels[y * step * w + x * step])).collect();
    ColorImage::new(size, pixels)
}

/// Writes `image` to `path` as an 8-bit RGBA PNG.
fn save_png(image: &ColorImage, path: &Path) -> Result<(), png::EncodingError> {
    let [w, h] = image.size;
    let mut encoder = png::Encoder::new(BufWriter::new(File::create(path)?), w as u32, h as u32);
    encoder.set_color(png::ColorType::Rgba);
    encoder.set_depth(png::BitDepth::Eight);
    encoder.set_compression(png::Compression::Fast);
    let bytes: Vec<u8> = image.pixels.iter().flat_map(|c| c.to_srgba_unmultiplied()).collect();
    let mut writer = encoder.write_header()?;
    writer.write_image_data(&bytes)?;
    writer.finish()
}

#[cfg(test)]
mod tests {
    use super::*;
    use eframe::egui::Color32;

    #[test]
    fn a_pasted_image_is_a_png_file_until_dropped() {
        let ctx = Context::default();
        let image = ColorImage::new([2, 1], vec![Color32::RED, Color32::from_rgba_unmultiplied(255, 255, 255, 128)]);
        let p = Pasted::new(&ctx, Arc::new(image)).unwrap();
        let bytes = fs::read(&p.path).unwrap();
        assert_eq!(&bytes[..8], b"\x89PNG\r\n\x1a\n");
        let decoder = png::Decoder::new(std::io::Cursor::new(bytes));
        let mut reader = decoder.read_info().unwrap();
        let mut pixels = vec![0; reader.output_buffer_size().unwrap()];
        reader.next_frame(&mut pixels).unwrap();
        // straight alpha, as a PNG holds it
        assert_eq!(pixels, [255, 0, 0, 255, 255, 255, 255, 128]);
        let path = p.path.clone();
        drop(p);
        assert!(!path.exists());
    }

    #[test]
    fn a_thumbnail_fits_its_bound_and_keeps_its_shape() {
        // a full-page screenshot, taller than many GPUs' texture limit
        let tall = ColorImage::new([100, 20000], vec![Color32::BLUE; 100 * 20000]);
        let t = thumbnail(&tall, THUMB);
        assert_eq!(t.size, [3, 500]);
        assert_eq!(t.pixels.len(), 3 * 500);
        let small = ColorImage::new([2, 1], vec![Color32::RED, Color32::GREEN]);
        assert_eq!(thumbnail(&small, THUMB).pixels, small.pixels);
    }
}
