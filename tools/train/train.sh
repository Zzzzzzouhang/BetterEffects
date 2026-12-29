#!/bin/bash
# train.sh <part>: what one machine of a train does (train.yml calls it, in the folder of the code). Everything is tried, also after something failed.
set +e; part=$1; here=$(cd "$(dirname "$0")" && pwd); O=$RUNNER_TEMP/o; mkdir -p "$O"; r=$O/result.txt; for f in tests clippy; do tr -d '\r' < "$here/$f.txt" > "$here/$f"; done; # (Git on Windows writes them with other line ends.)
 py=$(command -v python3 || command -v python); export PYTHONIOENCODING=utf-8
say() { echo "$*" | tee -a "$r"; }
say "$part: of $(git rev-parse HEAD) ($(git log -1 --format=%s | cut -c1-80)), $(date -u +%H:%M) UTC"
tests() {
  n=0; while IFS='|' read -u 3 -r parts what; do case "$parts" in '#'*|'') continue;; esac; case " $parts " in *" $1 "*) ;; *) continue;; esac
    n=$((n+1)); s=$SECONDS; verb="test --no-fail-fast"; case "$what" in *" build "*) verb=build; what=${what/ build / };; esac # (what a test starts, but does not compile)
    # (On Linux the graphics are not compiled in unless they are asked for.)
    [ "$part" = linux ] && [[ "$what" =~ bae-(media|plugin|aex|render|effects|ui) ]] && [[ "$what" != *--features* ]] && { t=" $what "; what="${t%% -- *} --features bae-gpu/vulkan"; [[ "$t" = *" -- "* ]] && what="$what -- ${t#* -- }"; }
     cargo $verb --color never --locked $what > "$O/test-$n.log" 2>&1 < /dev/null; c=$?
    say "$([ $c = 0 ] && echo ok || echo "RED $c") $((SECONDS-s))s $what: $(grep -aE '^test result' "$O/test-$n.log" | awk '{p+=$4; f+=$6; i+=$8} END{print p+0" passed, "f+0" failed, "i+0" ignored"}')"
    [ $c = 0 ] && [ "$verb" != build ] && ! grep -aqE '^test result: ok\. [1-9]' "$O/test-$n.log" && say "RED nothing was tested: no test is called that ($what)"
    [ $c = 0 ] || { grep -aE '^test .*FAILED|^error|panicked at' -A3 "$O/test-$n.log" | grep -av '^--' | cut -c1-300 | head -60 | tee -a "$r"; }
  done 3< "$here/tests"
}
clip() { s=$SECONDS; c0=$(cat "$here/clippy"); [ "$part" = linux ] && c0=${c0/-p bae-aex-runner/} && c0=${c0/-p bae-shell/} # (neither compiles there yet)
   cargo clippy --color never --locked --no-deps $c0 --all-targets -- -D warnings > "$O/clippy.log" 2>&1; c=$?; say "$([ $c = 0 ] && echo ok || echo "RED $c") $((SECONDS-s))s clippy"; [ $c = 0 ] || grep -aE '^(error|warning)' -A9 "$O/clippy.log" | head -80 | tee -a "$r"; }
pack() { # as in ci.yml
  s=$SECONDS; cargo xtask size --json size-report.json > "$O/size.log" 2>&1; c=$?; bin=$(jq -r .binary size-report.json); command -v cygpath > /dev/null && bin=$(cygpath -u "$bin")
  say "$([ $c = 0 ] && echo ok || echo "RED $c") $((SECONDS-s))s release build, bae is $(wc -c < "$bin" | tr -d ' ') bytes"; [ $c = 0 ] || tail -40 "$O/size.log" | tee -a "$r"
  cargo xtask dist --no-build > "$O/dist.log" 2>&1 && say "ok package" || { say "RED package"; tail -30 "$O/dist.log" | tee -a "$r"; }
  grep -aE '^\| ' "$O/size.log" "$O/dist.log" | sed 's/^[^|]*//' | sort -u >> "$r"
  mkdir -p target/symbols; d=$(dirname "$bin"); if [ "$RUNNER_OS" = macOS ]; then cp -RL "$d/bae.dSYM" target/symbols/; else cp "$d/bae.pdb" "$bin" target/symbols/; fi
  to=$RUNNER_TEMP/libraries
  if [ "$RUNNER_OS" = macOS ]; then
    hdiutil attach -quiet -readonly -nobrowse -mountpoint "$to" target/dist/*.dmg; p="$to/BAE.app/Contents/MacOS"
    { "$py" tools/ci/system_libraries.py "$p"/* && "$py" tools/ci/oldest_macos.py "$to/BAE.app" && codesign --verify --deep --strict "$to/BAE.app"; } > "$O/checks.log" 2>&1; c=$?
    "$p/bae" --headless --smoke-test 30 > "$O/smoke.log" 2>&1; k=$?; ls "$to/BAE.app/Contents" "$to/BAE.app/Contents/Resources" >> "$O/checks.log"
  else
    "$py" -c 'import sys, zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])' target/dist/*.zip "$to"
    "$py" tools/ci/system_libraries.py "$to"/*.exe > "$O/checks.log" 2>&1; c=$?; "$to/bae.exe" --headless --smoke-test 30 > "$O/smoke.log" 2>&1; k=$?; ls "$to" >> "$O/checks.log"
  fi
  say "$([ $c = 0 ] && echo ok || echo "RED $c") what the package needs"; [ $c = 0 ] || tail -20 "$O/checks.log" | tee -a "$r"
  say "$([ $k = 0 ] && echo ok || echo "RED $k") smoke: $(tail -1 "$O/smoke.log" | cut -c1-160)"
}
case $part in
  linux) cargo fmt --all --check > "$O/fmt.log" 2>&1 && say "ok fmt" || { say "RED fmt"; head -40 "$O/fmt.log" | tee -a "$r"; }
    for t in ci git merge-train progress-web; do (cd tools/$t && python3 -m unittest discover > "$O/py-$t.log" 2>&1) && say "ok tools/$t: $(grep -a '^Ran' "$O/py-$t.log")" || { say "RED tools/$t"; tail -30 "$O/py-$t.log" | tee -a "$r"; }; done
    clip; tests l;;
  win-a) tests a;;
  win-b) clip; cargo build --locked -p bae-aex-runner > "$O/runner.log" 2>&1; tests b;;
  win-package) pack;;
  mac) clip; tests m; pack;;
esac
say "$part: done, $((SECONDS/60)) minutes, $(date -u +%H:%M) UTC"; ! grep -q '^RED' "$r"
