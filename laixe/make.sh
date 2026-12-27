#!/usr/bin/env bash
# ./make.sh <tên tập>              dựng trọn vẹn -> ../output/<tên>.mp4 (chạy lại thì làm tiếp phần còn thiếu)
# ./make.sh <tên tập> xem 1,5,9    xem trước có chữ -> ../work/<tên>/ov.jpg
# ./make.sh <tên tập> ghep         chỉ làm lại chữ + tiếng trên khung 3D đã có
set -euo pipefail; cd "$(dirname "$0")"; N=$1; M=${2:-du}; E=episodes/$N; W=../work/$N; mkdir -p "$W" ../output; Q(){ grep -v -E "Saved|^$|CUEW|Deprec|use_nodes" || true; }
python3 build.py $E $W; cp $E/script.json $W/; node tools/signs_png.js signs $W/signs; python3 render3d.py $E $W track 2>&1 | Q
if [ "$M" = xem ]; then tools/preview.sh $N "$3" ${4:-6}; node overlay.js $W $W/ov.jpg "$3" ${4:-6}; exit; fi
python3 sound.py $W; [ "$M" = ghep ] || python3 render3d.py $E $W frames 2>&1 | Q; node overlay.js $W ../output/$N.mp4
