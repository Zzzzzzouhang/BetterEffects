#!/bin/bash
# On Linux: does it compile for Windows, and the tests that need no window.
chmod +x level/stubcc; S=$PWD/level/stubcc; T=x86_64_pc_windows_msvc; bad=0
if [ ! -f /tmp/prepared ]; then sudo apt-get update -q >/dev/null; sudo apt-get install -y -q libasound2-dev libfontconfig1-dev pkg-config >/dev/null && touch /tmp/prepared; fi
echo "== fmt"; cargo fmt --all --check || bad=1
echo "== clippy for Windows"
CC_x86_64_pc_windows_msvc=$S CXX_x86_64_pc_windows_msvc=$S AR_x86_64_pc_windows_msvc=$S cargo clippy --locked --no-deps --keep-going -p bae-platform -p bae-gpu -p bae-media -p bae-render -p bae-prefs -p bae-ui -p bae-ui-motion -p bae-aex -p bae-host -p bae-shell --all-targets --target x86_64-pc-windows-msvc -- -D warnings || bad=1
echo "== tests"; t() { echo "== $*"; cargo test --locked "$@" 2>&1 | tail -40; [ ${PIPESTATUS[0]} = 0 ] || bad=1; }
t -p bae-gpu --lib -- level; t -p bae-prefs; t -p bae-media --lib -- memory; t -p bae-aex --lib -- card; t -p bae-ui --lib -- settings
exit $bad
