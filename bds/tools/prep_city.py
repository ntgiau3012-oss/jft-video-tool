"""Sinh dữ liệu mô hình 3D khu đô thị Vinhomes Sài Gòn Park (KĐT Đại học Quốc tế, Hóc Môn).
python3 tools/prep_city.py GEO_DIR data/<slug>      (chạy sau fetch_city.py và prep_geo.py)
Ranh, trục đường: vẽ theo ảnh Sentinel-2 ngày 12/12/2026 và bản đồ ranh công bố trên Tuổi Trẻ 7/3/2026.
Vị trí phân khu, tiện ích: nắn phối cảnh từ sơ đồ 5 phân khu đăng trên CafeF 13/6/2026. Hình khối công trình là minh họa.
Tọa độ vẽ "C": điểm ảnh của khung 2025x1035 cắt từ now.png; đổi ra mét cục bộ: x sang đông, z xuống nam, gốc C(1000,400)."""
import sys,json,math,numpy as np,shapely,pyarrow.parquet as pq
from shapely.geometry import Polygon,LineString,Point,box,MultiPolygon
from shapely.affinity import rotate,translate,scale
from shapely.ops import unary_union
from PIL import Image,ImageDraw,ImageFilter
G,O=sys.argv[1:3];rng=np.random.default_rng(11);S=3.605
LON0,LAT0=106.488+816.667/1900*.094,None
Rm=6378137;my=lambda la:math.log(math.tan(math.pi/4+math.radians(la)/2))*Rm
_H=round(1900*(my(10.942)-my(10.880))/(math.radians(.094)*Rm));Y0=my(10.942)-(my(10.942)-my(10.880))*666.667/_H;K=math.cos(math.radians(10.9096))
LAT0=math.degrees(2*math.atan(math.exp(Y0/Rm))-math.pi/2);X0=math.radians(LON0)*Rm
def ll(c):
    c=np.asarray(c,float).reshape(-1,2);return np.stack([(np.radians(c[:,0])*Rm-X0)*K,-(np.log(np.tan(np.pi/4+np.radians(c[:,1])/2))*Rm-Y0)*K],1)
S=math.radians(.094)*Rm*K/1900/1.5
M=lambda P:[((a-1000)*S,(b-400)*S) for a,b in P]
back=lambda x,z:(math.degrees((x/K+X0)/Rm),math.degrees(2*math.atan(math.exp((Y0-z/K)/Rm))-math.pi/2))
PG=lambda *P:Polygon(M(P)).buffer(0);LN=lambda *P:LineString(M(P))
geoms=lambda g:[] if g.is_empty else [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>1]
smooth=lambda g,r:g.buffer(-r).buffer(2*r).buffer(-r)
# ---------------- ranh và phân khu ----------------
SITE=PG((1986,196),(1545,212),(1320,210),(1125,180),(825,146),(525,117),(270,95),(60,76),(615,378),(1095,600),(1135,652),(1125,772),(1530,978))
diag=[(1125,556),(1220,565),(1465,388),(1590,318),(1705,232),(1760,150)];kink=[(1165,150),(1160,230),(1150,348),(1134,540),(1110,640)];r12=[(612,60),(612,285),(560,360)]
def split(g,L):
    from shapely.ops import split as sp
    return list(sp(g,LineString(M(L))).geoms)
