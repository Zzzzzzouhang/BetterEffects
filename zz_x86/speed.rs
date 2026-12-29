// Old and new encoder on this processor: ms a frame of 4K with one thread, and whether the bytes are the same.
#[path = "old_mod.rs"] mod old;
#[path = "new_mod.rs"] mod new;
fn picture(w: usize, h: usize) -> Vec<u8> {
    let (mut seed, mut run, mut a) = (1_u64, 0, 0_u16);
    let mut out = Vec::with_capacity(w * h * 8);
    for i in 0..w * h {
        let (x, y) = ((i % w) as f32, (i / w) as f32);
        for c in 0..3 {
            seed = seed.wrapping_mul(6_364_136_223_846_793_005).wrapping_add(1);
            let wave = ((x * 0.011 + y * 0.007 + c as f32) * (1.0 + 0.3 * c as f32)).sin();
            let grain = (seed >> 40) as u16 as f32 / 65535.0 - 0.5;
            out.extend((((0.5 + 0.4 * wave + 0.03 * grain) * 65535.0) as u16).to_ne_bytes());
        }
        if run == 0 { run = 1 + (seed >> 50) as usize % 300; a = (seed >> 30) as u16; }
        run -= 1; out.extend(a.to_ne_bytes());
    }
    out
}
macro_rules! time { ($m:ident, $p:ident, $alpha:expr, $data:expr) => {{ use $m::encode::*;
    let movie = Movie { profile: &$p, width: 3840, height: 2160, alpha: $alpha, luma_weights: (0.2126, 0.0722), color: [1, 1, 1], rate: (25, 1) };
    let mut best = f64::MAX; let mut out = Vec::new();
    for _ in 0..4 { let t = std::time::Instant::now(); out = encode(&movie, $data, 1); best = best.min(t.elapsed().as_secs_f64() * 1e3); }
    (best, out) }} }
fn main() {
    let data = picture(3840, 2160);
    println!("{} threads", std::thread::available_parallelism().unwrap());
    #[cfg(target_arch = "x86_64")] println!("avx2 {}", is_x86_feature_detected!("avx2"));
    let t = std::time::Instant::now(); let copy = data.clone(); println!("copying a frame {:.1} ms {}", t.elapsed().as_secs_f64() * 1e3, copy.len());
    macro_rules! both { ($p:ident, $alpha:expr) => {{ let (a, x) = time!(old, $p, $alpha, &data); let (b, y) = time!(new, $p, $alpha, &data);
        println!("{} alpha {}: old {a:.0} ms, new {b:.0} ms, {}; {:.0} Mbit/s at 25", stringify!($p), $alpha, if x == y { "the same bytes" } else { "OTHER BYTES" }, x.len() as f64 * 200.0 / 1e6); }} }
    both!(PROXY, false); both!(STANDARD, false); both!(HQ, false); both!(P4444, false); both!(P4444, true); both!(P4444_XQ, true);
}
