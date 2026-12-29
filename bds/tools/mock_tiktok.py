"""Xem trước video trên màn hình TikTok (điện thoại 19,5:9): python3 tools/mock_tiktok.py VIDEO.mp4|WORKDIR OUT.jpg [giây,giây,...]
WORKDIR: dùng các preview_*.jpg có sẵn. VIDEO: không ghi giây thì tự lấy 14 mốc đều nhau."""
import sys,os,glob,subprocess,io
from PIL import Image,ImageDraw
src,out=sys.argv[1:3]
if os.path.isdir(src): F=[Image.open(f).convert('RGB') for f in sorted(glob.glob(src+'/preview_*.jpg'))]
else:
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]))
    T=[float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else [d*(i+.5)/14 for i in range(14)]
    F=[Image.open(io.BytesIO(subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',src,'-frames:v','1','-f','image2pipe','-c:v','mjpeg','-q:v','3','-']))).convert('RGB') for t in T]
if not F: sys.exit('Không có khung hình nào')
c=min(7,len(F));S=Image.new('RGB',(c*300,-(-len(F)//c)*560),'#222')
for i,im in enumerate(F):
    im=im.resize((1025,1822)).crop((51,0,974,1822));d=ImageDraw.Draw(im,'RGBA');w=(255,255,255,190)
    d.rounded_rectangle((103,136,888,211),18,outline='white',width=3)
    for y in(1048,1200,1340,1485,1627,1748): d.ellipse((815,y-40,900,y+40),fill=w)
    d.rounded_rectangle((26,1568,427,1632),18,fill=(60,60,60,200))
    for y,k in((1660,500),(1722,660),(1765,650)): d.rectangle((26,y,26+k,y+28),fill=w)
    S.paste(im.resize((276,545)),(i%c*300+12,i//c*560+8))
S.save(out,quality=90);print('OK',out,len(F),'khung')
