"""Tập 1: nhìn hình dạng, màu nền để nhận ra nhóm biển. T(cảnh, câu, end, d) = giây; SIGN(mã) = ảnh biển; TOTAL = độ dài."""
from street import *
sin,cos=math.sin,math.cos
RED,GRN,BLU,YEL,NAV='#d71920','#0f8a4b','#0b62a8','#8a6a00','#0c1f33'
# ---------- con phố ----------
S=Street(y1=400); S.side_road(0,1); S.roundabout(165); S.side_road(165,0,w=8); S.bay(7,9.6,203,236); S.side_road(262,-1); S.side_road(297,-1)
S.solid(-.14,-60,400,.1,Y_); S.solid(.14,-60,400,.1,Y_)
for x in(-3.5,3.5): S.dash(x,-58,400)
for x in(-6.75,6.75): S.solid(x,-60,400,.15) if x<0 else (S.solid(x,-60,202,.15),S.solid(x,237,400,.15))
ZC=119; S.cut.append((ZC-3,ZC+3)); S.zebra(ZC); S.rect(.35,ZC-4.1,6.6,ZC-3.7); S.rect(-6.6,ZC+3.7,-.35,ZC+4.1)
for x,y in((1.75,140),(5.25,140),(1.75,30),(5.25,30)): S.arrow(x,y)
for x,y in((-1.75,60),(-5.25,60)): S.arrow(x,y,math.pi)
for x in(18,30): S.arrow(x,-1.75,math.pi/2); S.arrow(x,1.75,math.pi/2)
for x in np.arange(12,68,6): S.rect(x,-.06,x+2,.06)
for y in np.arange(204,237,6.4): S.rect(7,y-.06,9.5,y+.06)
S.rect(6.95,204,7.07,236)
for y in(262,297): S.rect(-40,y-.06,-9.9,y+.06,Y_)
S.rect(-10.0,262-3.3,-9.6,262-.1)                                   # vạch dừng ở đường có biển STOP
for q in np.arange(297-3.2,297-.3,.75): S.rect(-9.9,q,-9.6,q+.45)    # vạch nhường đường
S.build(seed=7,nohouse=[(11,-9,62,-7.4),(-75,229,-11,254.6),(-75,269,-11,290)],notree=[(8,0,9),(8,42,11),(8,85,13),(8,119,6),(8,138,13),(8,220,24),(-8,262,12),(-8,297,12)])
# công viên nhỏ cạnh hai nhánh đường: vừa thật, vừa chừa chỗ cho máy quay bay qua
for y0,y1 in((231,253.8),(270.2,289)):
    flat(R_(-62,y0,-12.2,y1),mat('#dcdcd6',.8),.1,.14,'bo'); flat(R_(-61.7,y0+.3,-12.5,y1-.3),noisy('grass','#4d8a36','#74ad4b',2.5,.95,.4),.1,.16,'co'); flat(R_(-62,(y0+y1)/2-1,-12.2,(y0+y1)/2+1),noisy('walk','#b8aca0','#cbbfb2'),.1,.18,'loi')
    for i,x in enumerate((-14.8,-31,-38,-45,-52,-59)): obj(tree(1+i%4),(x,y0+4+(i%2)*(y1-y0-8),.2),i*1.3,.95)
