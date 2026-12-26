"""python3 photos.py THƯ_MỤC_ẢNH OUT.js TẬP.json : nhúng logo, ảnh jpg và nguồn (credits.json) vào phim"""
import sys,os,json,base64,glob
d,o,ep=sys.argv[1:4];E=json.load(open(ep));C=json.load(open(d+'/credits.json')) if os.path.exists(d+'/credits.json') else {}
open(o,'w').write('window.PHOTOS='+json.dumps({**({'_logo':'data:image/png;base64,'+base64.b64encode(open(E['logo'],'rb').read()).decode()} if E.get('logo') else {}),**{os.path.basename(f)[:-4]:'data:image/jpeg;base64,'+base64.b64encode(open(f,'rb').read()).decode() for f in sorted(glob.glob(d+'/*.jpg'))}})+';window.CRED='+json.dumps(C,ensure_ascii=False)+';')
