cd zz_x86; rustc --edition 2024 -O -C debuginfo=0 -A dead_code -o speed speed.rs 2>&1 | grep -A6 "^error" | head -20; lscpu | grep "Model name"; ./speed
