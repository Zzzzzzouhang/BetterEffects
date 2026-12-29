"""Windows, menus and floating panels over docked extension panels, in the real BAE on a Mac.

    python3 tools/mac/docked_panel.py path/to/BAE.app out_folder [--restored]

What tools/windows/docked_panel.py does on Windows, as far as a script gets on a Mac: one extension panel is docked on
the left, one on the right, then the left one in the middle, where dialogs come. While a window is open a page misses
what lies over it and nothing else; afterwards it is as it was, takes a click and what is typed. Needs Pillow. Takes
the keyboard and the pointer, and quits BAE: only for a computer nobody uses.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "windows"))
from extension_pages import FIELD, changed, make, where  # noqa: E402

SIDE = 260
COLORS = {"green": (0, 255, 0), "blue": (0, 0, 255), "red": (255, 0, 0)}
KEYS = {"a": 0, "q": 12, "v": 9, "n": 45, "o": 31, ",": 43, "esc": 53}
EVENTS = """
ObjC.import("CoreGraphics");
function mouse(kind, x, y, button) { $.CGEventPost(0, $.CGEventCreateMouseEvent(null, kind, {x: x, y: y}, button || 0)); delay(0.05); }
function key(code, flags) { for (const down of [true, false]) { const e = $.CGEventCreateKeyboardEvent(null, code, down); $.CGEventSetFlags(e, flags || 0); $.CGEventPost(0, e); delay(0.05); } }
"""


def until(there, seconds, every=0.4):
    end = time.time() + seconds
    while time.time() < end:
        found = there()
        if found:
            return found
        time.sleep(every)
    return None


def osa(text, language="JavaScript"):
    done = subprocess.run(["osascript", "-l", language, "-e", text], capture_output=True, text=True)
    if done.returncode:
        print("osascript:", done.stderr.strip()[:300], flush=True)
    return done.stdout.strip()


def click(x, y, right=False):
    down, up, button = (3, 4, 1) if right else (1, 2, 0)
    osa(EVENTS + f"mouse(5, {x}, {y}); mouse({down}, {x}, {y}, {button}); mouse({up}, {x}, {y}, {button});")
    time.sleep(0.4)


def drag(start, end):
    steps = "".join(f"mouse(6, {start[0] + (end[0] - start[0]) * i / 20}, {start[1] + (end[1] - start[1]) * i / 20});" for i in range(1, 21))
    osa(EVENTS + f"mouse(5, {start[0]}, {start[1]}); mouse(1, {start[0]}, {start[1]}); delay(0.4); {steps} delay(1); mouse(2, {end[0]}, {end[1]});")
    time.sleep(2)


def key(name, command=False):
    osa(EVENTS + f"key({KEYS[name]}, {0x100000 if command else 0});")
    time.sleep(0.4)


def menu(*path):
    """Clicks through the menu bar, which is the system's here."""
    item = f'menu item "{path[-1]}"'
    for name in reversed(path[1:-1]):
        item += f' of menu 1 of menu item "{name}"'
    return osa(f'tell application "System Events" to tell (first process whose name is "bae" or name is "BAE") to click {item} of menu 1 of menu bar item "{path[0]}" of menu bar 1', "AppleScript")


