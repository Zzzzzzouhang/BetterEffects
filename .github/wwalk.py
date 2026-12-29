"""The small fixes of 0.2.7 walked in BAE's real window with real keys and a real pointer (GitHub's Windows).
smallwalk.py bae.exe out files|panels"""
import json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.join(os.getcwd(), "tools", "windows"))
import use_mouse as m
from bae_window import HOME_NEW_PROJECT, Bae, U, click, until, write
from press_keys import Panels, press
from PIL import Image, ImageGrab
exe, out, part = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3]
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.makedirs(out, exist_ok=True)
say = lambda *a: print(*a, flush=True)
FILES = os.path.join(out, "files")
def png(path, color, size=(160, 120)):
    os.makedirs(os.path.dirname(path), exist_ok=True); Image.new("RGB", size, color).save(path)
png(f"{FILES}/alone/lone_0007.png", (255, 140, 0))
for i in (1, 2, 3): png(f"{FILES}/several/walk_000{i}.png", (60 * i, 200, 80))
picture = os.path.join(out, "picture.png"); png(picture, (255, 140, 0), (120, 90))
ITEMS = """var s = []; for (var i = 1; i <= app.project.numItems; i++) { var it = app.project.item(i);
if (it.mainSource && it.mainSource.file && it.name != "Picture") s.push(it.name + ": " + (it.mainSource.isStill ? "a still" : "a film of " + it.duration.toFixed(3) + " s, " + Math.round(it.duration * it.frameRate) + " frames")); }
s.length ? s.join(" / ") : "no new item";"""
LAYERS = """var c = null, s = []; for (var i = 1; i <= app.project.numItems; i++) if (app.project.item(i).name == "MOUSE") c = app.project.item(i);
for (var i = 1; i <= c.numLayers; i++) s.push(c.layer(i).name + " " + c.layer(i).inPoint.toFixed(2) + " to " + c.layer(i).outPoint.toFixed(2) + (c.layer(i).selected ? " *" : "")); s.join(" / ");"""
def start(name, settings={}):
    folder = os.path.join(out, name); os.makedirs(folder, exist_ok=True)
    bae = Bae(exe, folder, {"previews.cache_frames_when_idle": False, **settings}, os.environ.get("WALKLOG", "info"))
    until(bae.endpoint, 60, "endpoint"); time.sleep(6); bae.front(); click(*bae.at_points(HOME_NEW_PROJECT)); time.sleep(4)
    bae.prepared(200); bae.front(); d = m.Mouse(bae, picture); d.scene(); until(lambda: d.rects("“Blue” · Duration Bar$"), 30, "layer"); d.ready(); d.pace()
    return bae, d
def told(d, source):
    text = d.script(source)
    try: return json.loads(text)["output"]["result"]
    except (ValueError, KeyError): return text[:300]
def step(d, name, do):
    say("==", name); began = time.time()
    try: do()
    except Exception as e: say("   went wrong:", repr(e)[:400]); d.bae.shot("wrong_" + re.sub(r"\W+", "_", name)[:50])
    say(f"   ({time.time() - began:.0f} s)")
def fresh(d):
    press("Esc"); d.scene(); until(lambda: d.rects("“Blue” · Duration Bar$"), 30, "layer"); d.ready()
def bring(d, folder, name, to):
    """Drags `name` out of the Explorer's window of `folder` to `to`."""
    subprocess.Popen(["explorer.exe", folder.replace("/", "\\")]); ex = until(lambda: U.FindWindowW("CabinetWClass", None), 30, "Explorer")
    U.MoveWindow(ex, 1100, 100, 780, 420, True); U.SetWindowPos(ex, -1, 0, 0, 0, 0, 3); time.sleep(2)
    try:
        _, l, t, r, b = until(lambda: [x for x in Panels(ex).read() if x[0].startswith(name)], 20, name)[-1]
        d.hand.drag(((l + r) / 2, (t + b) / 2), to, hold=1.0); time.sleep(2)
    finally: U.PostMessageW(ex, 0x10, 0, 0); time.sleep(1)
    d.settle(3)
