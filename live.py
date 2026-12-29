"""Runs what comes on one branch and answers on another, for as long as the machine is there."""
import _thread, contextlib, io, os, shutil, stat, subprocess, sys, threading, time, traceback

HERE = os.getcwd()
IO, OUT = os.path.join(HERE, "io"), os.path.join(HERE, "answers")
URL = f"https://x-access-token:{os.environ['TOKEN']}@github.com/{os.environ['REPO']}"
IN, BACK = "tmp/fb-in", "tmp/fb-out"


def git(*a, cwd=IO):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def force(f, p, e):
    os.chmod(p, stat.S_IWRITE)
    f(p)


os.makedirs(IO, exist_ok=True)
git("init", "-q")
git("config", "core.longpaths", "true")
git("config", "user.name", "docs")
git("config", "user.email", "docs@users.noreply.github.com")
git("config", "core.autocrlf", "false")
G = {"__name__": "live", "OUT": OUT, "IN": IO, "HERE": HERE, "TIMEOUT": 240}
sys.path.insert(0, os.path.join(HERE, "repo", "tools", "windows"))


class Tee(io.TextIOBase):
    def __init__(self, f): self.f = f
    def write(self, s):
        self.f.write(s); self.f.flush(); sys.__stdout__.write(s); return len(s)


last, end, n = None, time.time() + 5.6 * 3600, 0
print("ready", flush=True)
def once():
    global last, n
    r = git("ls-remote", URL, "refs/heads/" + IN)
    rev = r.stdout.split("\t")[0].strip()
    if not rev or rev == last:
        time.sleep(2.5)
        return True
    last = rev
    git("fetch", "-q", "--depth", "1", URL, rev)
    git("checkout", "-q", "-f", "--detach", rev)
    git("clean", "-qfdx")
    code = open(os.path.join(IO, "cmd.py"), encoding="utf-8").read()
    if code.startswith("STOP"):
        return False
    n += 1
    if os.path.isdir(OUT):
        shutil.rmtree(OUT, onerror=force)
    os.makedirs(OUT, exist_ok=True)
    began = time.time()
    with open(os.path.join(OUT, "out.txt"), "w", encoding="utf-8") as f:
        done = threading.Event()
        limit = 240
        for line in code.splitlines()[:3]:
            if line.startswith("# timeout"):
                limit = int(line.split()[2])

        def watch():
            if not done.wait(limit):
                _thread.interrupt_main()

        threading.Thread(target=watch, daemon=True).start()
        with contextlib.redirect_stdout(Tee(f)), contextlib.redirect_stderr(Tee(f)):
            try:
                exec(compile(code, "cmd.py", "exec"), G)
            except BaseException:
                traceback.print_exc()
        done.set()
        f.write(f"\n-- {time.time() - began:.1f} s, number {n}\n")
    o = os.path.join(HERE, "answer-git")
    if not os.path.isdir(o):
        os.makedirs(o)
        git("init", "-q", cwd=o)
        git("config", "user.name", "docs", cwd=o)
        git("config", "user.email", "docs@users.noreply.github.com", cwd=o)
        git("config", "core.autocrlf", "false", cwd=o)
    for name in os.listdir(o):
        if name != ".git":
            p = os.path.join(o, name)
            shutil.rmtree(p, onerror=force) if os.path.isdir(p) else os.remove(p)
    shutil.copytree(OUT, o, dirs_exist_ok=True)
    open(os.path.join(o, "for.txt"), "w").write(rev)
    git("checkout", "-q", "--orphan", f"a{n}", cwd=o)
    git("add", "-A", cwd=o)
    git("commit", "-q", "-m", f"tmp: answer {n}", cwd=o)
    p = git("push", "-q", "-f", URL, f"HEAD:refs/heads/{BACK}", cwd=o)
    print("answered", n, p.returncode, p.stderr[-300:].replace(os.environ["TOKEN"], "…"), flush=True)
    return True


while time.time() < end:
    try:
        if not once():
            break
    except BaseException:
        traceback.print_exc()
        time.sleep(3)
