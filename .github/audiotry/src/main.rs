//! Opens the default output again and again as BAE does (each time on a thread of its own that ends), silent, and says what
//! Windows answers. audiotry            the cases that need nobody
//!                 audiotry follow <s>  keeps one stream and opens another when it is lost, for <s> seconds, both ways
use cpal::traits::{DeviceTrait, HostTrait, StreamTrait};
use std::sync::{Arc, atomic::{AtomicBool, Ordering}, mpsc};
use std::time::{Duration, Instant};
use windows::Win32::System::Com::{COINIT_APARTMENTTHREADED, COINIT_MULTITHREADED, CoInitializeEx};

fn enumerate() -> usize {
    let host = cpal::default_host();
    let _ = host.default_output_device().and_then(|d| d.id().ok());
    host.output_devices().map(|d| d.filter(|d| d.default_output_config().is_ok()).count()).unwrap_or(0)
}
fn open(lost: Arc<AtomicBool>) -> Result<cpal::Stream, String> {
    let host = cpal::default_host();
    let d = host.default_output_device().ok_or("no default device")?;
    let c = d.default_output_config().map_err(|e| format!("config: {e}"))?;
    let s = d.build_output_stream::<f32, _, _>(c.config(), |o: &mut [f32], _| o.fill(0.0), move |e| { println!("    told: {e} [{:?}]", e.kind()); lost.store(true, Ordering::Relaxed); }, None).map_err(|e| format!("stream: {e}"))?;
    s.play().map_err(|e| format!("play: {e}"))?;
    Ok(s)
}
/// On a new thread, as `bae-audio-device` is: its COM apartment goes with it.
fn on_new<T: Send + 'static>(f: impl FnOnce() -> T + Send + 'static) -> T { std::thread::spawn(f).join().unwrap() }
fn say(what: &str, r: &Result<cpal::Stream, String>) { println!("  {what}: {}", match r { Ok(_) => "ok".into(), Err(e) => format!("FAILED {e}") }); }
type Job = Box<dyn FnOnce() + Send>;
fn worker() -> mpsc::Sender<Job> { let (tx, rx) = mpsc::channel::<Job>(); std::thread::spawn(move || { let _ = unsafe { CoInitializeEx(None, COINIT_MULTITHREADED) }; for j in rx { j() } }); tx }
fn on<T: Send + 'static>(w: &mpsc::Sender<Job>, f: impl FnOnce() -> T + Send + 'static) -> T { let (tx, rx) = mpsc::channel(); w.send(Box::new(move || { let _ = tx.send(f()); })).unwrap(); rx.recv().unwrap() }

