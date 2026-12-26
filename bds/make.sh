#!/usr/bin/env bash
# ./make.sh episodes/x.json            -> ../output/<slug>.mp4      PREVIEW=1,5,9 ./make.sh ... -> chỉ chụp ảnh xem trước
set -euo pipefail; cd "$(dirname "$0")"; EP="$1"; SLUG=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['slug'])" "$EP"); WD="../work/$SLUG"; mkdir -p "$WD" ../output
cp template/{index.html,engine.js,lots.js,airport.js,bridge.js,fonts.css} "$WD/"; ln -sfn "$PWD/template/f" "$WD/f"; ln -sfn "$PWD/data/$SLUG" "$WD/data"; ln -sfn "$PWD/assets/$SLUG" "$WD/assets"
[ -f node_modules/three/build/three.module.min.js ] || npm i --silent; cp node_modules/three/build/three.module.min.js node_modules/three/examples/jsm/objects/Water.js "$WD/"; [ ! -f node_modules/three/build/three.core.min.js ] || cp node_modules/three/build/three.core.min.js "$WD/"
mkdir -p sfx; for x in whoosh page-turn shutter-modern ding mouse-click; do [ -s sfx/$x.wav ] || curl -sf -o sfx/$x.wav https://remotion.media/$x.wav; done
python3 build.py "$EP" "$WD"; node render.js "$WD" "../output/$SLUG.mp4"
