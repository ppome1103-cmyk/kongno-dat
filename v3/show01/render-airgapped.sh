#!/usr/bin/env bash
# Native 1080x1920 rendering without a listening server, network or externally loaded assets.
# Usage: CHROME_BIN=/path/to/chrome ./render-airgapped.sh /path/silent.mp4
set -euo pipefail
cd "$(dirname "$0")"
: "${CHROME_BIN:?Set CHROME_BIN to Chromium or Chrome headless shell}"
out="${1:-/tmp/show01-silent.mp4}"
export CHROME_BIN
tmp="$(mktemp -d)"
export PLAYER_HTML="$tmp/index.html"
node_modules/.bin/esbuild offline-entry.tsx --bundle --outfile="$tmp/player.js" '--define:process.env.NODE_ENV="production"'
printf '%s\n' '<!doctype html><meta charset="utf-8"><style>*{box-sizing:border-box}html,body{margin:0;padding:0;overflow:hidden;width:1080px;height:1920px}</style><div id="mount"></div><script src="player.js"></script>' > "$PLAYER_HTML"
pids=()
for part in 0 1 2; do
   node render-offline.cjs "$((part*280))" "$((part*280+279))" "$tmp/$part.mp4" & pids+=("$!")
done
for p in "${pids[@]}"; do wait "$p"; done
printf "file '%s/0.mp4'\nfile '%s/1.mp4'\nfile '%s/2.mp4'\n" "$tmp" "$tmp" "$tmp" > "$tmp/list"
ffmpeg -nostdin -v error -y -f concat -safe 0 -i "$tmp/list" -c copy -movflags +faststart "$out"
printf 'Rendered %s (frames and intermediate files: %s)\n' "$out" "$tmp"
