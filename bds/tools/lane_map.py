"""Bản đồ tuyến hàng hải Biển Đông, khung động 1080x1440 cho phần tử media (dir).
python3 tools/lane_map.py LAND.json TMP_DIR assets/<slug>/lane SỐ_KHUNG
LAND.json: npm i world-atlas topojson-client, đổi land-50m.json sang GeoJSON (Natural Earth, phạm vi công cộng). Tuyến vẽ khái quát."""
import json,math,os,sys,io
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from multiprocessing import Pool
LAND,S,OUT=sys.argv[1:4];B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W,H=1080,1440;K=2
A0,A1=97.5,123.5;m=lambda la:math.degrees(math.log(math.tan(math.pi/4+math.radians(la)/2)));pp=W/(A1-A0);YC=m(9.3);CY=735
P=lambda lo,la:((lo-A0)*pp,CY-(m(la)-YC)*pp)
LB=[]
def font(pat,sz): return (pat,sz/K)
LANE=[(97.5,5.6),(99.5,4.3),(101.2,2.75),(103.1,1.17),(104.2,1.28),(105.4,3.2),(107.6,6.6),(110.1,10.1),(112.2,13.5),(114.0,17.0),(115.4,20.4),(118.2,22.7),(121.0,25.6),(122.8,28.5)]
def spl(p,n=40):
    p=np.array(p);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,n,endpoint=False):
            a,b,c,d=q[i-1:i+3];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-1]])
X=np.array([P(*a) for a in spl(LANE)]);D=np.r_[0,np.cumsum(np.hypot(*np.diff(X,axis=0).T))]
at=lambda s:(np.interp(s,D,X[:,0]),np.interp(s,D,X[:,1]))
CG=P(106.99,10.48);SP=np.array([P(*a) for a in spl([(108.75,8.4),(107.9,9.3),(107.2,10.1),(106.99,10.48)])])
def base():
    im=Image.new('RGB',(W*K,H*K));d=ImageDraw.Draw(im);g=np.linspace(0,1,H*K)[:,None,None];a=np.array([150,204,232])*(1-g)+np.array([112,182,218])*g;im=Image.fromarray(np.uint8(np.broadcast_to(a,(H*K,W*K,3))));d=ImageDraw.Draw(im)
    sh=Image.new('L',im.size);ds=ImageDraw.Draw(sh);J=json.load(open(LAND));F=J['features'] if 'features' in J else [J]
    for f in F:
        G=f['geometry'];pg=G['coordinates'] if G['type']=='MultiPolygon' else [G['coordinates']]
        for r in pg:
            c=np.array(r[0]);
            if c[:,0].max()<90 or c[:,0].min()>130 or c[:,1].max()<-20 or c[:,1].min()>45: continue
            q=[tuple(v*K for v in P(x,max(-60,min(70,y)))) for x,y in c];ds.polygon(q,fill=255)
    glow=sh.filter(ImageFilter.GaussianBlur(26));im=Image.composite(Image.new('RGB',im.size,(196,230,243)),im,glow.point(lambda v:int(v*.7)))
    im=Image.composite(Image.new('RGB',im.size,(240,236,220)),im,sh);e=sh.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3));im=Image.composite(Image.new('RGB',im.size,(170,160,130)),im,e)
    return im
