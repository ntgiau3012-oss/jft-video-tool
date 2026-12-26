"""python3 check_tiktok.py PHIM.mp4 RA.jpg giây,giây,... : phủ giao diện TikTok mô phỏng để xem có che chữ không"""
import sys,subprocess,io
from PIL import Image,ImageDraw
v,o,ts=sys.argv[1:4];T=[float(x) for x in ts.split(',')];S=Image.new('RGB',(len(T[:7])*360,-(-len(T)//7)*640))
for n,t in enumerate(T):
    b=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',v,'-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True,check=True).stdout
    m=Image.open(io.BytesIO(b)).convert('RGBA');l=Image.new('RGBA',m.size);d=ImageDraw.Draw(l)
    for r in[(0,0,1080,130),(960,750,1080,1500),(0,1550,1080,1920)]:d.rectangle(r,fill=(0,0,0,125))
    for y in range(800,1500,140):d.ellipse((974,y,1066,y+92),fill=(255,255,255,235))
    d.rectangle((40,1590,560,1622),fill=(255,255,255,235));d.rectangle((40,1650,860,1676),fill=(255,255,255,200));d.rectangle((40,1700,700,1726),fill=(255,255,255,200))
    for x in(0,54):d.line((x,0,x,1920),fill=(255,0,0,255),width=4)
    S.paste(Image.alpha_composite(m,l).convert('RGB').resize((360,640)),(n%7*360,n//7*640))
S.save(o,quality=88)
