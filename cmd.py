# timeout 900
import os, subprocess, time, re
SRC = os.path.join(HERE, "repo")
def run(cmd, secs=1500, tail=60, keep=None):
    t = time.time()
    p = subprocess.run(cmd, cwd=SRC, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=secs)
    out = p.stdout + p.stderr
    if keep: open(os.path.join(OUT, keep), "w", encoding="utf-8").write(out)
    lines = [l for l in out.splitlines() if not re.match(r"\s*(Compiling|Downloading|Downloaded|Checking|Updating|Locking) ", l)]
    print(f"$ {cmd}\n" + "\n".join(lines[-tail:]) + f"\n= {p.returncode}, {time.time() - t:.0f} s", flush=True)
    return p.returncode
run("git log --oneline -1")
run("cargo test --locked -p bae-text --lib --test layout --test font_fallback --no-run", keep="build.txt")
run("cargo test --locked -p bae-text --lib fonts::tests::a_character", tail=40)
run("cargo test --locked -p bae-text --test layout chinese", tail=40)

# 1798536870
