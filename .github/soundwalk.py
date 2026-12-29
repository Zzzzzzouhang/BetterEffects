"""The real BAE plays a tone while the system's output is changed under it (Windows, two virtual devices, nobody at the computer).
soundwalk.py <bae.exe> <out>: what comes out of the cable is recorded all the time; where it is silent is said."""
import math, os, struct, subprocess, sys, threading, time, wave
sys.path.insert(0, os.path.join(os.getcwd(), "tools", "windows"))
import numpy as np, sounddevice as sd
from bae_window import U, Bae, HOME_NEW_PROJECT, click, press, until
exe, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
say = lambda *a: print(*a, flush=True)
def ps(text): r = subprocess.run(["pwsh", "-NoProfile", "-c", "Import-Module AudioDeviceCmdlets; " + text], capture_output=True, text=True); return (r.stdout + r.stderr[:300]).strip()
tone = os.path.join(out, "tone.wav")
with wave.open(tone, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(b"".join(struct.pack("<hh", *(int(12000 * math.sin(2 * math.pi * 440 * i / 48000)),) * 2) for i in range(48000 * 150)))
ends = [l.split("|") for l in ps("Get-AudioDevice -List | ? Type -eq Playback | % { \"$($_.ID)|$($_.Default)|$($_.Name)\" }").splitlines() if "|" in l]; say("outputs", ends)
first = next(e for e in ends if e[1] == "True"); other = next((e for e in ends if e[1] != "True"), None)
bae = Bae(exe, out, {"general.show_home_screen": False} if False else None, log="info"); until(bae.endpoint, 60, "endpoint"); time.sleep(6); bae.front(); click(*bae.at_points(HOME_NEW_PROJECT)); time.sleep(4)
say(bae.tool("script_run", source='var f = app.project.importFile(new ImportOptions(new File("%s"))); var c = app.project.items.addComp("Tone", 320, 180, 1, 140, 25); c.layers.add(f); c.openInViewer(); f.name + " " + f.hasAudio + " " + f.duration;' % tone.replace("\\", "/"))[:200])
bae.prepared(200); time.sleep(2); bae.front(); bae.shot("ready")
def freeze(name):
    """Holds the threads of BAE with this name: what they do stops, and nobody is told."""
    import ctypes as C; from ctypes import wintypes as W; K = C.WinDLL("kernel32"); done = []
    class E(C.Structure): _fields_ = [(n, W.DWORD) for n in ("size", "use", "id", "pid", "pri", "delta", "flags")]
    K.CreateToolhelp32Snapshot.restype = K.OpenThread.restype = W.HANDLE; K.Thread32First.argtypes = K.Thread32Next.argtypes = [W.HANDLE, C.POINTER(E)]; K.GetThreadDescription.argtypes = [W.HANDLE, C.POINTER(C.c_wchar_p)]; K.SuspendThread.argtypes = [W.HANDLE]
    snap = K.CreateToolhelp32Snapshot(4, 0); e = E(C.sizeof(E)); ok = K.Thread32First(snap, C.byref(e))
    while ok:
        if e.pid == bae.process.pid:
            h = K.OpenThread(0x0802, False, e.id); t = C.c_wchar_p()
            if h and K.GetThreadDescription(h, C.byref(t)) >= 0 and t.value and name in t.value: done.append((t.value, K.SuspendThread(h)))
        ok = K.Thread32Next(snap, C.byref(e))
    say("   held:", done)
heard, begun = [], [0.0]
name = next(i for i, d in enumerate(sd.query_devices()) if "CABLE Output" in d["name"] and d["max_input_channels"] > 0); rate = int(sd.query_devices(name)["default_samplerate"])
def take(data, frames, when, status): heard.append((time.time() - begun[0], float(np.sqrt(np.mean(np.square(data))))))
U.GetKeyState(0x90) & 1 or press(0x90); time.sleep(.5); say("NumLock", U.GetKeyState(0x90) & 1)
stream = sd.InputStream(device=name, channels=1, samplerate=rate, blocksize=rate // 20, callback=take); begun[0] = time.time(); stream.start(); events = []
def do(what, run): t = time.time() - begun[0]; run(); events.append((t, what)); say(f"{t:5.1f} s {what} (done {time.time() - begun[0]:.1f})")
def wait(t):
    while time.time() - begun[0] < t: time.sleep(.05)
wait(2); do("play (numpad ., sound only)", lambda: press(0x6E)); wait(16)
if other: do("another default output", lambda: ps(f"Set-AudioDevice -ID '{other[0]}' | Out-Null")); wait(26); do("the first is the default again", lambda: ps(f"Set-AudioDevice -ID '{first[0]}' | Out-Null")); wait(36)
end = "Get-PnpDevice -Class AudioEndpoint | ? InstanceId -match '%s' | " % first[0].split(".")[-1].strip("{}")
do("the output is switched off", lambda: ps(end + "Disable-PnpDevice -Confirm:$false")); wait(46); do("and on again", lambda: ps(end + f"Enable-PnpDevice -Confirm:$false; Start-Sleep 1; Set-AudioDevice -ID '{first[0]}' | Out-Null")); wait(56)
do("stopped (numpad ., sound only)", lambda: press(0x6E)); wait(58.5); do("played again (numpad ., sound only)", lambda: press(0x6E)); wait(66); do("the device's thread is held: no sound, no error", lambda: freeze("cpal")); wait(80); stream.stop(); bae.shot("end"); press(0x6E)
loud = [(t, r > .01) for t, r in heard]; say("heard", len(heard), "pieces of 50 ms"); runs = []
for t, on in loud:
    if not runs or runs[-1][0] != on: runs.append([on, t, t])
    runs[-1][2] = t
for on, a, b in runs: say(f"  {a:5.1f} to {b:5.1f} s {'sound' if on else 'SILENT'}")
with open(bae.log.name, encoding="utf-8", errors="replace") as log:
    for l in log:
        if "udio" in l and ("WARN" in l or "ERROR" in l): say("log:", l.strip()[:230])
bae.process.kill()