def drop(d, folder, name, to, shot):
    bring(d, f"{FILES}/{folder}", name, to); d.bae.shot(shot); say("   project:", told(d, ITEMS)); say("   layers:", told(d, LAYERS))
def ends(d, layer):
    """Its end dragged 100 to the left, and 300 to the right again: how far does it go?"""
    layer = told(d, LAYERS).split(" / ")[0].split(" 0.")[0]
    for by in (-100, 300):
        l, t, r, b = d.bar(layer); d.hand.drag((r - 2, (t + b) / 2), (min(r - 2 + by, 1590), (t + b) / 2)); d.settle(3)
        say(f"   its end dragged by {by}:", [x for x in told(d, LAYERS).split(" / ") if x.startswith(layer)])
def boxes(window):
    """The check boxes of a window: name, ticked, can be clicked."""
    a = Panels(window); found = a.a.ElementFromHandle(window).FindAll(4, a.a.CreatePropertyCondition(30003, 50002))
    return [(e.CurrentName, bool(e.GetCurrentPropertyValue(30086)), bool(e.CurrentIsEnabled)) for e in (found.GetElement(i) for i in range(found.Length))]
def panel(d, folder, names, shot, then=None):
    """Import…, the files clicked in the system's window; what its check boxes say; `then`: Enter for Import."""
    d.hand.click(d.row("Folder")); press("Ctrl+I"); w = until(d.bae.dialog, 40, "window"); assert w; time.sleep(2)
    write(f"{FILES}/{folder}".replace("/", "\\")); press("Enter"); time.sleep(3)
    for i, n in enumerate(names):
        _, l, t, r, b = until(lambda: [x for x in Panels(w).read() if x[0].startswith(n)], 20, n)[0]
        d.hand.click(((l + r) / 2, (t + b) / 2), keys=("Ctrl",) if i else ())
    time.sleep(1); d.bae.shot(shot); say("   chosen:", names, "| check boxes:", [b for b in boxes(w) if b[0]])
    press(then or "Esc"); time.sleep(3)
    if then: d.settle(3); say("   project:", told(d, ITEMS))
def files():
    bae, d = start("a")
    step(d, "lone_0007.png dropped into the composition", lambda: (drop(d, "alone", "lone_0007", d.comp(200, 150), "lone_dropped"), ends(d, "lone_0007.png"), bae.shot("lone_end")))
    fresh(d); step(d, "walk_0001.png of three dropped into the composition", lambda: (drop(d, "several", "walk_0001", d.comp(200, 150), "one_of_three"), ends(d, "walk_0001.png")))
    fresh(d); step(d, "walk_0002.png of three dropped into the Project panel", lambda: drop(d, "several", "walk_0002", (160, 600), "into_the_project"))
    fresh(d); step(d, "the folder of three dropped into the Project panel", lambda: drop(d, ".", "several", (160, 600), "a_folder"))
    fresh(d); step(d, "import panel: a lone picture", lambda: panel(d, "alone", ["lone_0007"], "panel_lone"))
    step(d, "import panel: two of three", lambda: panel(d, "several", ["walk_0001", "walk_0002"], "panel_two"))
    step(d, "import panel: one of three, Import", lambda: panel(d, "several", ["walk_0001"], "panel_one", "Enter"))
    bae.process.kill(); time.sleep(2)
    bae, d = start("b", {"import.still_footage_duration_mode": "fixed_duration", "import.still_footage_duration_timecode": "0:00:02:00"})
    step(d, "stills last 2 s in the preferences: lone_0007.png dropped into the composition", lambda: drop(d, "alone", "lone_0007", d.comp(200, 150), "two_seconds"))
    fresh(d); step(d, "the same with walk_0001.png of three", lambda: drop(d, "several", "walk_0001", d.comp(200, 150), "two_seconds_of_three")); bae.process.kill()
