#!/usr/bin/env bash
# ./make.sh <tên tập>              dựng trọn vẹn -> ../output/<tên>.mp4 (chạy lại thì làm tiếp phần còn thiếu)
# ./make.sh <tên tập> xem 1,5,9    xem trước có chữ -> ../work/<tên>/ov.jpg
# ./make.sh <tên tập> ghep         chỉ làm lại chữ + tiếng trên khung 3D đã có
set -euo pipefail; cd "$(dirname "$0")"; N=$1; M=${2:-du}; E=episodes/$N; W=../work/$N; mkdir -p "$W" ../output; Q(){ grep -v -E "Saved|^$|CUEW|Deprec|use_nodes" || true; }
python3 build.py $E $W; cp $E/script.json $W/; node tools/signs_png.js signs $W/signs; python3 render3d.py $E $W track 2>&1 | Q
if [ "$M" = xem ]; then tools/preview.sh $N "$3" ${4:-6}; node overlay.js $W $W/ov.jpg "$3" ${4:-6}; exit; fi
python3 sound.py $W; if [ "$M" != ghep ]; then n=$(python3 -c "import json;print(json.load(open('$W/track.json'))['n'])"); P=${P:-3}   # P tiến trình, mỗi tiến trình một khúc phim
  for i in $(seq 0 $((P-1))); do python3 render3d.py $E $W frames $((n*i/P)):$((n*(i+1)/P)) 2>&1 | Q & done; wait; k=$(ls $W/frames | grep -c '^[0-9]*\.jpg$'); [ "$k" -ge "$n" ] || { echo "mới có $k/$n khung, chạy lại lệnh này để dựng tiếp"; exit 1; }; fi
node overlay.js $W ../output/$N.mp4
