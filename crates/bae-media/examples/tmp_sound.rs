//! Temporary: how much of what is played is the tone of 440 Hz that is in every file.
use bae_media::audio::{AudioSource, FileAudio, unread_sound};
fn one(p: &std::path::Path) -> String {
    let mut a = match FileAudio::open(p) { Ok(a) => a, Err(e) => return format!("NONE {}{}", e.to_string().replace('\n', " ").chars().take(110).collect::<String>(), unread_sound(p).map_or(String::new(), |u| format!(" [says {:?} component {}]", u.kind, u.needs_component))) };
    let i = a.info().clone(); let b = match a.read(0, 40000) { Ok(b) => b, Err(e) => return format!("NONE read: {e}") };
    let c = usize::from(b.channels.max(1)); let n = b.samples.len() / c; if n == 0 { return format!("EMPTY {} {} Hz {} ch, says {:?} frames", i.codec, i.sample_rate, i.channels, i.frame_count); }
    let (mut s, mut co, mut e, mut peak) = (0f64, 0f64, 0f64, 0f64);
    let loud = (0..c).max_by_key(|ch| ((0..n).map(|k| f64::from(b.samples[k * c + ch]).powi(2)).sum::<f64>() * 1e6) as u64).unwrap_or(0); for k in 0..n { let v = f64::from(b.samples[k * c + loud]); let w = k as f64 * 440. * std::f64::consts::TAU / f64::from(b.sample_rate); s += v * w.sin(); co += v * w.cos(); e += v * v; peak = peak.max(v.abs()); }
    let tone = if e > 0. { 2. * (s * s + co * co) / (n as f64 * e) } else { 0. }; let rms = (e / n as f64).sqrt();
    let word = if rms < 1e-4 { "SILENT" } else if tone > 0.8 { "OK" } else { "NOISE" };
    format!("{word} {} {} Hz {} ch, {} of {:?} frames, level {rms:.3} peak {peak:.2} tone {:.0} %", i.codec, i.sample_rate, i.channels, n, i.frame_count, tone * 100.)
}
fn main() {
    let mut all: Vec<_> = std::fs::read_dir(std::env::args().nth(1).unwrap()).unwrap().map(|e| e.unwrap().path()).collect(); all.sort();
    let round = |what: &str| { println!("#### {what}"); for p in &all { println!("{} => {}", p.file_name().unwrap().to_string_lossy(), one(p)); } };
    round(if bae_media::component::installed() { "with" } else { "without" });
    #[cfg(all(windows, target_arch = "x86_64"))]
    { println!("install: {:?}", bae_media::component::install(&bae_media::component::Progress::default())); round("with, after installing"); }
}
