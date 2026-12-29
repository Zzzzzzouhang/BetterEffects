cargo test -p bae-media --test audio --test low_rate_sound --test movie_audio --no-fail-fast 2>&1 | tail -90; cargo run -p bae-media --example tmp_formats -- tmp_formats 2>&1 | grep '=>\|####\|error'
