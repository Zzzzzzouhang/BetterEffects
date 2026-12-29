mkdir -p /tmp/f; cat > /tmp/f/clang-cl <<"X"
#!/bin/bash
prev=; for a in "$@"; do case "$a" in -Fo*|/Fo*) : > "${a:3}";; -out:*|/out:*|-OUT:*|/OUT:*) printf "!<arch>
" > "${a:5}";; esac; [ "$prev" = -o ] && : > "$a"; prev=$a; done; exit 0
X
cp /tmp/f/clang-cl /tmp/f/llvm-lib; chmod +x /tmp/f/*; export T=x86_64-pc-windows-msvc CC_x86_64_pc_windows_msvc=/tmp/f/clang-cl CXX_x86_64_pc_windows_msvc=/tmp/f/clang-cl AR_x86_64_pc_windows_msvc=/tmp/f/llvm-lib; rustup target add $T

cargo clippy --locked --target $T -p bae-ui-motion --all-targets -- -D warnings 2>&1 | grep -a -A14 "^error\|^warning" | grep -v Compiling | head -60; echo clippy done; cargo test --locked -p bae-ui-motion --lib -- render_queue::tests dialogs::tests dialogs::render_output 2>&1 | grep -a "FAILED\|test result\|^error\|panicked\|chinese\|zh\|maps\|setting" | cut -c1-260 | head -40; echo done
