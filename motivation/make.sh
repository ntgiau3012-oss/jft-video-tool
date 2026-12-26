#!/usr/bin/env bash
# ./motivation/make.sh  -> output/<slug>.mp4   |   PREVIEW=1,5,20 ./motivation/make.sh -> chỉ xuất ảnh work/<slug>/pv_*.png
set -euo pipefail
cd "$(dirname "$0")"; SLUG=$(python3 -c "import json;print(json.load(open('script.json'))['slug'])"); WD="../work/$SLUG"; mkdir -p "$WD" ../output
python3 -c "import edge_tts,cv2,PIL,mido,numpy" || pip install -q edge-tts opencv-python-headless pillow mido numpy
command -v fluidsynth >/dev/null || { echo "Cần: apt-get install fluidsynth fluid-soundfont-gm"; exit 1; }
python3 voice.py "$WD"
if [ -n "${PREVIEW:-}" ]; then python3 render.py "$WD" --preview "$PREVIEW"; exit; fi
python3 music.py "$WD"; python3 render.py "$WD" "../output/$SLUG.mp4"
