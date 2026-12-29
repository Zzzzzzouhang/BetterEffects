#!/bin/bash
# What the Windows loop does with a commit: $1 is where the results go; .github/wwalk.py is what the built bae.exe is walked with (each line of .github/wwhat: its arguments).
O=$1; b=$SECONDS; cargo build --locked --release -p bae --bin bae > /tmp/b.txt 2>&1; echo "build: $? after $((SECONDS-b)) s"; grep -E '^(error|warning)' -A14 /tmp/b.txt | cut -c1-300 | head -80
[ -f target/release/bae.exe ] || exit 1; ls -la target/release/bae.exe
while read -r -a a; do [ -z "${a[0]}" ] && continue; echo "#### ${a[*]}"; timeout 900 python .github/wwalk.py target/release/bae.exe "$O/${a[0]}" "${a[@]}" > "$O/${a[0]}.txt" 2>&1 < /dev/null; taskkill //im bae.exe //f > /dev/null 2>&1; sleep 1; cat "$O/${a[0]}.txt"; rm -rf "$O/${a[0]}/home" "$O/${a[0]}/bae.txt"
  # What there is so far, at once.
  (cd "$O" && rm -rf .git && git init -q -b out && git config user.name 'github-actions[bot]' && git config user.email '41898282+github-actions[bot]@users.noreply.github.com' && git add -A . && git commit -q -m "${a[0]}" && git -c "http.https://github.com/.extraheader=AUTHORIZATION: basic $(printf 'x-access-token:%s' "$TOKEN" | base64 -w0)" push -q -f "https://github.com/$GITHUB_REPOSITORY" "out:refs/heads/tmp/sf-wout-${a[0]}"); rm -rf "$O/.git"
done < .github/wwhat
find "$O" -type f ! -name '*.png' ! -name said.txt ! -name of -delete || true
