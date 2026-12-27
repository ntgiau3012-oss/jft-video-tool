#!/usr/bin/env bash
# tools/preview.sh <tên tập> 1,5,9 [cột] -> work/<tên>/pv.jpg : xem nhanh khung 3D (chưa có chữ)
cd "$(dirname "$0")/.."; W=../work/$1; rm -f $W/pv_*.jpg; SIZE=${SIZE:-360x640} SPP=${SPP:-6} python3 render3d.py episodes/$1 $W preview $2 2>&1 | grep -v -E "Saved|^$|CUEW|Deprec|use_nodes"; ffmpeg -v error -y -pattern_type glob -i "$W/pv_*.jpg" -vf tile=${3:-6}x$(( ($(echo $2|tr ',' '\n'|wc -l)+${3:-6}-1)/${3:-6} )):padding=4 -frames:v 1 $W/pv.jpg
