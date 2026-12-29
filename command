export PYTHONUTF8=1; mkdir p; gh run download 52466815192 -R FELIXDAD/BetterEffects -n bae-x86_64-pc-windows-msvc -D p; for z in $(find p -name '*.zip'); do 7z x -y -op/bae "$z" > /dev/null; done; B=$(find p/bae -iname 'bae.exe' | head -1); ls -la "$B"; [ -f "$B" ] || exit 9; "$B" --version
pip install imageio-ffmpeg --quiet
export BAE_HOME=$(cygpath -w "$RUNNER_TEMP/baehome"); D="$RUNNER_TEMP/baehome/data/Decoders/ffmpeg"; mkdir -p "$D" c
curl -sL -o c.zip "https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases/download/autobuild-2026-11-30-12-45/ffmpeg-n8.1.3-1018-g945159fc5b-win64-lgpl-shared-8.1.zip"; sha256sum c.zip | grep -c ee25bbe9f737686b2184ff119cada3f3db3371e73d9a5839c63feaee84537d4e; 7z x -y -oc c.zip > /dev/null; cp -r c/*/bin c/*/LICENSE.txt "$D/"
for kind in "" --mkv --h265 --movflags=frag_keyframe+empty_moov+delay_moov --movflags=frag_keyframe+empty_moov --movflags=frag_keyframe; do echo "---- exported, ${kind:-mp4}"; d="$OUT/x${kind//[^a-z0-9]/}"; python -u tools/media/uneven_movies.py "$B" "$d" $kind > "$d.txt" 2>&1; echo "exit $?"; grep -a "pictures in\|frames for\|wrong\|farthest\|bars\|RESULT\|Error" "$d.txt" | cut -c1-300; done;
true