a=split(SITE,r12);Z4=min(a,key=lambda g:g.centroid.x);rest=unary_union([g for g in a if g is not Z4])
a=split(rest,kink);Z3=min(a,key=lambda g:g.centroid.x);rest=unary_union([g for g in a if g is not Z3])
a=split(rest,[(1100,560)]+diag[1:]);Z2=min(a,key=lambda g:g.centroid.y);Z1=unary_union([g for g in a if g is not Z2])
npx=lambda P:[((x-150)*1.5,(y-400)*1.5) for x,y in P]
Z5=PG(*npx([(192,424),(215,365),(243,300),(275,215),(312,140),(360,150),(414,178),(410,330),(480,345),(584,368),(576,462),(470,447),(330,437)]))
# ---------------- mặt nước ----------------
water=[];W=lambda g,r=9:water.extend(geoms(smooth(g,r)))
lake=PG((1978,202),(1900,205),(1790,212),(1700,216),(1600,222),(1560,224),(1548,238),(1572,252),(1660,240),(1720,252),(1800,240),(1838,262),(1868,236),(1905,252),(1938,248),(1955,232));W(lake,14)
ivyc=LN((1575,250),(1562,300),(1590,322),(1690,372),(1800,440),(1838,458)).buffer(17);W(ivyc,4)
ns=LN((1034,190),(1030,260),(1024,330),(1034,400),(1052,470),(1060,505)).buffer(19);W(ns,4)
lag=PG((1068,372),(1108,360),(1130,385),(1122,430),(1126,470),(1098,480),(1086,440),(1066,415));W(lag,24)
bot1=PG((852,372),(890,352),(922,372),(912,402),(870,408),(842,395));W(bot1,22);bot2=PG((938,408),(975,392),(1006,410),(1002,450),(965,452),(945,436));W(bot2,20)
zl=LineString(M([(330,122),(420,130),(520,142),(560,160),(556,262),(500,262),(410,205),(330,160),(318,138),(330,122)])).buffer(10);W(zl,3)
kiy=PG((258,104),(290,102),(312,118),(306,146),(330,172),(300,176),(262,142),(236,122));W(kiy,16)
WAT=unary_union(water)
# ---------------- đường trục ----------------
roads=[(LN((560,285),(700,296),(850,318),(1000,333),(1150,348),(1290,360),(1455,385),(1605,475),(1660,550),(1722,640)),42),
(LN(*diag[1:5],(1716,218)),40),(LN((1132,560),(1220,565)),40),(LN((1280,592),(1400,500),(1515,415),(1605,350),(1660,318)),24),
(LN(*kink[1:4]),40),(LN((612,150),(612,285),(575,345)),36),(LN((1800,250),(1700,335),(1605,478),(1540,602),(1455,760),(1378,905)),30),
(LN((612,285),(700,325),(830,395),(1000,475),(1132,545)),28),(LN((1132,560),(1120,640)),26),
(LN((1235,572),(1340,622),(1500,690),(1668,745)),26),(LN((1140,612),(1290,695),(1420,770),(1575,842)),30),
(LN((748,176),(745,300)),22),(LN((868,186),(850,318)),24),(LN((1305,222),(1290,360)),24),(LN((1330,360),(1370,455)),18),
(LN((1455,385),(1440,300),(1430,222)),20),(LN((1705,335),(1775,372),(1868,425)),18),(LN((1780,262),(1905,310)),16),(LN((1690,372),(1590,560)),16),
(LN((1330,712),(1270,822)),20),(LN((1240,665),(1180,775)),18),(LN((1500,690),(1605,478)),14),(LN((420,150),(430,262)),16),(LN((330,190),(560,290)),18),
(LN((640,320),(860,440),(1095,570)),18),(LN((960,335),(940,470)),14)]
ARC=unary_union([l.buffer(w/2+7,cap_style='flat') for l,w in roads])
rim=SITE.exterior.buffer(26)
# ---------------- vùng chức năng ----------------
park=lambda g,d=1:parks.append((g,d));parks=[]
bota=PG((800,365),(850,332),(1010,345),(1018,480),(960,455),(880,415));wond=PG((1056,352),(1140,358),(1128,520),(1070,505));gvil=PG((1162,368),(1282,372),(1322,385),(1352,440),(1228,540),(1150,540))
uni1=PG((1735,268),(1790,252),(1870,262),(1945,248),(1960,225),(1930,320),(1845,425),(1715,345),(1700,320));uni2=PG((1612,470),(1690,380),(1838,470),(1745,625),(1700,590),(1640,500));uni3=PG((1525,425),(1590,470),(1530,590),(1450,650),(1300,590));mall=PG((1712,250),(1765,250),(1735,292),(1690,310),(1672,290));vin=PG((1602,300),(1668,262),(1682,302),(1620,335));gal=PG((1500,225),(1555,222),(1545,300),(1500,330))
coll=PG((1312,225),(1428,225),(1432,300),(1310,345));apt=PG((1138,655),(1155,630),(1290,703),(1420,778),(1560,848),(1515,945),(1128,762));towr=PG((800,410),(860,440),(960,490),(1000,512),(990,545),(860,478),(780,440));startup=PG((618,300),(690,335),(672,372),(605,345));jap=PG((566,300),(606,300),(596,350),(545,325));hk=PG((1160,575),(1225,580),(1275,600),(1228,650),(1150,612))
kiyo=PG((62,80),(330,102),(318,125),(330,185),(240,150),(180,135))
for g,d in((bota,1.),(wond,.45),(gal,.8),(kiyo,1.),(lake.buffer(60).intersection(SITE),.6),(ivyc.buffer(16),.8),(ns.buffer(16),.8),(rim.intersection(SITE),.9)):park(g,d)
for c in((672,235),(805,240),(935,215),(1090,250),(1225,300),(1400,650),(1560,560),(1480,520),(1580,760),(1340,470),(480,215),(700,345),(760,365)):park(Point(M([c])[0]).buffer(62),1.)
PARK=unary_union([g for g,_ in parks]).intersection(SITE)
special=unary_union([bota,wond,gvil,uni1,uni2,uni3,mall,vin,gal,coll,apt,towr,startup,jap,hk,kiyo])
free=SITE.difference(unary_union([special,ARC,WAT.buffer(14),rim,PARK]))
# ---------------- nhà phố, biệt thự ----------------
row=[];villa=[];lots=[];streets=[];trees=[]
def rows(P,ang,kind):
    c=P.centroid;Q=rotate(P,-ang,origin=(0,0));shapely.prepare(Q);x0,z0,x1,z1=Q.bounds;ca,sa=math.cos(math.radians(ang)),math.sin(math.radians(ang));R=lambda x,z:(x*ca-z*sa,x*sa+z*ca)
    L,gap,dep,st=(84,13,17,15) if kind!=9 else (17,5,17,14);n=0;z=z0+6
    while z<z1:
        x=x0+4;k=0
        while x<x1:
            for s,zz in((-1,z+dep/2),(1,z+dep*1.5+3)):
                b=box(x,zz-dep/2,x+L,zz+dep/2)
                if Q.contains(b):
                    p=R(x+L/2,zz);(villa if kind==9 else row).append([p[0],p[1],math.radians(-ang)+(math.pi if s<0 else 0),kind]);n+=1
                    zs=zz+s*(dep/2+st/2);q=box(x-gap/2,min(zz+s*dep/2,zs+s*st/2),x+L+gap/2,max(zz+s*dep/2,zs+s*st/2));streets.append([R(*t) for t in list(q.exterior.coords)[:4]])
                    lots.append([R(*t) for t in list(b.buffer(2,join_style='mitre').exterior.coords)[:4]])
                    if kind!=9:
                        for t in range(5):trees.append((*R(x+9+t*16.5,zz+s*(dep/2+2.6)),2.0+rng.random()*1.1,0))
                    else:trees.append((*R(x+rng.random()*L,zz-s*(dep/2-1)),2.2+rng.random()*1.6,0));trees.append((*R(x-2,zz+s*(dep/2-1)),2+rng.random()*1.2,0))
            k+=1;x+=L+gap+(9 if kind==9 and k%6==0 else 0)
        z+=2*dep+3+st
    return n
