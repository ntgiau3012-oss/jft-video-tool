#!/usr/bin/env bash
# Usage: ./make.sh episodes/ep02.json            -> output/<slug>.mp4
#        PREVIEW=2,9,20 ./make.sh episodes/ep02.json   -> chỉ chụp ảnh xem trước (work/<slug>/preview_*.png)
set -euo pipefail
cd "$(dirname "$0")"
EP="$1"; SLUG=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['slug'])" "$EP")
WD="work/$SLUG"; mkdir -p "$WD" output
if [ ! -s template/fonts.css ]; then
  curl -sf -A "Mozilla/5.0 (Windows NT 10.0) AppleWebKit/537.36 Chrome/120 Safari/537.36" \
   "https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@500;600;700;800;900&family=Noto+Sans+JP:wght@500;900&display=swap" > template/fonts.css
fi
python3 -c "import numpy" 2>/dev/null || pip install -q numpy
cp template/index.html template/fonts.css template/logo.png "$WD/"
python3 build.py "$EP" "$WD"
node render.js "$WD" "output/$SLUG.mp4"
