#!/usr/bin/env bash
# Run in this directory after npm ci. Requires a local Chromium/Chrome binary.
set -euo pipefail
cd "$(dirname "$0")"
out="${1:-/tmp/show01-silent.mp4}"
opts=(); if [[ -n "${CHROME_BIN:-}" ]]; then opts+=(--browser-executable="$CHROME_BIN"); fi
./node_modules/.bin/remotion render index.tsx Show01 "$out" "${opts[@]}" --concurrency="${RENDER_CONCURRENCY:-3}" --gl=angle --crf=19 --x264-preset=ultrafast