def panels():
    bae, d = start("c"); low = lambda: d.rect("^Timeline Layer List$")[3] - 8
    def area():
        l, t, r, b = d.rect("^Work Area$"); g = d.bar("Green"); press("Esc"); bae.shot("work_area")
        say(f"   the work area is named from {l} to {r}, the bar of a layer as long as the comp from {g[0]} to {g[2]}")
        ImageGrab.grab((1200, t - 40, 1600, int(g[3]) + 10)).resize((1600, (int(g[3]) + 50 - t) * 4), 0).save(os.path.join(bae.out, "work_area_end.png"))
    step(d, "the end of the work area", area)
    def trims(what, grab):
        def do():
            d.ready(); b = d.bar("Blue"); x = b[2] + 60; tops = [d.bar(n) for n in ("Green", "Red", "Words", "Blue")]
            d.hand.drag((x, low()), (x - 90, min(t[1] for t in tops) + 4)); d.settle(3); say("   framed:", told(d, LAYERS)); was = told(d, LAYERS)
            l, t, r, bo = d.bar("Blue"); y = (t + bo) / 2; at = grab(l, r); d.hand.drag((at, y), (at + (-70 if what == "out" else 50), y)); d.settle(3); bae.shot("several_" + what); say("   dragged:", told(d, LAYERS))
            press("Ctrl+Z"); d.settle(3); say("   one Ctrl+Z:", "as before" if told(d, LAYERS) == was else told(d, LAYERS))
        return do
    step(d, "a frame around the bars, then the end of one dragged", trims("out", lambda l, r: r - 2)); fresh(d)
    step(d, "a frame around the bars, then the start of one dragged", trims("in", lambda l, r: l + 1)); fresh(d)
    step(d, "a frame around the bars, then one moved", trims("move", lambda l, r: (l + r) / 2)); fresh(d)
    def folder(how, make):
        def do():
            d.hand.click((160, 640)); d.settle(2); make(); d.settle(2); bae.shot("folder_" + how); write("Clips"); time.sleep(1); bae.shot("folder_typed_" + how); press("Enter"); d.settle(2)
            say("   the project has:", told(d, 'var s = []; for (var i = 1; i <= app.project.numItems; i++) s.push(app.project.item(i).name); s.join(", ");'))
        return do
    step(d, "New Folder's button, then “Clips” typed and Enter", folder("button", lambda: d.hand.click(d.middle("^New Folder$", (0, 680, 330, 740))))); fresh(d)
    step(d, "Ctrl+Alt+Shift+N, then “Clips” typed and Enter", folder("key", lambda: press("Ctrl+Alt+Shift+N"))); fresh(d)
    step(d, "File ▸ New ▸ New Folder, then “Clips” typed and Enter", folder("menu", lambda: d.menu("File", "New", "New Folder"))); fresh(d)
    def close():
        told(d, 'var n = ["One", "Two", "Three"]; for (var i = 0; i < 3; i++) { var c = app.project.items.addComp(n[i], 200, 100, 1, 2, 25); c.layers.addNull(2); c.openInViewer(); } "open";'); d.settle(3)
        tabs = lambda: sorted({(x[1], x[0]) for x in d.panels.read() if re.match(r"^(Timeline|Composition)\b", x[0]) and x[2] < 800 and "List" not in x[0] and "Menu" not in x[0]})
        d.hand.click(((d.rect("^Timeline Layer List$")[0] + 60), low())); d.settle(2); bae.shot("tabs"); say("   tabs:", [t[1] for t in tabs()])
        for i in range(1, 4): press("Ctrl+W"); d.settle(3); bae.shot(f"closed_{i}"); say(f"   Ctrl+W {i}:", [t[1] for t in tabs()])
    step(d, "Ctrl+W in the Timeline with four comps open", close)
    def closed():
        fresh(d); d.hand.click(d.row("Folder")); was = {x[0] for x in d.panels.read()}; press("Ctrl+W"); time.sleep(3); bae.shot("closed_in_the_project"); say("   new on the screen:", sorted({x[0] for x in d.panels.read()} - was)[:20]); say("   panels gone:", sorted(was - {x[0] for x in d.panels.read()})[:20])
    step(d, "Ctrl+W in the Project panel", closed); bae.process.kill()