for g in geoms(free):
    if g.area<2500: continue
    c=g.centroid;zone=next((i for i,q in((1,Z1),(2,Z2),(3,Z3),(4,Z4)) if q.buffer(5).contains(c)),1);cx,cy=c.x/S+1000,c.y/S+400
    ang={1:31 if cy>560 else -34 if cx<1520 else 31,2:-34 if (cy>400 and cx>1250) else 7,3:27 if cy>(290+(cx-612)*.44) else 7,4:7}[zone]
    if zone==3 and cy<330: ang=8
    n=rows(g.buffer(-3),ang,9 if zone==4 else zone);print('khu',zone,int(cx),int(cy),'góc',ang,'ha %.1f'%(g.area/1e4),n)
# ---------------- công trình khối ----------------
ext=[];tow=[];marks=[]  # ext: đa giác, cao, kiểu 0 kính 1 gạch 2 trắng 3 kem, mái 0 xám 1 xanh
occ=[]
def E(g,h,st,rf=0,y=0,keep=True):
    for q in geoms(g):
        ext.append({'p':[[round(a,1),round(b,1)] for a,b in q.exterior.coords[:-1]],'o':[[[round(a,1),round(b,1)] for a,b in r.coords[:-1]] for r in q.interiors],'h':round(h,1),'s':st,'r':rf,'y':y})
        if keep: occ.append(q)
def tpl(k,w):
    b=lambda x0,z0,x1,z1:box(x0*w,z0*w,x1*w,z1*w)
    return[b(-.5,-.5,.5,.5).difference(b(-.28,-.26,.28,.26)),unary_union([b(-.5,-.5,-.24,.5),b(-.5,-.5,.5,-.24)]),unary_union([b(-.5,-.5,-.26,.5),b(.26,-.5,.5,.5),b(-.5,-.5,.5,-.26)]),unary_union([b(-.5,-.44,.5,-.18),b(-.5,.16,.5,.42)]),Point(0,0).buffer(.42*w).difference(Point(0,0).buffer(.2*w)),unary_union([b(-.5,-.1,.5,.14),b(-.35,-.5,-.12,.5),b(.12,-.5,.35,.5)])][k]
