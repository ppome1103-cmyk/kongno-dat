#!/usr/bin/env bash
set -euo pipefail
test "${GITHUB_REF_NAME:-v4-flagship}" = "v4-flagship"
cd "$(git rev-parse --show-toplevel)"
mkdir -p outputs_v4
for n in 1 2; do
  case "$n" in
  1) name=v4_track1_dialogue_twist.mp4 ;;
  2) name=v4_track2_character_toon.mp4 ;;
  esac
  out="outputs_v4/$name"
  d="v4/.verified_pack/t$n"
  test -f "$d/sha256"
  wanted="$(cat "$d/sha256")"
  [[ "$wanted" =~ ^[a-f0-9]{64}$ ]]
  chunks=("$d"/part[0-9][0-9])
  test "${#chunks[@]}" -ge 2
  cat "${chunks[@]}" > "$out"
  printf '%s  %s\n' "$wanted" "$out" | sha256sum --check --strict -
done
d="v4/.verified_pack/source"
out="v4/visual/APPROVED_IMAGE_SOURCES.zip"
wanted="$(cat "$d/sha256")"
[[ "$wanted" =~ ^[a-f0-9]{64}$ ]]
cat "$d"/part[0-9][0-9] > "$out"
printf '%s  %s\n' "$wanted" "$out" | sha256sum --check --strict -