def solid():
    bae, d = start("s")
    places = {"Project": lambda: d.hand.click((160, 640)), "Timeline": lambda: d.hand.click(((d.rect("^Timeline Layer List$")[0] + 60), d.rect("^Timeline Layer List$")[3] - 8)), "Composition": lambda: d.hand.click(d.comp(200, 290)), "Composition's tab": lambda: d.hand.click(d.middle("^Composition MOUSE$", (321, 80, 1600, 125)))}
    for turn in (1, 2, 3):
        for name, go in places.items():
            def one():
                go(); d.settle(2); began = time.time(); press("Ctrl+Y"); there = until(lambda: [x[0] for x in d.panels.read() if "Solid Settings" in x[0]], 12, None)
                if turn == 1 or not there: bae.shot("ctrl_y_" + re.sub(r"\W", "_", name))
                say(f"   Ctrl+Y {turn}, the focus in {name}:", f"{there[0]} after {time.time() - began - 1:.1f} s" if there else "NOTHING came"); press("Esc"); d.settle(2)
                if [x for x in d.panels.read() if "Solid Settings" in x[0]]: say("   (still open after Esc)"); press("Esc"); time.sleep(2)
            step(d, f"Ctrl+Y {turn} {name}", one)
    say("solids and layers now:", told(d, LAYERS)); bae.process.kill()
def space():
    """Space held by a hand (the system sends it again every 30 ms), the picture dragged; the import window; the pins."""
    import threading
    bae, d = start("p"); told(d, 'app.project.activeItem.time = 0; 1'); key = m.VK["Space"]
    def state(): return json.loads(d.selection())["time_seconds"]
    def plays():
        a = state(); time.sleep(4); b = state(); return a != b
    def held(run, before=0.9):
        """Space down, repeats like a keyboard's until `run` is done."""
        stop = threading.Event()
        def again():
            time.sleep(.5)
            while not stop.is_set(): m.send(key, False)
        m.send(key, False); t = threading.Thread(target=again); t.start(); time.sleep(before)
        try: run()
        finally: stop.set(); t.join(); m.send(key, True)
    def one(playing):
        def do():
            d.hand.click(((d.rect("^Timeline Layer List$")[0] + 60), d.rect("^Timeline Layer List$")[3] - 8)); d.settle(2)
            if playing: press("Space"); time.sleep(2)
            t = state(); was = plays(); at = d.rect("^Composition$", m.VIEWER); c = ((at[0] + at[2]) / 2 + 250, (at[1] + at[3]) / 2 + 200)
            before = ImageGrab.grab(at); d.hand.go(c); held(lambda: d.hand.drag(c, (c[0] - 160, c[1] - 90)), 1.5); time.sleep(2)
            now = plays(); after = state(); bae.shot("space_playing" if playing else "space_stopped"); moved = m.__dict__.get("ImageChops")
            say(f"   it {'played' if was else 'stood'} before, {'plays' if now else 'stands'} after the drag; time {t} to {after}")
            if now: press("Space"); time.sleep(2); say("   Space once:", "it plays on" if plays() else "it stops")
        return do
    step(d, "stopped, Space held and the picture dragged", one(False))
    step(d, "playing, Space held and the picture dragged", one(True))
    def grid():
        shown = lambda: told(d, "1") and ImageGrab.grab(d.rect("^Composition$", m.VIEWER)).tobytes()
        d.hand.click(d.middle("^Composition MOUSE$", (321, 80, 1600, 125))); d.settle(3)
        for n in (1, 2, 3):
            a = shown(); m.send(0x11, False); m.send(m.VK["'"], False)
            for _ in range(6): m.send(m.VK["'"], False)
            m.send(m.VK["'"], True); m.send(0x11, True); d.settle(4); say(f"   the grid's key held {n}:", "the picture changed" if shown() != a else "as before")
        bae.shot("grid")
    step(d, "Ctrl+' (the grid) held three times: each time once", grid)
    def steps():
        a = state(); m.send(0x22, False)
        for _ in range(9): m.send(0x22, False)
        m.send(0x22, True); time.sleep(3); say(f"   Page Down, held for 10: {round((state() - a) * 25)} frames")
    step(d, "Page Down held", steps); fresh(d)
    def pins():
        for n, name in enumerate(("Position", "Starch", "Bend", "Advanced", "Overlap")):
            press("Ctrl+P"); d.settle(2); d.hand.go(d.comp(300, 80)); time.sleep(1.5); bae.shot(f"pin_{n}_{name}")
            class I(ctypes.Structure): _fields_ = [("size", ctypes.c_uint), ("flags", ctypes.c_uint), ("cursor", ctypes.c_void_p), ("x", ctypes.c_long), ("y", ctypes.c_long)]
            i = I(ctypes.sizeof(I)); U.GetCursorInfo(ctypes.byref(i)); U.LoadCursorW.restype = ctypes.c_void_p; U.LoadCursorW.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
            say(f"   {name}: the pointer is", "the sign for what cannot be done" if i.cursor == U.LoadCursorW(None, 32648) else "the arrow" if i.cursor == U.LoadCursorW(None, 32512) else "one of BAE's own")
    import ctypes
    step(d, "the Puppet tools over a layer", pins)
    def acceptable():
        folder = f"{FILES}/kinds"; os.makedirs(folder, exist_ok=True); names = [f"a.{e}" for e in ("fbx", "obj", "glb", "gltf", "json", "csv", "tsv", "mgjson", "ai", "pdf", "aep", "png", "txt", "exe")]
        for n in names: open(os.path.join(folder, n), "wb").write(b"x")
        d.hand.click(d.row("Folder")); press("Ctrl+I"); w = until(bae.dialog, 40, "window"); time.sleep(2); write(folder.replace("/", "\\")); press("Enter"); time.sleep(3); bae.shot("acceptable")
        import re as r; seen = {x[0] for x in Panels(w).read()}; types = [x for x in seen if r.search("File|Json|Text|Document|Object", x)]
        a = Panels(w); f = a.a.ElementFromHandle(w).FindAll(4, a.a.CreatePropertyCondition(30003, 50007)); say("   listed:", len([1 for i in range(f.Length)]), [f.GetElement(i).CurrentName for i in range(f.Length)]); press("Esc")
    step(d, "the import window's acceptable files", acceptable); bae.process.kill()
