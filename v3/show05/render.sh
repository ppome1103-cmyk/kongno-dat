#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
OUT="${1:-/tmp/show05-work}"; mkdir -p "$OUT"
export PLAYER_HTML="$PWD/pixel.html"
for i in 0 1 2; do node capture.cjs $((i*270)) $((i*270+269)) "$OUT/part$i.mp4" > "$OUT/part$i.log" 2>&1 & done
wait
printf "file '%s/part0.mp4'\nfile '%s/part1.mp4'\nfile '%s/part2.mp4'\n" "$OUT" "$OUT" "$OUT" > "$OUT/list"
ffmpeg -y -loglevel error -f concat -safe 0 -i "$OUT/list" -i "${AUDIO:?supply approved 27s AAC}" -map 0:v -map 1:a -c copy -movflags +faststart "$OUT/mux.mp4"
