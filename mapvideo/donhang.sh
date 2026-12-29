#!/usr/bin/env bash
# ./donhang.sh stories/dh01_...              -> ../output/<slug>.mp4
# PREVIEW=2,9,20 ./donhang.sh stories/dh01_...  -> chi chup khung hinh: ../work/<slug>/pv_*.jpg
# LOI=1 ./donhang.sh stories/dh01_...        -> chi in loi doc de duyet, khong tao giong
set -euo pipefail; cd "$(dirname "$0")"; ST=$(realpath "$1")
g(){ python3 -c "import json,sys;d=json.load(open('$ST/donhang.json'));print($1)"; }
W=$PWD/../work/$(g "d['slug']"); mkdir -p "$W" ../output; python3 donhang/kichban.py "$ST" "$W"; [ -n "${LOI:-}" ] && exit 0
python3 -c "import numpy,scipy,cv2,rasterio,edge_tts" 2>/dev/null || pip install -q -r requirements.txt
[ -s cache/tex/heights.json ] && [ -s cache/js/three.module.js ] || ./setup_geo.sh
(cd cache; python3 ../geo/spot.py $(g "d['noi']['lon'],d['noi']['lat'],d['noi']['tinh']"))
[ "$(g "int('gan' in d)")" = 1 ] && (cd cache; python3 ../geo/spot.py $(g "d['noi']['lon'],d['noi']['lat'],d['noi']['tinh']") gan)
[ -s ../template/fonts.css ] || curl -sf -A "Mozilla/5.0 (Windows NT 10.0) AppleWebKit/537.36 Chrome/120 Safari/537.36" "https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@500;600;700;800;900&family=Noto+Sans+JP:wght@500;900&display=swap" > ../template/fonts.css
cp engine.js donhang/{ui.js,scene.js,index.html} cache/js/*.js ../template/{logo.png,fonts.css} "$W/"; ln -sfn "$PWD/cache/tex" "$W/tex"
python3 voice.py "$W/story.json" "$W"
P=${PREVIEW:-1}; PREVIEW=$P node render.js "$W"; [ -n "${PREVIEW:-}" ] && exit 0
python3 audio.py "$W"; node render.js "$W" "$PWD/../output/$(g "d['slug']").mp4"