# ---------- biển báo ----------
p102=sign(SIGN('P102'),(8.7,-4.5,.13),-math.pi/2,.95,2.0)[0]; sign(SIGN('P102'),(8.7,4.6,.13),-math.pi/2,.95,2.0)
p127=sign(SIGN('P127-50'),(7.75,44,.13),0,.95)[0]; w225=sign(SIGN('W225'),(7.75,88,.13),0,1.1)[0]; sign(SIGN('I423b'),(7.7,ZC-2.6,.13),0,.8); sign(SIGN('I423b'),(-7.7,ZC+2.6,.13),math.pi,.8)
r303=sign(SIGN('R303'),(7.85,143,.13),0,1.0)[0]; i408,s505=sign(SIGN('I408'),(10.15,202.6,.13),0,.85,2.05,sub=SIGN('S505a-oto-con'),sub_w=.85)
r122=sign(SIGN('P122'),(-10.4,262-4.4,.13),-math.pi/2,1.0,2.0)[0]; w208=sign(SIGN('W208'),(-10.4,297-4.4,.13),-math.pi/2,1.1,2.0)[0]
# ---------- xe tập lái (nhân vật chính) ----------
t0=T('bi-quyet',0,d=-.15); arc=[(11.3*cos(a),165+11.3*sin(a)) for a in np.linspace(-1.02,1.02,12)]
hp=Path([(5.25,-30),(5.25,150)]+arc+[(5.25,180.5),(5.25,207),(8.35,214.5),(8.35,225)],4); far=lambda y:float(np.interp(y,hp.p[:120,1],hp.s[:120])) if y<150 else None
dEnd=hp.len-1.32-1.0; dIn=30+150; dOut=dIn+(hp.len-dIn)-(225-180.5)-1.2
hero=Mover(Car('#f4f5f6',tap_lai=True),hp,[(0,9),(1.7,22.6),(t0,22.7),(T('cam'),30+27),(T('cam',1),30+44),(T('nguy-hiem'),30+77),(T('nguy-hiem',1),30+110.5),(T('nguy-hiem',2,1),30+112.2),(T('hieu-lenh',0,d=.4),30+112.4),(T('hieu-lenh',2),30+147),(T('chi-dan',0),dOut+3),(T('phu',0),dEnd-9),(T('phu',0,1),dEnd-.1),(TOTAL,dEnd)])
hero.lamp=lambda t:dict(right=int(t*3)%2==0 and (t<t0 or T('chi-dan',1)-1.5<t<T('phu',0,1)),**({'brake':False} if t>T('phu',1) else {}))
HY=lambda t:hp.at(hero.d(t))
V=[hero]; A=lambda *a,**k:V.append(Mover(*a,**k))
# đường một chiều: xe đi ra ngược mặt mình
A(Car('#2d5f9e','suv',plate='51K-000.00'),[(60,1.6),(14,1.6),(-1,1.6)],[(-1,8),(2.6,43.8),(9,43.8)],hold=False)
A(Bike('#c8202c'),[(60,-1.5),(9,-1.5),(6.2,3),(6.2,130)],[(-.6,16),(2.9,51.5),(5,66),(12,140)],hold=False); A(Bike('#e2e5e8',shirt='#c98a3c',helmet='#d8322a'),[(64,-.4),(9.5,-.6),(6.4,6),(6.4,120)],[(0,14),(4.3,51),(6.2,64),(12.5,130)],hold=False)
A(Car('#d9a514',plate='51F-000.00'),[(70,1.6),(20.5,1.6),(10,1.6)],[(0,4),(4.6,48),(9,48)],hold=False)
# chiều ngược lại
for i,(o,x,y,t1,v) in enumerate([(Bike('#2255aa',shirt='#7a9a5a'),-5.6,40,0,7),(Car('#9aa3ab',plate='30A-000.00'),-1.9,75,1.5,9),(Bike('#f0f0f0',shirt='#b04a5a',helmet='#2a4a8a'),-5.2,98,3,8.5),(Truck(),-5.1,112,6.5,8),(Bike('#1c8a5a',shirt='#efe7d6'),-2.6,113,9.5,9),(Car('#7a1f2b','suv',plate='30A-000.00'),-1.9,114,11.5,9)]): A(o,[(x,y),(x,-58)],[(t1-.01,0),(t1+(y+56)/v,y+56)],hold=False,r=1) if t1 else A(o,[(x,y),(x,-58)],[(-1,0),(12,96)],hold=False,r=1)
# qua đường
k0=T('nguy-hiem',0,d=.1)
for i,(dx,dy,sh,kid,sp) in enumerate([(0,.5,'#fbfbfa',1,1.5),(.75,-.4,'#fbfbfa',1,1.5),(1.6,.35,'#d97a9a',0,1.5),(2.6,-.5,'#fbfbfa',1,1.52),(3.2,.7,'#fbfbfa',1,1.5)]):
    q=Person(sh,'#223f78' if kid else '#4a3b34',kid=bool(kid),hat=not kid); m=Mover(q,[(8.6+dx,ZC+dy),(-9.4,ZC+dy)],[(k0-3,.0),(k0,.05),(k0+12,.05+12*sp)],r=1); m.z=lambda p:.15 if abs(p[0])>7.1 else 0; V.append(m); EM=m if i==3 else (EM if i else None)
