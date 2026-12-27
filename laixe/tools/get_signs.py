"""python3 tools/get_signs.py "P102 W225 R303 S505a"  -> signs/<mã>.svg
Nguồn: gói npm @road-signs/vn (giấy phép MIT, hình từ Wikimedia Commons). Chỉ đọc gói như dữ liệu, không chạy mã trong gói.
python3 tools/get_signs.py tim 505   -> liệt kê các mã có chứa 505"""
import io,json,os,re,sys,tarfile,tempfile,urllib.request
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'signs'); os.makedirs(OUT,exist_ok=True); V='0.2.0'
C=f'{tempfile.gettempdir()}/road-signs-vn-{V}.tgz'
if not os.path.exists(C): b=urllib.request.urlopen(f'https://registry.npmjs.org/@road-signs/vn/-/vn-{V}.tgz',timeout=60).read(); open(C,'wb').write(b)
s=tarfile.open(C).extractfile('package/dist/esm/signs.generated.js').read().decode()
D={}; code=None
for m in re.finditer(r'\bcode"?:\s*("(?:[^"\\]|\\.)*")|\bsvg"?:\s*("(?:[^"\\]|\\.)*")|assets/[^"]*?Vietnam_road_sign_([^"/]*?)_\d+x\d+\.png',s):
    if m[3]: code=m[3]
    elif m[2] and code and "<svg" in m[2]: D.setdefault(code.replace('.','').lower(),json.loads(m[2]))
key=lambda n:n.replace('.','').lower()
if sys.argv[1]=='tim': print(*sorted(k for k in D if key(sys.argv[2]) in k)); sys.exit()
bad=[n for n in sys.argv[1].split() if key(n) not in D]
for n in sys.argv[1].split():
    if n not in bad: open(f'{OUT}/{n}.svg','w',encoding='utf-8').write(D[key(n)])
print('đã lấy',len(sys.argv[1].split())-len(bad),'biển',*(['- KHÔNG CÓ:',*bad] if bad else []))
