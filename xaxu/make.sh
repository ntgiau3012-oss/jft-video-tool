#!/usr/bin/env bash
# ./make.sh episodes/x.json -> ../output/x.mp4 | PREVIEW=1,5,9 SHEET=../work/xem.jpg ./make.sh episodes/x.json -> chỉ xem trước
set -euo pipefail; cd "$(dirname "$0")"; S=$(basename "$1" .json); W="../work/$S"; mkdir -p "$W" ../output; cp -r template/. "$W/"
if [ -n "${PREVIEW:-}" ]; then NOAUDIO=1 python3 build.py "$1" "$W" >/dev/null; else python3 build.py "$1" "$W"; fi; node render.js "$W" "../output/$S.mp4"
