#!/usr/bin/env bash
# tools/sanview.sh OUT "a,b c,d" : xem sân, mỗi nhóm một tiến trình
cd "$(dirname "$0")/.."; O=$1; rm -f ${O}_*.jpg; for a in $2; do (timeout 200 python3 tools/test_san.py $O $a 2>&1 | grep -E "Error|\.py\", line" | grep -v CUEW) & done; wait
python3 -c "
import sys;from PIL import Image;L=[Image.open('$O'+'_'+k+'.jpg') for k in '$2'.replace(' ',',').split(',')];c=min(4,len(L));o=Image.new('RGB',(c*560,-(-len(L)//c)*864));[o.paste(i.resize((560,864)),(k%c*560,k//c*864)) for k,i in enumerate(L)];o.save('$O.jpg')"
