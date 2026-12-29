//! Temporary: what becomes of every file in a folder.
use bae_media::{FrameRequest, MediaFormats, OpenOptions, audio::{AudioSource, FileAudio, unread_sound}};
fn one(path: &std::path::Path) -> String {
    let formats = MediaFormats::builtin();
    let mut line = match formats.open(path, &OpenOptions::default()) {
        Err(e) => format!("picture: {e}"),
        Ok(mut s) => {
            let i = s.info().clone();
            let v = i.video.clone();
            let head = v.map_or("no picture".into(), |v| format!("{} {}x{} {} frames {:?} alpha {:?}{}", v.codec, v.width, v.height, v.bit_depth, v.frame_count, v.alpha, if v.alpha_unlabeled { " (unlabelled)" } else { "" }));
            let n = i.video.as_ref().and_then(|v| v.frame_count).unwrap_or(1).min(4) as i64 - 1;
            let pic = match s.decode_cpu(&FrameRequest::new(n.max(0))) {
                Err(e) => format!("DECODE FAILS {e}"),
                Ok(f) => { let mut m = [0f64; 4]; let (w, h) = (f.width.min(64), f.height.min(48)); for y in 0..h { for x in 0..w { let p = f.pixel_f32(x * f.width / w, y * f.height / h); for k in 0..4 { m[k] += f64::from(p[k]); } } } let t = f64::from(w * h); format!("mean {:.0} {:.0} {:.0} {:.0}", m[0] / t * 255., m[1] / t * 255., m[2] / t * 255., m[3] / t * 255.) }
            };
            format!("{:?} {head} | {pic}", i.kind)
        }
    };
    let sound = match FileAudio::open(path) { Err(e) => format!("sound: {}", e.to_string().replace('\n', " ")), Ok(mut a) => { let i = a.info().clone(); let r = a.read(0, 24000); match r { Err(e) => format!("sound FAILS {e}"), Ok(b) => { let e = b.samples.iter().map(|s| f64::from(*s) * f64::from(*s)).sum::<f64>() / b.samples.len().max(1) as f64; format!("sound {} Hz {} ch level {:.3}", i.sample_rate, i.channels, e.sqrt()) } } } };
    line += &format!(" || {sound}");
    if let Some(u) = unread_sound(path) { line += &format!(" [says: {} component {}]", u.kind, u.needs_component); }
    line
}
fn main() {
    let dir = std::env::args().nth(1).unwrap();
    let mut all: Vec<_> = std::fs::read_dir(dir).unwrap().map(|e| e.unwrap().path()).collect(); all.sort();
    let round = |what: &str| { println!("#### {what}"); for p in &all { println!("{} => {}", p.file_name().unwrap().to_string_lossy(), one(p).replace('\n', " ")); } };
    round(if bae_media::component::installed() { "with the component" } else { "without the component" });
    #[cfg(all(windows, target_arch = "x86_64"))]
    { let p = bae_media::component::Progress::default(); println!("install: {:?}", bae_media::component::install(&p)); round("with the component, after installing"); }
}
