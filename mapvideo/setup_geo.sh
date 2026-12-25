#!/usr/bin/env bash
# Tai + dung du lieu ban do dung chung vao mapvideo/cache (1 lan, ~2 phut, ~vai tram MB; khong commit)
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p cache/geo cache/tex cache/js; H=$PWD/geo; cd cache
[ -s geo/jp.geojson ] || curl -sfL -o geo/jp.geojson https://raw.githubusercontent.com/dataofjapan/land/master/japan.geojson
[ -s geo/bm.jpg ] || curl -sfL -A "jft-video-tool/1.0" -o geo/bm.jpg "https://commons.wikimedia.org/wiki/Special:FilePath/Land_ocean_ice_2048.jpg"
pids=(); for n in L1 L2 tokyo osaka ise hiro; do [ -s geo/$n.npz ] || { python3 $H/fetch.py $n & pids+=($!); }; done; for p in ${pids[@]+"${pids[@]}"}; do wait $p; done
[ -s geo/asia.npz ] || python3 $H/fetch.py asia
python3 $H/bake.py; python3 $H/globe.py; python3 $H/heights.py
[ -s js/three.module.js ] || { npm pack three@0.188.0 --silent >/dev/null; tar xzf three-0.188.0.tgz; cp package/build/three.module.js package/build/three.core.js js/; rm -rf package three-0.188.0.tgz; }
