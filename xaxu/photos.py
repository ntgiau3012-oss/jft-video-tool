"""python3 photos.py THƯ_MỤC_ẢNH OUT.js : nhúng ảnh jpg và nguồn (credits.json) vào phim"""
import sys,os,json,base64,glob
d,o=sys.argv[1:3];C=json.load(open(d+'/credits.json')) if os.path.exists(d+'/credits.json') else {}
open(o,'w').write('window.PHOTOS='+json.dumps({os.path.basename(f)[:-4]:'data:image/jpeg;base64,'+base64.b64encode(open(f,'rb').read()).decode() for f in sorted(glob.glob(d+'/*.jpg'))})+';window.CRED='+json.dumps(C,ensure_ascii=False)+';')