unsafe extern "system" fn single(_: windows::Win32::System::Threading::PTP_CALLBACK_INSTANCE, _: *mut core::ffi::c_void) {
    // What cpal's `com_initialized` does on whatever thread Windows tells it about a device from.
    let _ = unsafe { CoInitializeEx(None, COINIT_APARTMENTTHREADED) }; std::thread::sleep(Duration::from_millis(60));
}
fn spoil(n: usize) { for _ in 0..n { unsafe { windows::Win32::System::Threading::TrySubmitThreadpoolCallback(Some(single), None, None).unwrap() }; } std::thread::sleep(Duration::from_millis(250)); }
fn by_name() -> Result<cpal::Stream, String> { let host = cpal::default_host(); let d = host.default_output_device().ok_or("no default".to_owned())?; let id = d.id().map_err(|e| e.to_string())?; let d = host.device_by_id(&id).ok_or("not by id".to_owned())?; let c = d.default_output_config().map_err(|e| format!("config: {e}"))?; d.build_output_stream::<f32, _, _>(c.config(), |o: &mut [f32], _| o.fill(0.0), |_| {}, None).map_err(|e| format!("stream: {e}")) }

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let l = || Arc::new(AtomicBool::new(false));
    let which = a.get(1).map(String::as_str).unwrap_or("all");
    if which == "all" {
        // Each case in a process of its own: cpal's enumerator is made once.
        for c in ["plain", "enumerated", "sta-main", "mta-main", "kept", "worker"] { println!("{c}"); let o = std::process::Command::new(&a[0]).arg(c).output().unwrap(); print!("{}{}", String::from_utf8_lossy(&o.stdout), String::from_utf8_lossy(&o.stderr)); if !o.status.success() { println!("  ended with {:?}", o.status.code()); } }
        return;
    }
    if which == "sta-main" || which == "follow" { let _ = unsafe { windows::Win32::System::Ole::OleInitialize(None) }; }
    if which == "mta-main" { let _ = unsafe { CoInitializeEx(None, COINIT_MULTITHREADED) }; }
    if which == "pool" {
        let w = worker();
        say("before", &on_new(|| open(Arc::new(AtomicBool::new(false)))));
        for n in [1, 2, 4, 8] {
            spoil(n); println!("  {n} threads of the system's pool made single-threaded");
            for i in 1..=3 { say(&format!("  opening {i}"), &on_new(|| open(Arc::new(AtomicBool::new(false))))); }
            say("  from a multi-threaded worker", &on(&w, || open(Arc::new(AtomicBool::new(false)))));
            say("  the device by its name", &on_new(by_name));
        }
        for t in [5, 15, 30] { std::thread::sleep(Duration::from_secs(t)); say(&format!("{t} s later"), &on_new(|| open(Arc::new(AtomicBool::new(false))))); }
        return;
    }
    match which {
        "follow" => {
            let seconds: u64 = a.get(2).and_then(|s| s.parse().ok()).unwrap_or(60); let way = a.get(3).cloned().unwrap_or("threads".into()); let w = worker(); let begun = Instant::now(); let mut n = 0; let (mut lost_n, mut failed) = (0, 0);
            let mut go = |tell: &str| { let lost = l(); let k = lost.clone(); let r = if way == "worker" { on(&w, move || { enumerate(); open(k) }) } else { on_new(move || { enumerate(); open(k) }) }; n += 1; println!("{:6.1} s opening {n} {tell}: {}", begun.elapsed().as_secs_f32(), match &r { Ok(_) => "ok".to_owned(), Err(e) => format!("FAILED {e}") }); (r.ok(), lost) };
            let mut now = go("first");
            while begun.elapsed() < Duration::from_secs(seconds) {
                std::thread::sleep(Duration::from_millis(50));
                if now.0.is_some() && !now.1.load(Ordering::Relaxed) { continue; }
                lost_n += 1; now = go("again");
                if now.0.is_none() {
                    failed += 1;
                    let named = on_new(|| { let host = cpal::default_host(); let d = host.default_output_device().ok_or("no default".to_owned())?; let id = d.id().map_err(|e| e.to_string())?; let d = host.device_by_id(&id).ok_or("not by id".to_owned())?; let c = d.default_output_config().map_err(|e| format!("config: {e}"))?; d.build_output_stream::<f32, _, _>(c.config(), |o: &mut [f32], _| o.fill(0.0), |_| {}, None).map(drop).map_err(|e| format!("stream: {e}")) });
                    println!("         the device itself, by its name: {}", match named { Ok(()) => "ok".into(), Err(e) => format!("FAILED {e}") });
                    for t in 1..=12 { std::thread::sleep(Duration::from_millis(if t < 7 { 60 } else { 1000 })); now = go(&format!("try {t}")); if now.0.is_some() { break; } }
                }
            }
            println!("lost {lost_n} times, the first opening after it failed {failed} times");
        }
        "worker" => { let w = worker(); for i in 1..=3 { let r = on(&w, move || { enumerate(); open(Arc::new(AtomicBool::new(false))) }); say(&format!("opening {i}"), &r); std::thread::sleep(Duration::from_millis(400)); } }
        "kept" => { let mut all = Vec::new(); for i in 1..=3 { let r = on_new(move || { enumerate(); open(Arc::new(AtomicBool::new(false))) }); say(&format!("opening {i}, the others kept"), &r); all.push(r); std::thread::sleep(Duration::from_millis(400)); } }
        other => { let many = other != "plain"; for i in 1..=3 { let r = on_new(move || { if many { enumerate(); } open(Arc::new(AtomicBool::new(false))) }); say(&format!("opening {i}"), &r); std::thread::sleep(Duration::from_millis(400)); } if other == "sta-main" { let r = open(l()); say("on the window's thread", &r); let r = on_new(|| { let _ = unsafe { CoInitializeEx(None, COINIT_APARTMENTTHREADED) }; open(Arc::new(AtomicBool::new(false))) }); say("a new thread, single", &r); } }
    }
}