def campus(P,ang,step=104,hs=(13,30),sty=(1,1,2,0,3),av=None):
    P=P.difference(unary_union([ARC,WAT.buffer(16)]+([av] if av is not None else [])));Q=rotate(P,-ang,origin=(0,0));x0,z0,x1,z1=Q.bounds;n=0
    for i in range(int((x1-x0)/step)+1):
        for j in range(int((z1-z0)/step)+1):
            if (i*3+j*5)%9==4: continue
            w=step*rng.uniform(.58,.76);g=translate(rotate(tpl(rng.integers(6),w),90*rng.integers(4)),x0+(i+.5)*step,z0+(j+.5)*step)
            if not Q.contains(g): continue
            E(rotate(g,ang,origin=(0,0)),rng.uniform(*hs),int(rng.choice(sty)),int(rng.random()<.55));n+=1
    print('campus',n)
PT=lambda a,b:M([(a,b)])[0]
dome=Point(PT(1835,330));av1=dome.buffer(95);campus(uni1,-32,av=av1);E(dome.buffer(46),16,2,0);E(dome.buffer(66).difference(dome.buffer(54)),9,3,1);marks.append(['dome',*PT(1835,330),0])
trk=PT(1735,480);T_=LineString([(trk[0]-45,trk[1]-30),(trk[0]+45,trk[1]+30)]);campus(uni2,31,av=T_.buffer(66));campus(uni3,31,98)
MM=PT(1722,276);E(smooth(PG((1695,292),(1722,262),(1752,262),(1732,290),(1705,304)),12),24,0,1);marks.append(['mall',*MM,0])
v=rotate(unary_union([box(-70,-14,70,14),box(-70,-50,-44,50),box(44,-50,70,50)]),-32,origin=(0,0));E(translate(v,*PT(1642,300)),34,2,1);E(translate(rotate(box(-20,-20,20,20),-32,origin=(0,0)),*PT(1642,300)),56,0,0)
# Global Village, Little Hong Kong, Vincom Collection
campus(gvil.buffer(-4),-20,50,(9,22),(3,2,0,1,3),av=Point(PT(1235,440)).buffer(62));campus(hk.buffer(-4),31,46,(14,32),(1,0,3));campus(coll.buffer(-8),7,82,(14,26),(0,2,3),av=Point(PT(1370,285)).buffer(45));campus(jap.buffer(-4),28,34,(7,11),(1,3))
# chung cư: 12-22 tầng theo thông tin quy hoạch công bố; quần thể khoảng 60 tòa
def towers(P,ang,sx,sz,nmax,av=None):
    P=P.difference(unary_union([ARC,WAT.buffer(18)]+([av] if av is not None else [])));Q=rotate(P,-ang,origin=(0,0));x0,z0,x1,z1=Q.bounds;c=[];j=0;z=z0+sz/2
    while z<z1:
        x=x0+sx/2+(sx/2 if j%2 else 0)
        while x<x1:
            if Q.contains(Point(x,z).buffer(24)):c.append((x,z))
            x+=sx
        z+=sz;j+=1
    c=c[:nmax] if len(c)>nmax else c
    for x,z in c:
        p=rotate(Point(x,z),ang,origin=(0,0));f=int(rng.choice([18,20,22]));tow.append([p.x,p.y,math.radians(-ang)+math.pi/2*rng.integers(2),f,int(rng.integers(3))]);occ.append(p.buffer(24))
    print('tháp',len(c))
towers(apt,31,96,88,60,av=Point(PT(1350,800)).buffer(75));towers(towr,27,82,70,8)
su=PT(655,338);marks.append(['twin',*su,math.radians(-27)])
for n,c in(('ptower',(1932,226)),('glass',(925,352)),('wonder',(1100,415)),('fountain',(1606,234)),('pagoda',(286,96)),('torii',(322,150)),('club',None)):
    p=PT(*c) if c else PT(*npx([(372,338)])[0]);marks.append([n,*p,0])
# trường học trong khu ở
for c in((805,240),(935,215),(1400,650),(1580,760)):
    p=PT(*c);E(translate(rotate(tpl(2,58),31 if c[1]>400 else 7),p[0]+22,p[1]),13,3,1)