def black(box):
    """Where the comp's black ground is."""
    i = ImageGrab.grab(box).convert("RGB"); w, h = i.size; px = i.load()
    xs = [x for x in range(0, w, 2) for y in range(0, h, 8) if px[x, y] == (0, 0, 0)]; ys = [y for x in range(0, w, 8) for y in range(0, h, 2) if px[x, y] == (0, 0, 0)]
    return (min(xs), min(ys)) if xs and ys else None
def space2():
    """As many repeats as it takes for a key that counts each of them to end up wrong."""
    bae, d = start("q"); key = m.VK["Space"]; hand = d.hand
    def state(): return json.loads(d.selection())["time_seconds"]
    def plays():
        a = state(); time.sleep(5); return state() != a
    def one(playing, before, during):
        def do():
            told(d, 'app.project.activeItem.time = 0; 1'); hand.click(((d.rect("^Timeline Layer List$")[0] + 60), d.rect("^Timeline Layer List$")[3] - 8)); d.settle(2)
            if playing: press("Space"); time.sleep(2)
            at = d.rect("^Composition$", m.VIEWER); c = ((at[0] + at[2]) / 2 + 250, (at[1] + at[3]) / 2 + 200); t, was = state(), plays(); hand.go(c); time.sleep(1); inner = (at[0] + 6, at[1] + 6, at[2] - 6, at[3] - 40); stood = black(inner)
            m.send(key, False); time.sleep(.5)
            for _ in range(before): m.send(key, False)
            time.sleep(3 * m.Hand.frame); hand.press(); time.sleep(3 * m.Hand.frame)
            for i in range(during): hand.put(c[0] - 20 * (i + 1), c[1] - 10 * (i + 1)); m.send(key, False)
            time.sleep(3 * m.Hand.frame); hand.release(); time.sleep(.3); m.send(key, True); time.sleep(3); now = plays()
            say(f"   {'playing' if playing else 'stopped'} before ({was}), Space down with {before} repeats, the picture dragged with {during} more: {'plays' if now else 'stands'} afterwards, {'RIGHT' if now == playing else 'WRONG'}")
            d.settle(4); is_at = black(inner); say(f"      the picture was at {stood}, is at {is_at}: " + ("moved by " + str((is_at[0] - stood[0], is_at[1] - stood[1])) if stood and is_at else "?") + f", the hand went ({-20 * during}, {-10 * during})"); bae.shot("after_" + ("playing" if playing else "stopped"))
            if now: press("Space"); time.sleep(2)
            with open(bae.log.name, encoding="utf-8", errors="replace") as log: seen = [l.strip() for l in log if "viewer::input" in l or "motion.play" in l]
            for l in seen[-8:]: say("      log:", l[:760])
        return do
    for turn in (1, 2): step(d, f"stopped, {turn}", one(False, 10, 7)); step(d, f"playing, {turn}", one(True, 10, 8))
    bae.process.kill()
