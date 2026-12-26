#!/usr/bin/env bash
# ./make.sh stories/map01            -> ../output/<slug>.mp4
# PREVIEW=2,9,20 ./make.sh stories/map01  -> chi chup khung hinh: ../work/<slug>/pv_*.jpg
set -euo pipefail; cd "$(dirname "$0")"; ST=${1%/}
python3 -c "import numpy,scipy,cv2,rasterio,edge_tts" 2>/dev/null || pip install -q -r requirements.txt
[ -s cache/tex/heights.json ] && [ -s cache/js/three.module.js ] || ./setup_geo.sh
[ -x $ST/geo.sh ] && (cd cache; ../$ST/geo.sh)   # lop anh ve tinh rieng cua tap nay
SLUG=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['slug'])" $ST/story.json); W=$PWD/../work/$SLUG; mkdir -p "$W" ../output
[ -s ../template/fonts.css ] || curl -sf -A "Mozilla/5.0 (Windows NT 10.0) AppleWebKit/537.36 Chrome/120 Safari/537.36" "https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@500;600;700;800;900&family=Noto+Sans+JP:wght@500;900&display=swap" > ../template/fonts.css
cp engine.js donhang/ui.js $ST/index.html $ST/scene.js cache/js/*.js ../template/logo.png ../template/fonts.css "$W/"; ln -sfn "$PWD/cache/tex" "$W/tex"
[ -d $ST/ph ] && { mkdir -p "$W/ph"; cp $ST/ph/*.jpg "$W/ph/"; cp $ST/photos.json "$W/"; }
python3 voice.py $ST/story.json "$W"
P=${PREVIEW:-1}; PREVIEW=$P node render.js "$W"; [ -n "${PREVIEW:-}" ] && exit 0
python3 audio.py "$W"; node render.js "$W" "$PWD/../output/$SLUG.mp4"
