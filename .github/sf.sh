#!/bin/bash
# What the Linux loop does with a commit: $1 is where the results go. .github/sf-what names crates and tests.
O=$1; . .github/sf-what
# (A program of our own for the 5090, only when it is asked for.)
if [ -n "$AUDIOTRY" ]; then
  command -v cargo-zigbuild > /dev/null || pip install -q --break-system-packages ziglang cargo-zigbuild || pip install -q ziglang cargo-zigbuild; rustup target add x86_64-pc-windows-gnu > /dev/null 2>&1
  W=$RUNNER_TEMP/audiotry; rm -rf $W/src; mkdir -p $W; cp -R .github/audiotry/. $W/; cp rust-toolchain.toml $W/
  (cd $W && cargo zigbuild --release --target x86_64-pc-windows-gnu 2>&1 | grep -v Compiling | tail -60); cp $W/target/x86_64-pc-windows-gnu/release/audiotry.exe "$O/" && ls -la "$O/audiotry.exe"
fi
if [ -n "$PICTURES" ]; then
  mkdir -p "$O/pics"; PICS="$O/pics" timeout 1500 cargo test -p bae-aboutpic > /tmp/p.txt 2>&1; echo "pictures: $?"; grep -E '^(error|warning)|^test |panicked|^test result' -A12 /tmp/p.txt | cut -c1-300 | head -120; ls -la "$O/pics"
fi
[ -n "$CRATES" ] || exit 0
P=$(printf -- '-p %s ' $CRATES)
cargo clippy --locked --no-deps --keep-going $P --all-targets -- -D warnings > "$O/clippy.txt" 2>&1; echo "clippy $?"
grep -E '^(error|warning)' -A14 "$O/clippy.txt" | cut -c1-400 | head -150
grep -q '^error' "$O/clippy.txt" && exit 1
# The program itself, as Windows and macOS compile it (C is not compiled: a stand-in for the compiler).
if [ -n "$SHELL_TOO" ]; then chmod +x .github/stubcc; for t in x86_64-pc-windows-msvc aarch64-apple-darwin; do
  rustup target add $t > /dev/null 2>&1; u=${t//-/_}; env CC_$u=$PWD/.github/stubcc CXX_$u=$PWD/.github/stubcc AR_$u=$PWD/.github/stubcc timeout 1200 cargo clippy --locked --no-deps --target $t -p $SHELL_TOO --all-targets -- -D warnings > "$O/clippy-$t.txt" 2>&1; echo "clippy of $SHELL_TOO for $t: $?"
  grep -E '^(error|warning)' -A16 "$O/clippy-$t.txt" | cut -c1-300 | head -90; tail -c 20000 "$O/clippy-$t.txt" > "$O/x"; mv "$O/x" "$O/clippy-$t.txt"; done; fi
while read -r what; do [ -z "$what" ] && continue
  timeout 900 cargo test --locked --no-fail-fast $what > /tmp/t.txt 2>&1; echo "== $what"; grep -E '^test result|FAILED|panicked|^error' -A4 /tmp/t.txt | cut -c1-600 | head -${LINES_EACH:-60}
done <<< "$TESTS"