# ---------------- golf ----------------
g5=Z5.buffer(-22);gl=[];fair=[];grn=[];bun=[];x0,z0,x1,z1=Z5.bounds;tk=[Point(PT(*npx([(372,338)])[0])).buffer(110)]
def snake(L,w,n=5):
    p=np.array([rng.uniform(x0,x1),rng.uniform(z0,z1)]);a=rng.uniform(0,6.3);P=[p]
    for _ in range(n):a+=rng.uniform(-.55,.55);p=p+L/n*np.array([math.cos(a),math.sin(a)]);P.append(p)
    return LineString(P).buffer(w).union(Point(P[2]).buffer(w*1.7)).buffer(14).buffer(-14),P
def fill(n,L,w,out,sep):
    t=0
    while len(out)<n and t<9000:
        t+=1;q,P=snake(rng.uniform(*L),rng.uniform(*w))
        if g5.contains(q) and not any(q.intersects(o) for o in tk):out.append((q,P));tk.append(q.buffer(sep))
gv=[]
bd=LineString(Z5.exterior.coords);k=30
while k<bd.length:
    p=bd.interpolate(k);q=bd.interpolate(k+2);a=math.atan2(q.y-p.y,q.x-p.x);c=Z5.representative_point();nrm=(-math.sin(a),math.cos(a));s=1 if Z5.contains(Point(p.x+nrm[0]*30,p.y+nrm[1]*30)) else -1
    if (k//330)%3!=2:gv.append([p.x+nrm[0]*22*s,p.y+nrm[1]*22*s,-a+(0 if s>0 else math.pi),9]);tk.append(Point(gv[-1][:2]).buffer(16))
    k+=27
villa+=gv
fill(13,(230,420),(17,32),gl,7);fill(40,(200,360),(14,20),fair,6)
for q,P in gl:water+=geoms(q)
WAT=unary_union(water);print('golf hồ',len(gl),'đường bóng',len(fair));flags=[]
for q,P in fair:
    e=P[-1];grn.append(Point(e).buffer(15,quad_segs=8));flags.append([float(e[0]),float(e[1])])
    for _ in range(2):
        a=rng.uniform(0,6.3);bun.append(Point(e[0]+22*math.cos(a),e[1]+22*math.sin(a)).buffer(6.5).union(Point(e[0]+22*math.cos(a)+6,e[1]+22*math.sin(a)+3).buffer(5)))
# ---------------- cây ----------------
occ=unary_union(occ);noT=unary_union([ARC,WAT.buffer(3),occ.buffer(4)]);shapely.prepare(noT)
def scat(P,per,k,smin=2.4,smax=5):
    n=int(P.area/per);x0,z0,x1,z1=P.bounds;m=int(n*(x1-x0)*(z1-z0)/max(P.area,1));q=np.column_stack([rng.uniform(x0,x1,m),rng.uniform(z0,z1,m)]);shapely.prepare(P);q=q[shapely.contains_xy(P,q[:,0],q[:,1])];q=q[~shapely.contains_xy(noT,q[:,0],q[:,1])]
    for a,b in q:trees.append((a,b,rng.uniform(smin,smax),k))
for g,d in parks:
    if g is kiyo: scat(g,190,1);scat(g,170,0)
    elif g is not wond: scat(g.intersection(SITE),105/d,0)
for g in(uni1,uni2,uni3,apt,towr,vin,mall):scat(g,170,0,2.4,4.6)
for g in(gvil,coll,hk):scat(g,230,0,2,3.6)
scat(Point(PT(1235,440)).buffer(58),190,2,2.6,3.8);scat(jap,260,1,2,3.6);scat(wond,330,2,2.6,4.4)
noT=unary_union([q.buffer(5) for q,_ in fair]+[WAT.buffer(4)]+[Point(v[:2]).buffer(13) for v in gv]+[b.buffer(3) for b in bun]);shapely.prepare(noT);scat(Z5,120,0,2.4,5)
for l,w in roads:
    for o in([-w/2-4.5,w/2+4.5]+([0] if w>=28 else [])):
        q=l.parallel_offset(abs(o),'left' if o<0 else 'right') if o else l
        if q.is_empty: continue
        for d in np.arange(6,q.length,13 if o else 15):
            p=q.interpolate(d)
            if not WAT.contains(p):trees.append((p.x,p.y,rng.uniform(2.6,3.8),2 if (w>=36 and o) else 0))
print('cây',len(trees),'dãy phố',len(row),'biệt thự',len(villa),'khối',len(ext),'tháp',len(tow))
# ---------------- mặt đất vẽ thành ảnh ----------------
def tile(name,bx,px,dr):
    Wd,Ht=int((bx[2]-bx[0])/px),int((bx[3]-bx[1])/px);im=Image.new('RGB',(Wd,Ht),(104,146,68));d=ImageDraw.Draw(im);f=lambda P:[((x-bx[0])/px,(z-bx[1])/px) for x,z in P]
    def pg(g,c):
        for q in geoms(g):
            if q.interiors:  # có lỗ: tô qua mặt nạ để không phủ kín phần giữa
                m=Image.new('L',im.size);dm=ImageDraw.Draw(m);dm.polygon(f(q.exterior.coords),fill=255)
                for r in q.interiors:dm.polygon(f(r.coords),fill=0)
                im.paste(c,(0,0),m)
            else:d.polygon(f(q.exterior.coords),fill=c)
    dr(d,f,pg,px);a=np.asarray(im).astype(np.float32);nz=lambda k:np.asarray(Image.fromarray(rng.integers(0,255,(Ht//k+2,Wd//k+2),np.uint8)).resize((Wd,Ht),Image.BICUBIC)).astype(np.float32)/255-.5
    n=1+.16*nz(60)+.10*nz(9)+.07*nz(3);im=Image.fromarray(np.clip(a*n[...,None],0,255).astype(np.uint8));im.save(f'{O}/{name}.jpg',quality=90);print(name,im.size)
def strip(d,f,l,w,c,px):
    q=l.buffer(w/2,cap_style='flat')
    for z in geoms(q):d.polygon(f(z.exterior.coords),fill=c)
def city(d,f,pg,px):
    pg(SITE,(112,152,74))
    for g in(uni1,uni2,uni3):pg(g,(126,166,84))
    for g in(gvil,coll,hk,jap,mall,vin,startup):pg(g,(206,198,184))
    pg(wond,(222,204,164));pg(apt.buffer(-6),(120,160,80));pg(towr,(120,160,80));pg(PARK.difference(wond),(96,146,62));pg(lag.buffer(34),(240,224,184));pg(kiy.buffer(9),(200,190,166));pg(lake.buffer(8),(214,206,192))
    for q in lots:d.polygon(f(q),fill=(188,186,176))
    for q in streets:d.polygon(f(q),fill=(204,200,190))
    for q in streets:
        c=Polygon(q).buffer(-3.6,join_style='mitre')
        for z in geoms(c):d.polygon(f(z.exterior.coords),fill=(98,101,106))
    for g,_ in parks[:1]+parks[2:4]+parks[8:]:
        c=g.centroid
        for r in(.32,.62,.86):
            q=scale(g,r,r,origin=c).exterior;d.line(f(q.coords),fill=(222,212,190),width=max(2,int(3.6/px)))
        for a in range(0,180,45):
            q=rotate(LineString([(c.x-900,c.y),(c.x+900,c.y)]),a+12,origin=c).intersection(g)
            for z in getattr(q,'geoms',[q]):
                if z.geom_type=='LineString' and not z.is_empty:d.line(f(z.coords),fill=(222,212,190),width=max(2,int(3/px)))
    for g in(uni1,uni2,uni3,apt):
        for a,st in((31,104),(121,104)):
            Q=rotate(g,-a,origin=(0,0));x0,z0,x1,z1=Q.bounds
            for z in np.arange(z0,z1,st):
                q=rotate(LineString([(x0,z),(x1,z)]).intersection(Q),a,origin=(0,0))
                for t in getattr(q,'geoms',[q]):
                    if t.geom_type=='LineString' and not t.is_empty:d.line(f(t.coords),fill=(216,206,186),width=int(5.5/px))
    pg(T_.buffer(46),(190,84,58));pg(T_.buffer(34),(98,168,72))
    for e in occ.geoms:pg(e.buffer(5),(214,208,196))
    for l,w in roads:strip(d,f,l,w+12,(212,206,196),px)
    for l,w in roads:strip(d,f,l,w,(84,87,93),px)
    for l,w in roads:
        if w>=28:strip(d,f,l,5.5,(110,156,76),px)
        for o in([w/4+1.4] if w>=28 else [0]):
            for s in(-1,1) if o else (1,):
                q=l.parallel_offset(o,'left' if s<0 else 'right') if o else l
                for t in np.arange(0,q.length-5,12):
                    p,r=q.interpolate(t),q.interpolate(t+5);d.line(f([(p.x,p.y),(r.x,r.y)]),fill=(236,236,230),width=1)
        for s in('left','right'):
            q=l.parallel_offset(w/2-1,s)
            if not q.is_empty and q.geom_type=='LineString':d.line(f(q.coords),fill=(228,228,222),width=1)
def golf(d,f,pg,px):
    pg(Z5,(88,140,58));pg(Z5.exterior.buffer(4).intersection(Z5),(206,200,188))
    for q,_ in fair:pg(q.buffer(4),(112,166,66));pg(q,(142,196,84))
    for g in grn:pg(g,(166,220,104))
    for g in bun:pg(g,(244,232,202))
    for q,_ in gl:pg(q.buffer(3),(196,196,140))
    for v in gv:pg(Point(v[:2]).buffer(12),(196,190,176))
    pg(Point(PT(*npx([(372,338)])[0])).buffer(88),(214,206,190))
b=SITE.bounds;xm=(b[0]+b[2])/2;px=(xm-b[0]+8)/8192
bA=(b[0]-8,b[1]-8,b[0]-8+8192*px,b[3]+8);bB=(bA[2],bA[1],b[2]+8,bA[3]);bG=(Z5.bounds[0]-8,Z5.bounds[1]-8,Z5.bounds[2]+8,Z5.bounds[3]+8)
if '--notex' not in sys.argv:tile('city_a',bA,px,city);tile('city_b',bB,px,city);tile('city_g',bG,.5,golf)
# ---------------- xung quanh: kênh, đường lớn, nhà hiện hữu ----------------
canal=[]
for x,g in zip(pq.read_table(G+'/water.parquet').to_pylist(),shapely.from_wkb(np.array(pq.read_table(G+'/water.parquet')['geometry'].to_pylist(),object))):
    n=(x['names'] or {}).get('primary') or ''
    if g.geom_type!='LineString' and n in('Kinh Thầy Cai','Kinh An Hạ','kênh Sáng','Kênh Cầu Bông','Kinh Xáng','Rạch Tra','Kinh Địa Phận'):
        q=shapely.transform(g,ll).buffer(0).intersection(box(-6500,-5200,7500,6000));canal+=geoms(q)
def chain(names,cls,a,b,bb):
    """dò đường ngắn nhất theo tên trên mạng đường Overture"""
    import heapq,collections
    N=collections.defaultdict(list);kk=lambda p:(round(p[0],6),round(p[1],6))
    for r in pq.read_table(G+'/allroads.parquet').to_pylist():
        if r['class'] not in cls: continue
        n=(r['names'] or {}).get('primary') or '';w=1 if any(s in n for s in names) else 5;g=shapely.from_wkb(r['geometry'])
        if g.geom_type!='LineString' or not g.intersects(box(*bb)): continue
        c=[kk(p) for p in g.coords]
        for u,v in zip(c,c[1:]):
            d=math.dist(u,v)*w;N[u].append((v,d));N[v].append((u,d))
    s=min(N,key=lambda p:math.dist(p,a));t=min(N,key=lambda p:math.dist(p,b));D={s:0};P={};Q=[(0,s)]
    while Q:
        c,u=heapq.heappop(Q)
        if u==t: break
        if c>D[u]: continue
        for v,w in N[u]:
            if c+w<D.get(v,9e9):D[v]=c+w;P[v]=u;heapq.heappush(Q,(c+w,v))
    o=[t]
    while o[-1]!=s:o.append(P[o[-1]])
    return o[::-1]
bb=(106.46,10.80,106.68,10.985)
ql=chain(['Lê Quang Đạo','Phan Văn Khải','Quốc lộ 22','An Hạ'],('trunk','primary'),(106.6135,10.8445),(106.500,10.956),bb)
v3=chain(['ành đai 3','Quốc lộ 22','Nguyễn Văn Bứa'],('motorway',),(106.536,10.840),(106.6100,10.945),bb)
def path(c,st=25,sm=9):
    l=LineString(ll(c));P=np.array([l.interpolate(d).coords[0] for d in np.arange(0,l.length,st)]);k=sm
    P=np.stack([np.convolve(np.pad(P[:,i],k//2,'edge'),np.ones(k)/k,'valid') for i in(0,1)],1);return P[(np.abs(P[:,0])<9500)&(np.abs(P[:,1])<9500)].round(1).tolist()
QL,V3=path(ql),path(v3);print('QL22',len(QL)*25,'m  VĐ3',len(V3)*25,'m; VĐ3 cách ranh dự án %.0f m'%LineString(V3).distance(SITE))
t=pq.read_table(G+'/bld.parquet');g=shapely.from_wkb(np.array(t['geometry'].to_pylist(),object));b_=shapely.bounds(g);w0=back(-5200,4300);w1=back(6300,-4300);k=(b_[:,0]>w0[0])&(b_[:,2]<w1[0])&(b_[:,1]>w0[1])&(b_[:,3]<w1[1]);g=shapely.transform(g[k],ll);c=shapely.centroid(g);A=shapely.area(g)
bad=unary_union([SITE.buffer(4),Z5,LineString(QL).buffer(34),LineString(V3).buffer(36)]+canal);shapely.prepare(bad);k=~shapely.intersects(bad,g)&(A>45);g,A,c=g[k],A[k],c[k]
D=shapely.distance(SITE,c);k=(D<1700)|(rng.random(len(g))<np.clip(1.4-D/2600,.12,1))&(A>70)|(A>900);g,A=g[k],A[k]
bl=[]
for q,a in zip(shapely.minimum_rotated_rectangle(g),A):
    P=np.array(q.exterior.coords);e1,e2=P[1]-P[0],P[2]-P[1];l1,l2=np.linalg.norm(e1),np.linalg.norm(e2);m=P[:4].mean(0);f=math.sqrt(min(1,a/max(1,l1*l2)))
    bl.append([round(m[0],1),round(m[1],1),round(-math.atan2(e1[1],e1[0]),3),round(l1*f,1),round(l2*f,1),round(float(rng.uniform(9,13) if a>900 else rng.choice([4,5,7.5,8,11,14],p=[.3,.2,.2,.16,.1,.04])),1)])
print('nhà xung quanh',len(bl))
im=Image.open(G+'/now.png').convert('RGB');a=np.asarray(im).astype(int);N=150000;q=np.column_stack([rng.uniform(-4800,5800,N),rng.uniform(-3500,3500,N)]);u=((q[:,0]/S+1000)/1.5+150).astype(int);v=((q[:,1]/S+400)/1.5+400).astype(int);ok=(u>0)&(u<a.shape[1])&(v>0)&(v<a.shape[0]);p=a[np.clip(v,0,a.shape[0]-1),np.clip(u,0,a.shape[1]-1)]
ok&=(p[:,1]>p[:,0]+6)&(p.sum(1)<230)&~shapely.contains_xy(bad,q[:,0],q[:,1]);out=q[ok];print('cây ngoài',len(out))
r1=lambda L:[[round(float(x),2) for x in t] for t in L];pol=lambda L:[[[[round(x,1),round(z,1)] for x,z in r.coords] for r in [q.exterior,*q.interiors]] for q in L]
json.dump({'origin':[LON0,LAT0],'site':pol([SITE])[0][0],'golf':pol([Z5])[0][0],'zones':[pol([max(geoms(z),key=lambda q:q.area)])[0][0] for z in(Z1,Z2,Z3,Z4,Z5)],'tiles':[['city_a',bA],['city_b',bB],['city_g',bG]],'water':pol(water),'canal':pol(canal),'rows':r1(row),'villas':r1(villa),'ext':ext,'towers':r1(tow),'marks':marks,'flags':r1(flags),'trees':r1(trees),'out':r1(out),'bl':bl,'ql':QL,'v3':V3,'roads':[[r1(l.coords),w] for l,w in roads]},open(O+'/city.json','w'))
# ranh cho lớp bản đồ (engine: area name=...)
j=json.load(open(O+'/areas.json'));gj=json.load(open(O+'/geo.json'));ox,oy=(X0-gj['X0'])*gj['K'],(Y0-gj['Y0'])*gj['K'];r=gj['K']/K
for n,z in(('Dự án',SITE),('Khu 1',Z1),('Khu 2',Z2),('Khu 3',Z3),('Khu 4',Z4),('Khu 5',Z5)):
    q=max(geoms(z),key=lambda q:q.area).simplify(2);j[n]=[[round(x*r+ox,1),round(-z_*r+oy,1)] for x,z_ in q.exterior.coords]
json.dump(j,open(O+'/areas.json','w'),ensure_ascii=False)
json.dump({'ql':[back(*p) for p in QL[::6]],'v3':[back(*p) for p in V3[::6]]},open(O+'/lines.json','w'))
print('diện tích %.0f ha; golf %.0f ha; khu'%(SITE.area/1e4,Z5.area/1e4),[round(z.area/1e4) for z in(Z1,Z2,Z3,Z4)],'gốc',LON0,LAT0)
