cargo test -p bae-media --test audio --test low_rate_sound --test movie_audio --no-fail-fast 2>&1 | tail -90; cargo clippy -p bae-media --all-targets -- -D warnings 2>&1 | tail -30