class Test:
    def __init__(self, app, out, restored):
        from PIL import Image

        self.image, self.out, self.shots, self.failed, self.table = Image, out, 0, 0, []
        home = os.path.join(out, "home")
        shutil.rmtree(home, ignore_errors=True)
        os.makedirs(os.path.join(home, "config"))
        self.folder = make(home, COLORS, FIELD, SIDE)
        with open(os.path.join(home, "config", "preferences.json"), "w") as file:
            json.dump({"kind": "bae-preferences", "version": 1, "data": {"startup_repair.enable_home_screen": False}}, file)
        subprocess.run(["defaults", "write", "com.adobe.CSXS.12", "PlayerDebugMode", "1"], check=True)
        log = open(os.path.join(out, "bae.txt"), "wb")
        self.bae = subprocess.Popen([os.path.join(app, "Contents", "MacOS", "bae"), "--log", "info"], stdout=log, stderr=log, env={**os.environ, "BAE_HOME": home})
        self.width, self.height = [int(v) for v in osa('ObjC.import("AppKit"); const f = $.NSScreen.mainScreen.frame.size; f.width + " " + f.height').split()]
        time.sleep(25)
        size = (int(self.width * 0.9), int(self.height * 0.8)) if restored else (self.width, self.height - 30)
        osa(f'tell application "System Events" to tell (first process whose name is "bae" or name is "BAE")\nset frontmost to true\nset position of window 1 to {{0, 30}}\nset size of window 1 to {{{size[0]}, {size[1]}}}\nend tell', "AppleScript")
        self.size = size
        time.sleep(4)

    def grab(self):
        """The screen in points: a pixel for each."""
        path = os.path.join(self.out, "now.png")
        subprocess.run(["screencapture", "-x", path], check=True)
        picture = self.image.open(path).convert("RGB")
        return picture if picture.width == self.width else picture.resize((self.width, self.height), self.image.NEAREST)

    def shot(self, name):
        self.shots += 1
        self.grab().save(os.path.join(self.out, f"{self.shots:02}_{name}.png"))

    def page(self, name):
        """(The system changes colours for the display: what is near counts.)"""
        picture = self.grab()
        r, g, b = [c.point(lambda v, w=w: 255 if abs(v - w) < 90 else 0) for c, w in zip(picture.split(), COLORS[name])]
        return where(self.image.merge("RGB", (r, g, b)), (255, 255, 255))

    def said(self, name):
        with open(os.path.join(self.folder, name + ".txt"), encoding="utf-8") as file:
            count, _, typed = file.read().partition("|")
        return int(count or 0), typed

    def add(self, good, text):
        self.failed += not good
        print("RESULT", "ok " if good else "BAD", text, flush=True)

    def at(self, x, y):
        return self.size[0] * x, 30 + self.size[1] * y

    def open_page(self, name, to):
        menu("Window", "Extensions", f"Cover {name}")
        box = until(lambda: self.page(name)[1] > 1000 and self.page(name)[0], 60)
        assert box, f"the {name} page is not there"
        if to:
            drag((box[0] + 30, box[1] - 14), self.at(*to))

    def one(self, side, name, opens, closes, at):
        click(at["green"][0] + 60, at["green"][1] + 32)
        before, row = self.grab(), {"side": side, "window": name}
        opens()
        time.sleep(3)
        now = self.grab()
        self.shot(f"{side} {name}")
        everything = (0, 30, self.width, self.height)
        if changed(before, now, everything)[1] < 2000:
            self.add(False, f"{side}, {name}: it did not open")
            return
        good = True
        for page, box in at.items():
            hole, count, whole = changed(before, now, box)
            of = (hole[2] - hole[0]) * (hole[3] - hole[1]) if hole else 0
            fine = count == 0 or count >= of * 0.85 and count < whole * 0.98
            row[page] = "untouched" if not count else f"{100 * count / whole:.0f} % covered" + ("" if fine else ", MORE than what is over it")
            good &= fine
        closes()
        back = until(lambda: all(changed(before, self.grab(), b)[1] == 0 for b in at.values()), 12)
        row["back"] = "yes" if back else "NO"
        good &= bool(back)
        typed = len(self.said("green")[1])
        key("q")
        time.sleep(0.6)
        row["keys"] = "the page" if len(self.said("green")[1]) > typed else "BAE"
        if row["keys"] == "BAE":
            key("v")
        for page, box in at.items():
            was = self.said(page)
            click(box[0] + 60, box[1] + 32)
            key("a")
            answered = until(lambda p=page, w=was: self.said(p)[0] == w[0] + 1 and len(self.said(p)[1]) == len(w[1]) + 1, 6)
            row[page + " takes"] = "yes" if answered else f"NO: {was} then {self.said(page)}"
            good &= bool(answered)
        self.table.append(row)
        self.add(good, f"{side}, {name}: " + ", ".join(f"{k} {v}" for k, v in row.items() if k not in ("side", "window")))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("app")
    a.add_argument("out")
    a.add_argument("--restored", action="store_true")
    a = a.parse_args()
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    test = Test(os.path.abspath(a.app), out, a.restored)
    try:
        test.shot("started")
        test.open_page("blue", (0.93, 0.55))
        test.open_page("green", (0.08, 0.3))
        esc = lambda: key("esc")  # noqa: E731
        for side in ("at the side", "in the middle"):
            if side == "in the middle":
                box = test.page("green")[0]
                drag((box[0] + 30, box[1] - 14), test.at(0.5, 0.4))
            at = {page: test.page(page)[0] for page in ("green", "blue")}
            print(side, at, flush=True)
            test.shot(side)
            green = at["green"]
            for name, opens, closes in (
                ("Preferences", lambda: key(",", True), esc),
                ("About", lambda: menu("BAE", "About BAE..."), esc),
                ("Composition Settings", lambda: key("n", True), esc),
                ("Plug-in Market", lambda: menu("Window", "Plug-in Market"), lambda: key("esc")),
                ("Panel menu", lambda: click(green[0] + 110, green[1] - 14), esc),
                ("Context menu", lambda: click(green[0] + 40, green[1] - 14, True), esc),
                ("Open file (system)", lambda: key("o", True), esc),
            ):
                test.one(side, name, opens, closes, at)
    except AssertionError as error:
        test.add(False, str(error))
        test.shot("where it ended")
    finally:
        test.bae.kill()
    for row in test.table:
        print("TABLE", "Mac", "restored" if a.restored else "whole screen", *(row.get(k, "") for k in ("side", "window", "green", "blue", "back", "keys", "green takes", "blue takes")), sep=" | ")
    print("RESULT failed:", test.failed)
    sys.exit(1 if test.failed else 0)


if __name__ == "__main__":
    main()