A(Car('#b9382f',plate='30A-000.00'),[(-1.9,175),(-1.9,60)],[(13,8),(k0+1.8,49.2),(T('hieu-lenh',0,d=1.2),49.4),(T('hieu-lenh',2),82)],hold=False,r=1); A(Bike('#e0a020',shirt='#4a6fa5'),[(2.0,40),(2.0,140)],[(13,8),(k0+2.6,71.6),(T('hieu-lenh',0,d=.5),71.8),(T('hieu-lenh',1),88)],hold=False,r=1)
# vòng xuyến
rr=[(9.6*cos(a),165+9.6*sin(a)) for a in np.linspace(-2.6,2.4,26)]; A(Bike('#c8202c',shirt='#e8d9b0'),rr,[(T('hieu-lenh',0),0),(T('hieu-lenh',2,1,1.4),44)],hold=False,r=1); rr=[(13.6*cos(a),165+13.6*sin(a)) for a in np.linspace(.9,3.6,18)]; A(Car('#2f7d54',plate='30A-000.00'),rr+[(-15.5,152)],[(T('hieu-lenh',0),2),(T('hieu-lenh',2,1),36)],hold=False,r=1)
A(Car('#d8dadd','suv',plate='30A-000.00'),[(60,167.2),(19.4,167.2),(5,167.2)],[(T('hieu-lenh',0),20),(T('hieu-lenh',2),39.6),(T('chi-dan',1),39.6)],hold=False)
# bãi đỗ + dòng xe trên đường ưu tiên
for y,c,kd in((226.8,'#33383f','sedan'),(233.2,'#b8433a','suv')): Car(c,kd,plate='30A-000.00').pose((8.35,y),0)
st=T('chi-dan')
for i,(kd,x,t1,v) in enumerate([('b',-5.4,st-1,8),('c',-1.9,st+1.5,9),('b',-2.4,st+4.6,9),('t',-5.1,st+6.5,8.5),('c',-5.3,st+11.2,9.5),('b',-5.6,st+13,9),('c',-1.9,st+13.6,9.5),('b',-2.2,st+16.3,9),('c',-5.2,st+17.7,9.5),('b',-5.4,st+20.5,8),('c',-1.9,st+21.5,9),('b',-5.6,st+24,8),('c',-5.1,st+27,9)]):
    o={'b':lambda:Bike(['#c8202c','#2255aa','#1c8a5a','#e2e5e8'][i%4],shirt=['#e9e4d8','#b04a5a','#4a6fa5','#c98a3c'][i%4],helmet=['#f4f5f7','#d8322a','#26406e'][i%3]),'c':lambda:Car(['#f0f1f2','#2d5f9e','#33383f','#d9a514','#b9382f'][i%5],['sedan','suv'][i%2],plate='51F-000.00'),'t':lambda:Truck('#c8742a')}[kd](); A(o,[(x,372),(x,186)],[(t1-7,0),(t1-7+182/v,182)],hold=False,r=1)
