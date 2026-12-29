"""What Ctrl+Insert does in the real BAE's window as programs that copy the selected text send it: the key's code with the number pad's scan code."""
import ctypes as C, os, sys, time
sys.path.insert(0, os.path.join(os.getcwd(), "tools", "windows"))
from bae_window import Bae, HOME_NEW_PROJECT, NEW_COMP, OPEN_FIRST_COMP, Input, Key, U, click, press, until
exe, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
say = lambda *a: print(*a, flush=True)
def send(vk, up, scan=None, extended=False):
    one = Input(1, Key(vk, U.MapVirtualKeyW(vk, 0) if scan is None else scan, (2 if up else 0) | (1 if extended else 0), 0, 0)); assert U.SendInput(1, C.byref(one), C.sizeof(one)) == 1; time.sleep(.03)
def chord(name, vk, scan, extended):
    send(0x11, False); send(vk, False, scan, extended); send(vk, True, scan, extended); send(0x11, True)
    d = until(bae.dialog, 9, None); t = C.create_unicode_buffer(200)
    if d: U.GetWindowTextW(d, t, 200); bae.shot(name.replace(" ", "_").replace("+", "_"))
    say(f"{name}: {'a window comes: ' + repr(t.value) if d else 'nothing comes'}")
    if d: press(0x1B); time.sleep(2)
def numlock(on):
    if bool(U.GetKeyState(0x90) & 1) != on: send(0x90, False, None, True); send(0x90, True, None, True); time.sleep(.5)
    return bool(U.GetKeyState(0x90) & 1)
bae = Bae(exe, out, None, log="info"); until(bae.endpoint, 60, "endpoint"); time.sleep(6); bae.front(); click(*bae.at_points(HOME_NEW_PROJECT)); time.sleep(4)
say(bae.tool("script_run", source=NEW_COMP)[:120]); say(bae.tool("script_run", source=OPEN_FIRST_COMP)[:80]); bae.prepared(200); bae.front(); time.sleep(2); bae.shot("ready")
for on in (True, False):
    import subprocess
    say("== NumLock wanted", on, "is", numlock(on))
    chord(f"Ctrl+Insert as the key itself numlock {on}", 0x2D, 0x52, True)
    chord(f"Ctrl+Insert with the pad's scan code numlock {on}", 0x2D, 0x52, False)
    chord(f"Ctrl+Insert without a scan code numlock {on}", 0x2D, 0, False)
    chord(f"Ctrl+Numpad 0 numlock {on}", 0x60, 0x52, False)
    chord(f"Ctrl+C numlock {on}", 0x43, None, False)
    import json
    at = lambda: json.loads(bae.tool("selection_get"))["time_seconds"]
    was = at(); send(0x60 if on else 0x2D, False, 0x52); send(0x60 if on else 0x2D, True, 0x52); time.sleep(6); now = at(); press(0x1B); time.sleep(1)
    say(f"numpad 0 alone numlock {on}: {'it plays' if now != was else 'nothing plays'} ({was} to {now})"); bae.tool("script_run", source="app.project.activeItem.time = 0; 1"); time.sleep(2)
bae.process.kill()
