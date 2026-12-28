#!/usr/bin/env bash
# tools/pvw.sh <tên tập> "1,2,3" [cột] : xem trước có chữ, chia 3 tiến trình cho nhanh -> work/<tên>/ov.jpg
cd "$(dirname "$0")/.."; W=../work/$1; rm -f $W/pv_*.jpg $W/ov.jpg; export SIZE=${SIZE:-360x640} SPP=${SPP:-4}; IFS=, read -ra K <<<"$2"; [ -n "${NOTRACK:-}" ] || python3 render3d.py episodes/$1 $W track 2>&1 | grep -E "Error|line " | grep -v CUEW
for r in 0 1 2; do L=(); for i in "${!K[@]}"; do [ $((i%3)) = $r ] && L+=(${K[$i]}); done; [ ${#L[@]} -gt 0 ] && (python3 render3d.py episodes/$1 $W preview $(IFS=,;echo "${L[*]}") 2>&1 | grep -E "Error|line " | grep -v CUEW) & done; wait
node overlay.js $W $W/ov.jpg "$2" ${3:-6}
