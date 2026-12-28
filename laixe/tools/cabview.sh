#!/usr/bin/env bash
# tools/cabview.sh OUT toan,day,... : dựng các góc thử khoang lái, chạy song song 2 tiến trình, ghép thành một ảnh
cd "$(dirname "$0")/.."; O=$1; IFS=, read -ra K <<<"$2"; h=$(((${#K[@]}+1)/2)); rm -f ${O}_*.jpg
a=$(IFS=,;echo "${K[*]:0:$h}"); b=$(IFS=,;echo "${K[*]:$h}")
f(){ [ -z "$1" ] || timeout 200 python3 tools/test_cabin.py $O $1 2>&1 | grep -E "Error|cabin.py\", line|lib3d.py\", line|test_cabin.py\", line" | grep -v CUEW; }
f $a & f $b & wait
L=(); for k in "${K[@]}"; do [ -f ${O}_$k.jpg ] && L+=(${O}_$k.jpg); done; [ ${#L[@]} -gt 0 ] && python3 -c "
import sys;from PIL import Image;L=[Image.open(p) for p in sys.argv[2:]];c=min(4,len(L));s=700 if len(L)<5 else 560;r=-(-len(L)//c);o=Image.new('RGB',(c*s,r*s))
[o.paste(i.resize((s,s)),(k%c*s,k//c*s)) for k,i in enumerate(L)];o.save(sys.argv[1])" $O.jpg "${L[@]}"