for i,(kd,x,t1) in enumerate([('c',1.9,st+8.4),('b',5.6,st+10.4),('c',5.3,st+14.6),('b',2.4,st+17.4),('c',1.9,st+20.6),('b',5.7,st+23.4)]): A(Car(['#c23a30','#eceef0','#4d7a8c'][i%3],plate='51F-000.00') if kd=='c' else Bike(['#1c8a5a','#c8202c'][i%2],shirt='#d9cdb4'),[(x,186),(x,380)],[(t1-6,0),(t1+14.6,185)],hold=False,r=1)
# STOP: dừng hẳn rồi mới đi; tam giác ngược: nhường xe trên đường ưu tiên
ts=T('stop',1); sx=52-13.0
A(Car('#d5302b',plate='51F-000.00'),[(-64,260.2),(-6,260.2)],[(ts-6,16),(ts+.7,64-10.2-2.35),(TOTAL,64-10.2-2.3)],hold=False)
tn=T('nhuong'); A(Car('#2d5f9e','suv',plate='30A-000.00'),[(-64,295.2),(-6,295.2)],[(tn-4,16),(tn+1.9,64-10.1-2.5),(TOTAL,64-10.1-2.45)],hold=False)
# mũi tên chỉ hướng
C=[Chevrons([(5.25,-4.6),(5.25,-1.2),(20,-1.2)],'#e8202a',.35,1.5,t0+.1,r=3.2),Chevrons([(5.25,-3.6),(5.25,32)],'#19a558',t0-.1,t0+1.2,T('cam',0,d=.6)),Chevrons([(5.25,147)]+arc+[(5.25,183),(5.25,190)],'#1f86e0',T('hieu-lenh',1),T('hieu-lenh',2),T('chi-dan',0,d=.3),step=2,k=1.25)]
def update(t): [q.update(t) for q in V+C]
# ---------- máy quay: một đường bay liền, không cắt ----------
fx=lambda dx,dy,z:(lambda t:(HY(t)[0]+dx,HY(t)[1]+dy,z)); h=T('hook'); al=T('nho-nhanh'); q0=T('hoi')
CAM=Camera([(0,(3.6,-9.4,3.0),(8.75,-4.2,2.15),41),(.45,(3.3,-9.9,3.1),(8.7,-4.1,2.1),41),(2.5,(-2.6,-17.0,4.3),(7.9,-3.0,1.35),43),(t0,(-1.2,-18.6,4.6),(7.4,-1.5,1.2),45),
 (T('bi-quyet',2),fx(-3.4,-11.5,4.8),fx(.4,8,1.0),46),(T('cam',0,d=.35),(7.0,33.2,2.7),(6.9,44,2.0),42),(T('cam',1,1,-.45),(6.9,35.4,2.65),(6.9,45,1.95),42),
 (T('nguy-hiem',0,d=.6),(7.0,76.6,2.7),(6.9,88,2.1),42),(T('nguy-hiem',0,1,-.3),(6.8,78.6,2.8),(6.8,90,1.95),43),(T('nguy-hiem',1,d=.2),(.9,95.5,5.2),(4.6,117,.4),46),(T('nguy-hiem',2,1),(-.6,97.5,4.8),(3.6,116.5,.2),46),
 (T('hieu-lenh',0,d=.7),(6.9,132.4,2.7),(6.9,143,2.1),42),(T('hieu-lenh',1,d=.3),(6.8,133.2,2.8),(6.8,144,2.05),43),(T('hieu-lenh',2,d=.2),(2.5,133,17),(3.0,160,0),52),(T('hieu-lenh',2,1),(3.0,144,24),(3.8,168,0),52),
 (T('chi-dan',0,d=.72),(3.3,186.5,4.4),(7.6,203,1.6),45),(T('chi-dan',0,d=1.1),(6.4,192.5,3.0),(8.9,203,2.1),43),(T('chi-dan',1,1,-.2),(5.9,193.6,3.0),(8.8,204,1.9),44),(T('phu',0,d=.9),(8.4,197.0,2.6),(9.75,203,2.5),43),(T('phu',1,d=.2),(8.3,197.4,2.55),(9.7,203,2.4),43),(T('phu',1,1),(7.4,195.6,2.8),(9.5,204.0,2.1),44),
 (T('stop',0,d=.95),(-9,221,23),(-6,262,0),48),(T('stop',0,1,d=.1),(-19.5,243,12),(-10,261,.8),46),(T('stop',1,d=.15),(-20.8,257.0,2.7),(-10.3,258.7,1.75),43),(T('stop',1,1),(-19.6,257.0,2.6),(-9.8,258.7,1.7),43),
 (T('nhuong',0,d=.6),(-20.8,291.7,2.7),(-10.2,293.5,1.75),43),(T('nhuong',1,1,-.2),(-19.4,291.6,2.9),(-9.2,293.6,1.6),45),
 (al+1.6,(-9,250,25),(0,288,0),50),(T('nho-nhanh',2,1),(-4,236,38),(0,290,0),52),(q0+1.0,(-17.4,258.2,2.5),(-10.4,257.9,2.65),40),(TOTAL,(-16.6,258.3,2.45),(-10.4,257.9,2.65),40)])