def txt(d,xy,t,f,fill,anchor='mm',st=(255,255,255),sw=5,g=0): LB.append((xy,t,f,fill,anchor,st,sw,g))
def run(i):
    global BS
    if 'BS' not in globals(): 
        BS=Image.open(S+'/lane_base.png').convert('RGB');global L1;L1=Image.open(S+'/lb1.png')
    im=BS.copy();d=ImageDraw.Draw(im,'RGBA');t=i/30;u=min(1,max(0,t-.2)/2.4);u=u*u*(3-2*u);s1=D[-1]*u
    pts=[tuple(np.array(at(s))*K) for s in np.linspace(0,s1,max(2,int(200*u)+2))]
    d.line(pts,fill=(252,196,130,255),width=26*K,joint='curve');d.line(pts,fill=(235,96,0,255),width=11*K,joint='curve')
    for j in range(16):
        s=(j/16*D[-1]+(34*t if j%2 else -34*t))%D[-1]
        if s<s1:
            x,y=at(s);x2,y2=at(min(D[-1],s+6));a=math.atan2(y2-y,x2-x);x+=-math.sin(a)*(9 if j%2 else -9);y+=math.cos(a)*(9 if j%2 else -9);c,n=math.cos(a),math.sin(a);sg=1 if j%2 else -1
            d.polygon([((x+(p*c*sg-q*n))*K,(y+(p*n*sg+q*c))*K) for p,q in((19,0),(9,6.5),(-15,6.5),(-15,-6.5),(9,-6.5))],fill=(16,30,58),outline=(255,255,255),width=2*K)
    F=font
    v=min(1,max(0,(t-1.9)/.8))
    if v>0:
        q=[tuple(p*K) for p in SP[:max(2,int(len(SP)*v))]];d.line(q,fill=(229,38,59,255),width=8*K,joint='curve')
        z=(t*.8)%1;r=(14+60*z);x,y=CG;d.ellipse([(x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K],outline=(229,38,59,int(255*(1-z))),width=5*K);d.ellipse([(x-15)*K,(y-15)*K,(x+15)*K,(y+15)*K],fill=(229,38,59),outline=(255,255,255),width=4*K)
        im.paste(L1,(0,0),L1)
    im=im.resize((W,H),Image.LANCZOS);im.save(f'{OUT}/{i+1:04d}.jpg',quality=92)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);im=base();d=ImageDraw.Draw(im);f=lambda z:font('ontserrat',z*K);n=(20,45,85)
    for lo,la,t,an,dx,dy in[(103.82,1.3,'Singapore','rm',-22,34),(114.2,22.3,'Hồng Kông','rm',-24,-6)]:
        x,y=P(lo,la);d.ellipse([(x-9)*K,(y-9)*K,(x+9)*K,(y+9)*K],fill=n,outline='white',width=3*K);txt(d,(x+dx,y+dy),t,f(30),n,an)
    txt(d,P(116.6,13.2),'BIỂN ĐÔNG',f(38),(30,95,150),st=(190,226,241));txt(d,(P(107.3,14.6)),'VIỆT NAM',f(25),n)
    for lo,la,t in[(112.2,16.5,'QĐ. Hoàng Sa\n(Việt Nam)'),(114.2,9.6,'QĐ. Trường Sa\n(Việt Nam)')]:
        x,y=P(lo,la)
        for a,b in((0,0),(12,-7),(-11,8),(9,10),(-14,-6)): d.ellipse([(x+a-3)*K,(y+b-3)*K,(x+a+3)*K,(y+b+3)*K],fill=(120,105,70))
        txt(d,(x+(22 if lo>113 else -24),y),t,f(23),n,'lm' if lo>113 else 'rm')
    txt(d,(CG[0]-18,CG[1]-46),'CẦN GIỜ',('eague',66),(200,20,40),'rm',sw=8,g=1)
    from playwright.sync_api import sync_playwright
    import http.server,threading,functools
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=B+'/template'));threading.Thread(target=sv.serve_forever,daemon=True).start()
    with sync_playwright() as pw:
        b=pw.chromium.launch();p=b.new_page(viewport={'width':W,'height':H},device_scale_factor=K);p.goto(f'http://127.0.0.1:{sv.server_port}/fonts.css')
        for g in(0,1):
            h=''.join(f'<div style="position:absolute;white-space:pre;text-align:center;left:{x}px;top:{y}px;transform:translate({dict(m=-50,r=-100,l=0)[a[0]]}%,-50%);font:800 {q[1]}px/1.15 {"League Gothic" if "eague" in q[0] else "Montserrat"};color:rgb{c};-webkit-text-stroke:{w*1.6}px rgb{o};paint-order:stroke fill">{t}</div>' for (x,y),t,q,c,a,o,w,gg in LB if gg==g)
            p.set_content(f'<link rel=stylesheet href="http://127.0.0.1:{sv.server_port}/fonts.css"><body style="margin:0;background:transparent">{h}');p.evaluate('document.fonts.ready');p.wait_for_timeout(500);p.screenshot(path=f'{S}/lb{g}.png',omit_background=True)
        b.close()
    o=Image.open(S+'/lb0.png');im.paste(o,(0,0),o);im.save(S+'/lane_base.png');N=int(sys.argv[4])
    with Pool(4) as p:p.map(run,range(N),chunksize=8)
    q=Image.open(f'{OUT}/{N:04d}.jpg');q.resize((54,96)).filter(ImageFilter.GaussianBlur(4)).save(OUT+'_b.jpg')
