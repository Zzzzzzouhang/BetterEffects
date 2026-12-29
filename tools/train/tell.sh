#!/bin/bash
# tell.sh <where>: the result on a branch of its own, paths of the machine taken out
cd "$RUNNER_TEMP/o" || exit 0; for f in *.log; do grep -avE 'Compiling|Checking|Download' "$f" | tail -2500 > t; mv t "$f"; done
py=$(command -v python3 || command -v python); "$py" - <<'P'
import glob, re
for f in glob.glob("*"):
    s = open(f, encoding="utf-8", errors="replace").read()
    s = re.sub(r"(/Users/runner|/home/runner|[A-Za-z]:[\\/]+[au][\\/])[^ \"')]*BetterEffects[\\/]?", "", s); open(f, "w", encoding="utf-8").write(s)
P
git init -q . && git config user.name ci && git config user.email ci@users.noreply.github.com && git add . && git commit -q -m result
git push -q -f "https://x-access-token:$TOKEN@github.com/$GITHUB_REPOSITORY" "HEAD:refs/heads/tmp/told-train-$1"
