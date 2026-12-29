#!/bin/bash
# On Windows: builds BAE and looks at it in its real window.
export CARGO_INCREMENTAL=1; bad=0
python level/try.py || exit 1
echo "== build $(date -u +%H:%M)"
cargo build -p bae -p bae-aex-runner --locked --release --config profile.release.lto=false --config profile.release.codegen-units=16 --config profile.release.debug=0 2>&1 | grep -vE '^ +(Compiling|Downloaded|Downloading|Fresh)' | tail -60
[ "${PIPESTATUS[0]}" = 0 ] || { echo "== build FAILS"; exit 1; }
echo "== built $(date -u +%H:%M)"; mkdir -p "$OUT/up"; cp target/release/bae.exe target/release/bae-aex-runner.exe "$OUT/up/"; ls -l "$OUT/up"
pip install -q pillow comtypes 2>&1 | tail -1
B="$PWD/target/release/bae.exe"
for part in $(cat level/parts 2>/dev/null || echo first); do echo "== walk $part $(date -u +%H:%M)"; python level/walk.py "$B" "$RUNNER_TEMP/walk-$part" $part 2>&1 | tail -60; [ "${PIPESTATUS[0]}" = 0 ] || bad=1
  for f in "$RUNNER_TEMP/walk-$part"/*.png; do [ -f "$f" ] && cp "$f" "$OUT/$part-$(basename "$f")"; done; done
exit $bad