# ---------- chữ trên hình ----------
L=lambda text,p,a,b,c=NAV,dx=0,dy=-150:dict(t='label',text=text,p=p,a=a,b=b,c=c,dx=dx,dy=dy); K=lambda text,a,b,c=NAV,sub='',y=0:dict(t='card',text=text,sub=sub,a=a,b=b,c=c,y=y); DYN_LABEL=False
up=lambda p,z:(p[0],p[1],p[2]+z)
OVER=[dict(t='hook',tag='RẼ NHẦM 1 BIỂN',l1='MẤT TỚI',l2='20 TRIỆU ĐỒNG',a=0,b=T('hook',1,d=1.15)),dict(t='src',text='Nghị định 168/2024/NĐ-CP: phạt 18–20 triệu đồng, trừ 4 điểm',a=T('hook',1),b=t0+.2),
 L('Cấm đi ngược chiều',up(p102,.1),.7,t0,RED,-40,-190),
 dict(t='grid',a=T('bi-quyet',0),m=T('bi-quyet',1,d=.2),b=T('cam',0,d=-.35)),
 K('Tròn + viền đỏ = CẤM',T('cam',0,d=.35),T('cam',1,1,.1),RED),L('Tối đa 50 km/h',up(p127,-.1),T('cam',1),T('cam',1,1,-1.0),RED,-330,-70),
 K('Tam giác vàng = NGUY HIỂM',T('nguy-hiem',0,d=.4),T('nguy-hiem',0,1,.45),YEL),L('Trẻ em qua đường',lambda t:(*EM.path.at(EM.d(t)),1.25),T('nguy-hiem',1,d=.2),T('nguy-hiem',2,1,.1),YEL,60,-250),L('Giảm tốc, dừng chờ',lambda t:(HY(t)[0]-.88,HY(t)[1]+.1,.75),T('nguy-hiem',2),T('nguy-hiem',2,1,.15),GRN,-90,215),
 K('Tròn xanh = PHẢI THEO',T('hieu-lenh',0,d=.4),T('hieu-lenh',1,1),BLU,'biển hiệu lệnh'),L('Đi theo chiều mũi tên',(9.4,156.5,.1),T('hieu-lenh',2,d=.2),T('hieu-lenh',2,1,.15),BLU,-330,130),
 K('Vuông xanh = CHỈ DẪN',T('chi-dan',0,d=.6),T('chi-dan',1,1,.1),BLU),L('Nơi đỗ xe',up(i408,-.1),T('chi-dan',1),T('chi-dan',1,1,.2),BLU,-330,-40),
 K('Bảng trắng = BIỂN PHỤ',T('phu',0,d=.4),T('phu',1),NAV,'gắn dưới biển chính để nói rõ thêm'),L('Dành cho ô tô con',s505,T('phu',1),T('phu',1,1,-.9),NAV,-250,170),
 K('Bát giác đỏ = DỪNG HẲN',T('stop',1),T('stop',1,1,.15),RED),L('Dừng trước vạch',(-9.8,259.2,.05),T('stop',1,d=1.0),T('stop',1,1,.1),RED,-150,-230),
 K('Tam giác ngược = NHƯỜNG',T('nhuong',0,d=.15),T('nhuong',1,1,.15),YEL),L('Đường ưu tiên',(-4.5,293.9,.05),T('nhuong',1,d=.3),T('nhuong',1,1,.1),GRN,-60,-150),
 dict(t='table',title='NHỚ NHANH KHI ĐI ĐƯỜNG',rows=[['P127-50','Tròn viền đỏ: cấm',T('nho-nhanh',1)],['W225','Tam giác vàng: nguy hiểm',T('nho-nhanh',1,d=1.1)],['R303','Tròn xanh: phải theo',T('nho-nhanh',2)],['I408','Vuông xanh: chỉ dẫn',T('nho-nhanh',2,d=1.0)],['S505a-oto-con','Bảng trắng: biển phụ',T('nho-nhanh',2,1,-.2)]],a=T('nho-nhanh',0,d=.2),b=T('hoi',0,d=-.05)),
 dict(t='quiz',text='Biển STOP màu đỏ là…',opts=['A. Biển cấm','B. Biển hiệu lệnh'],a=T('hoi',0,d=.5),b=TOTAL+1),dict(t='cta',text='Bình luận đáp án · Theo dõi để học tiếp',a=T('hoi',1),b=TOTAL+1),
 dict(t='note',text='Mô phỏng 3D. Nội dung theo QCVN 41:2024/BGTVT',a=t0+.4,b=TOTAL)]
# ---------- tiếng động (giây, loại, độ to) ----------
SFX=[(.0,'boom',.7),(.3,'engine',.35),(.75,'buzz',.35),(1.5,'brake',.35)]+[(q,'blink',.22) for q in np.arange(.2,t0,.667)]+[(t0-.1,'engine',.35),(T('cam',0,d=-.6),'whoosh',.5),(T('cam',1,d=.8),'pass',.4),(T('nguy-hiem',0,d=-.2),'whoosh',.45),(T('nguy-hiem',0,1,.1),'whoosh',.4),(T('nguy-hiem',1,d=-.4),'brake',.35),(T('nguy-hiem',2,d=.9),'bell',.3),(T('hieu-lenh',0,d=-.1),'whoosh',.5),(T('hieu-lenh',0,d=.5),'engine',.3),(T('hieu-lenh',2,d=-.5),'whoosh',.45),(T('chi-dan',0,d=0),'whoosh',.5),(T('phu',0,1,-.2),'thud',.25),(T('stop',0,d=.2),'whoosh',.5),(ts+.1,'brake',.4),(T('stop',1),'boom',.4),(T('nhuong',0,d=-.5),'whoosh',.45),(T('nhuong',1,d=.6),'pass',.4),(al,'whoosh',.5),(q0-.2,'whoosh',.5),(q0+.5,'quiz',.4)]