def alpha():
    at = os.path.join(os.getcwd(), ".github", "small-fixes-work", "ae", "names", "alpha_clean.aep"); said = []
    home = os.path.join(out, "cli"); os.makedirs(home, exist_ok=True)
    for k in range(6):
        to = os.path.join(home, f"frame{k}.png"); r = subprocess.run([exe, "render", at, "--comp", "C", "--frame", str(k), "-o", to, "--json"], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "BAE_HOME": home}, timeout=300)
        said.append(Image.open(to).convert("RGB").tobytes() if os.path.exists(to) else (r.stdout + r.stderr)[-300:])
    say("== the alphabetical sequence: frames exported 6, different from the one before:", [isinstance(b, bytes) and b != a for a, b in zip(said, said[1:])]); say([x for x in said if isinstance(x, str)][:2])
    folder = os.path.join(out, "w"); os.makedirs(folder, exist_ok=True); bae = Bae(exe, folder, {"previews.cache_frames_when_idle": False}, "info"); until(bae.endpoint, 60, "endpoint"); time.sleep(6); bae.prepared(200); bae.front(); d = m.Mouse(bae, picture); d.open(at)
    say("items:", told(d, 'var s = []; for (var i = 1; i <= app.project.numItems; i++) { var it = app.project.item(i); s.push(it.name + (it.frameRate ? " " + it.frameRate.toFixed(2) + " fps " + it.duration.toFixed(3) + " s" : "")); } s.join(" / ");'))
    for t in (0, 0.08, 0.2): told(d, f'for (var i = 1; i <= app.project.numItems; i++) {{ var c = app.project.item(i); if (c instanceof CompItem) {{ c.openInViewer(); c.time = {t}; }} }} "set";'); d.settle(8); bae.shot(f"at_{int(t * 100)}")
    bae.process.kill()
def cases(group):
    import gzip
    folder = os.path.join(out, "cases"); os.makedirs(folder, exist_ok=True); at = os.path.join(folder, "eyes.aep")
    open(at, "wb").write(gzip.decompress(open(SAMPLE, "rb").read()))
    r = subprocess.run([sys.executable, os.path.join("tools", "windows", "use_mouse.py"), exe, folder, at, "--only", group], capture_output=True, text=True, encoding="utf-8", errors="replace"); say(r.stdout[-60000:], r.stderr[-3000:])
SAMPLE = "crates/bae-interop-ae/tests/aep/eyes.aep.gz"
{"files": files, "panels": panels, "alpha": alpha, "solid": solid, "space": space, "space2": space2, "project": lambda: cases("project"), "timeline": lambda: cases("timeline")}[part]()
