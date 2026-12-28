#!/usr/bin/env bash
# tools/sweep.sh <tên tập> "3:7 12:16" [bước=0.4] : soi đường bay máy quay từng bước nhỏ (tìm chỗ xuyên vật) -> work/<tên>/sw.jpg
cd "$(dirname "$0")/.."; W=../work/$1; rm -f $W/pv_*.jpg; L=$(python3 -c "
import sys;s=float('${3:-0.4}');T=[]
for r in '$2'.split():
    a,b=map(float,r.split(':'))
    while a<=b: T.append(round(a,1));a+=s
print(*T)"); K=($L); export SIZE=${SIZE:-198x352} SPP=2
for r in 0 1 2; do P=(); for i in "${!K[@]}"; do [ $((i%3)) = $r ] && P+=(${K[$i]}); done; (python3 render3d.py episodes/$1 $W preview $(IFS=,;echo "${P[*]}") 2>&1 | grep -E "Error|line " | grep -v CUEW) & done; wait
python3 -c "
import sys,glob;from PIL import Image,ImageDraw;F=sorted(glob.glob('$W/pv_*.jpg'));c=12;w,h=Image.open(F[0]).size;o=Image.new('RGB',(c*w,-(-len(F)//c)*h))
for k,f in enumerate(F): i=Image.open(f);ImageDraw.Draw(i).text((4,4),f[-9:-4],fill='red');o.paste(i,(k%c*w,k//c*h))
o.save('$W/sw.jpg')"
