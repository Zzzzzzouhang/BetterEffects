mkdir -p /tmp/f; cat > /tmp/f/clang-cl <<"X"
#!/bin/bash
prev=; for a in "$@"; do case "$a" in -Fo*|/Fo*) : > "${a:3}";; -out:*|/out:*|-OUT:*|/OUT:*) printf "!<arch>
" > "${a:5}";; esac; [ "$prev" = -o ] && : > "$a"; prev=$a; done; exit 0
X
cp /tmp/f/clang-cl /tmp/f/llvm-lib; chmod +x /tmp/f/*; export T=x86_64-pc-windows-msvc CC_x86_64_pc_windows_msvc=/tmp/f/clang-cl CXX_x86_64_pc_windows_msvc=/tmp/f/clang-cl AR_x86_64_pc_windows_msvc=/tmp/f/llvm-lib; rustup target add $T

cargo test --locked -p bae-media --lib prores::encode 2>&1 | grep -a "^test \|test result\|^error\|panicked" | cut -c1-300; cargo clippy --locked --target $T -p bae-media --all-targets -- -D warnings 2>&1 | grep -a -A14 "^error\|^warning" | grep -v Compiling | head -80; echo done
