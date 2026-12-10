#!/usr/bin/env bash
# Manim CE 0.22.1, FFmpeg, Chrome and npm deps from Show01 via NODE_BIN.
set -euo pipefail
cd "$(dirname "$0")";: "${CHROME_BIN:?Set a Chrome headless executable}"
out="${1:-/tmp/show04-silent.mp4}"; tmp="$(mktemp -d)"; mkdir -p "$tmp/player" "$tmp/kon04frames"
python3 simulate.py > "$tmp/sim.json"; cmp "$tmp/sim.json" simulation.json
"${MANIM_BIN:-manim}" --disable_caching --media_dir "$tmp/manim" -r 1080,1920 --fps 30 birthday.py Birthday
back="$(find "$tmp/manim/videos" -name Birthday.mp4 -print -quit)"; ffmpeg -v error -i "$back" -q:v 3 "$tmp/kon04frames/f%04d.jpg"
# Install matching dependencies using the Show01 lockfile, or run ln -s ../show01/node_modules node_modules
./node_modules/.bin/esbuild offline-entry.tsx --bundle --outfile="$tmp/player/player.js" '--define:process.env.NODE_ENV="production"'
cp player.html "$tmp/player/index.html"; export PLAYER_HTML="$tmp/player/index.html"
pids=();for i in 0 1 2; do node capture.cjs "$((i*280))" "$((i*280+279))" "$tmp/$i.mp4" & pids+=("$!");done
for p in "${pids[@]}";do wait "$p";done
printf "file '%s/0.mp4'\nfile '%s/1.mp4'\nfile '%s/2.mp4'\n" "$tmp" "$tmp" "$tmp" > "$tmp/list"
ffmpeg -v error -f concat -safe 0 -i "$tmp/list" -c copy -movflags +faststart "$out"
