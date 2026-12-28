"""Sa hình tập 2 - Bài 2: dừng xe nhường đường cho người đi bộ. Một cú máy liền: vạch đi bộ -> trong xe (loa) -> biển, vạch -> côn, phanh -> canh gương trái -> đo khoảng cách -> đi tiếp -> xe 07 làm mẫu hai lỗi -> dốc bài 3."""
from sahinh import *
from cabin import *
RED,GRN,BLU,YEL,NAV='#d71920','#0f8a4b','#0b62a8','#8a6a00','#0c1f33'
S=San(SIGN); X=Khoang('05'); XC=1.75; bpy.context.scene.camera.data.clip_start=.03
VD,MUI=20.0,2.2                                                       # mép vạch dừng; tâm xe -> thanh cản trước
# ---------- mốc thời gian ----------
tC=T('giam',0,1,-1.55); tB=T('giam',1,d=.75)                          # đạp côn; rà phanh
tD=T('moc',1,1,-.15); YD=VD-MUI-.35                                   # dừng hẳn, cách vạch 0,35 m
tN=T('di',1,d=.25); t0=T('di',1,1,-.3)                               # bắt đầu nhả côn; lăn bánh
END=T('loi',1); t2=T('loa2',0,d=1.0); t3=T('loa2',1,d=1.0)
yf=pchip([0,tC,tB+1.2,tD-1.2,tD,t0,t0+1.0,T('loa2',0),T('loa2',1),END,TOTAL],[-5.2,VD-MUI-5.0,VD-MUI-2.7,YD-.42,YD,YD,YD+.25,22.6,29.0,41.2,41.25])
v=lambda t:max(0,(yf(t+.06)-yf(t-.06))/.12)
def step(*k): f=pchip([a for a,_ in k],[b for _,b in k]); return f
con=step((0,0),(tC,0),(tC+.6,1),(tN,1),(tN+1.3,.55),(t0+.7,.5),(t0+2.6,0),(END-1.6,0),(END-1,1),(TOTAL,1)); ph=step((0,0),(tB,0),(tB+.6,.40),(tD-1.3,.40),(tD-.5,1),(t0-.4,1),(t0+.05,0),(END-1.8,0),(END-.4,1),(TOTAL,1))
# màn hình thiết bị chấm điểm: tổng thời gian chạy tiếp từ bài 1
G0=24; nS=int(TOTAL)+2
for i in range(nS):
    k=('BÀI 2: DỪNG XE','NHƯỜNG NGƯỜI ĐI BỘ','#ffd84a') if i<t2 else ('BÀI 2: DỪNG XE','KẾT THÚC BÀI: ĐẠT','#5dff9b') if i<t3 else ('BÀI 3: NGANG DỐC','DỪNG VÀ KHỞI HÀNH','#ffd84a'); g=G0+i; X.man(f's{i}',*k,tg=f'{g//60:02d}:{g%60:02d}')
# ---------- xe khác trong sân: xe 07 dừng sớm rồi dừng lố vạch ----------
V=[]; A=lambda *a,**k:V.append(Mover(*a,**k))
c3=Car('#f4f5f6',plate='30A-000.03',sat_hach='03'); c7=Car('#f4f5f6',plate='30A-000.07',sat_hach='07'); c9=Car('#f4f5f6',plate='30A-000.09',sat_hach='09')
A(c3,[p for p in S.S],[(0,2),(TOTAL,2+.62*TOTAL)],r=.1); V[-1].lamp=lambda t:{'noc_vang':True}
A(c9,[(-85.7,92),(-85.7,-20)],[(0,0),(20,9),(TOTAL,96)],r=1); V[-1].lamp=lambda t:{'noc_vang':True}
s1=T('loi',2,d=.45); s2=T('loi',3,d=.75); e1,e2=VD-MUI-1.3,VD-MUI+.75
y7=pchip([0,T('loa2',0),T('loi',0),s1,T('loi',3,d=-.25),s2,TOTAL],[-10.5,-10.5,3.5,e1,e1+.02,e2,e2+.01])
def xe7(t): d=y7(t); b=(t>s1-1.2 and t<T('loi',3,d=-.25)) or t>s2-.7; dung=t>s2; c7.pose((XC,d),0,d,0,0,brake=b,noc_vang=not dung,noc_do=dung)
S.ng[0].pose((-7.2,-6.4,.15),-1.4,0,0)
# dải xanh 50 cm trước vạch dừng: vùng được dừng
vung=flat(R_(.05,VD-.5,3.3,VD),mat('#19c96b',.5,emit=.55),.022,0,'vung')
HD=[o for o in bpy.data.objects if o.parent==X.hd]
a1,a2=T('vung',0,d=.5),T('dung',0,1,.3); a3=T('loi',2,d=-.3)
def update(t):
    d=yf(t); hn=math.exp(-((t-(tN+1.7))/.5)**2); r_=.0016*math.sin(t*61)*hn; dat=t2<=t<t3
    acc=(yf(t+.12)-2*d+yf(t-.12))/.0144; g=max(0,min(1,(t-T('moc',0,d=1.3))/.5))*max(0,min(1,(tD+.5-t)/.5))
    X.pose((XC,d),0,d,0,max(-.012,min(.012,acc*.003))+r_,dict(brake=ph(t)>.2,noc_vang=not dat,noc_xanh=dat),day=1,so=1,phanhtay=0,con=con(t),phanh=ph(t),xn=0,nhay=False,den='xanh' if dat else None,man=f's{min(int(t),nS-1)}',tayP='volang',tayT='volang',rpm=.85+.45*hn+.12*min(1,v(t)),kmh=v(t)*3.6,nhin=.55*g)
    for o in HD: o.hide_render=POV0<t<POV1
    vung.hide_render=not(a1<=t<a2 or a3<=t<T('ket',0,d=.3)); xe7(t); [m.update(t) for m in V]
# ---------- máy quay: tọa độ theo xe (l) hoặc theo sân ----------
l=lambda x,y,z:(lambda t:(XC+x,yf(t)+y,z)); K=[]; k=lambda t,p,q,f:K.append((t,p,q,f)); h1=T('hook',1)
k(0,(-.7,10.6,1.75),(2.35,20.0,1.05),56); k(h1-.35,(-.3,12.4,1.65),(2.1,21.5,1.0),56); k(h1+1.5,(-2.7,9.5,1.9),(1.6,1.0,.75),52); k(T('loa1',0,d=-1.1),l(-2.3,3.2,1.6),l(0,-.3,.85),52)
k(T('loa1',0,d=-.1),l(-1.15,-.05,1.24),l(-.1,.65,1.0),60); k(T('loa1',0,d=.8),l(-.40,.14,1.17),l(-.03,.70,1.035),52); k(T('loa1',0,1,-.2),l(-.38,.15,1.17),l(-.03,.70,1.035),51)
k(T('bien',0,d=.25),l(-.30,1.7,1.75),(5.2,14.6,1.9),58); k(T('bien',0,d=.75),(.6,7.6,1.95),(5.1,14.8,2.1),54); k(T('bien',0,d=1.75),(.1,12.0,2.0),(4.35,18.7,2.05),50); k(T('bien',0,1),(.2,12.4,2.0),(4.35,18.8,2.05),50)
k(T('bien',1,d=1.0),(-1.6,14.4,3.4),(1.4,21.4,0),56); k(T('bien',1,1),(-1.7,14.7,3.5),(1.3,22.2,0),56); k(T('vung',0,d=1.0),(-2.3,18.2,2.0),(1.75,19.2,.1),54); k(T('vung',0,1),(-2.35,18.0,1.9),(1.75,19.0,.12),54)
k(T('giam',0,d=0.25),l(-2.0,1.0,1.45),l(0,.1,1.0),56); k(T('giam',0,d=0.7),l(-1.25,-.05,1.27),l(-.1,.65,1.0),60); k(T('giam',0,d=1.15),l(-.42,.12,1.19),l(-.05,.95,.97),62); k(T('giam',0,d=1.6),l(.05,.13,1.03),l(-.24,.85,.64),70); k(T('giam',0,d=2.05),l(-.06,.46,.66),l(-.38,.82,.42),80); k(T('giam',0,d=2.5),l(-.43,.50,.61),l(-.43,.80,.36),88); k(T('giam',1,1,-.1),l(-.43,.51,.60),l(-.43,.80,.36),86)
k(T('moc',0,d=.45),l(-.06,.42,.68),l(-.38,.80,.50),78); k(T('moc',0,d=1.0),l(-.10,.10,1.12),l(-.50,.9,1.0),68); k(T('moc',0,d=1.9),l(-.36,-.24,1.235),l(-.98,.62,1.0),58); k(T('moc',1,1,.1),l(-.36,-.23,1.235),l(-1.0,.62,.98),56); k(T('moc',2,1,-1.2),l(-.36,-.23,1.235),l(-.98,.62,1.0),56)
k(T('dung',0,d=-.35),l(-1.35,.35,1.25),l(-1.0,2.0,.7),62); k(T('dung',0,d=.7),(-1.5,19.55,.62),(1.5,19.62,.28),50); k(T('dung',0,1,.1),(-1.35,19.75,.58),(1.5,19.66,.27),48)
k(T('di',0,d=0.2),l(-2.0,1.0,1.45),l(0,.1,1.0),56); k(T('di',0,d=0.6),l(-1.25,-.05,1.27),l(-.1,.65,1.0),60); k(T('di',0,d=1.0),l(-.42,.12,1.19),l(-.05,.95,.97),62); k(T('di',0,d=1.4),l(.05,.13,1.03),l(-.24,.85,.64),70); k(T('di',0,d=1.8),l(-.06,.46,.66),l(-.38,.82,.42),80); k(T('di',0,d=2.25),l(-.43,.50,.61),l(-.43,.80,.36),88); k(t0+.35,l(-.43,.51,.60),l(-.43,.80,.36),86)
k(t0+.8,l(-.05,.44,.68),l(-.36,.80,.50),78); k(t0+1.35,l(.10,.12,1.05),l(-.02,.75,.98),66); k(T('loa2',0,d=.2),l(-.02,.07,1.16),l(-.04,.70,1.03),54); k(T('loa2',1,d=1.6),l(-.02,.06,1.16),l(-.04,.70,1.03),53)
k(T('loa2',1,1,-.55),l(-.30,.15,1.18),l(-.5,1.5,1.0),60); k(T('loi',0,d=.35),l(-1.9,.3,1.7),l(-2.6,-3.5,.8),62); k(T('loi',0,d=1.9),(-3.0,24.6,3.6),(1.5,14.5,.3),56); k(T('loi',1,1),(-3.0,23.6,3.1),(1.6,15.0,.3),55)
k(T('loi',2,d=.9),(-2.5,18.9,1.5),(1.7,18.6,.15),54); k(T('loi',2,1,.1),(-2.5,19.0,1.45),(1.7,18.7,.15),54); k(T('loi',3,d=.9),(-2.4,19.9,1.25),(1.7,19.8,.2),54); k(T('loi',4,d=.6),(-2.5,20.6,1.5),(1.7,19.6,.3),54); k(T('loi',4,1),(-2.6,21.2,1.9),(1.7,19.0,.4),54)
k(T('ket',0,d=1.1),(-3.0,27.5,4.6),(1.2,18.6,.2),56); k(T('ket',0,1,-.2),(-3.0,29.0,5.2),(1.0,20.0,.2),56); k(T('ket',1,d=.9),(-1.6,28.0,4.6),(1.6,47,1.0),54); k(TOTAL,(-1.2,29.8,4.6),(1.7,46,-.2),52)
CAM=Camera(K); POV0,POV1=T('moc',0,d=.8),T('dung',0,d=-.6)
TR=[(0,0),(T('loa1',0,d=-.6),0),(T('loa1',0,d=.6),.42),(T('loa1',0,1,-.2),.42),(T('bien',0,d=.7),0),(T('giam',0,d=.6),0),(T('giam',0,d=1.8),.55),(T('moc',0,d=.5),.5),(T('moc',0,d=1.8),.1),(T('dung',0,d=0),0),(T('di',0,d=.5),0),(T('di',0,d=1.5),.55),(t0+.5,.55),(T('loa2',0,d=.2),.42),(T('loa2',1,1,-.4),.4),(T('loi',0,d=.6),0),(TOTAL,0)]; EXPO=pchip([a for a,_ in TR],[b for _,b in TR])
# ---------- chữ trên hình ----------
Lb=lambda text,p,a,b,c=NAV,dx=0,dy=-150:dict(t='label',text=text,p=p,a=a,b=b,c=c,dx=dx,dy=dy); Kd=lambda text,a,b,c=NAV,sub='',y=0:dict(t='card',text=text,sub=sub,a=a,b=b,c=c,y=y); DYN_LABEL=False
OVER=[dict(t='hook',tag='THI SA HÌNH · TẬP 2',l1='VẮNG NGƯỜI',l2='CÓ PHẢI DỪNG?',a=0,b=h1-.05),
 Kd('Bài 2: luôn phải dừng',h1+.1,T('loa1',0,d=-.5),RED,'không dừng: trừ 5 điểm'),
 Lb('Người đi bộ cắt ngang',(4.35,17.4,2.2),T('bien',0,d=1.55),T('bien',0,1,.25),BLU,-230,-200),Lb('Dừng lại',(4.35,19.9,2.2),T('bien',0,d=2.2),T('bien',0,1,.25),RED,60,300),
 Lb('Vạch dừng',(.6,20.15,.02),T('bien',1,d=.6),T('bien',1,1,.1),RED,-120,230),Lb('Vạch đi bộ',(1.6,24.0,.02),T('bien',1,d=1.9),T('bien',1,1,.1),BLU,60,-260),
 Kd('Cách vạch không quá 50 cm',T('vung',0,d=.3),T('giam',0,d=.4),GRN,'tính từ thanh cản trước'),Lb('Dừng trong ô xanh',(1.2,19.75,.03),T('vung',0,d=1.3),T('vung',0,1,.2),GRN,-60,240),
 Kd('1. Đạp côn, rà phanh',T('giam',0,d=1.5),T('moc',0,d=.2),BLU,'cách vạch khoảng 5 m'),
 Lb('Côn',l(-.505,.72,.43),tC-.05,T('giam',1,1,-.05),NAV,-60,-230),Lb('Phanh nhẹ',l(-.355,.72,.43),tB,T('giam',1,1,-.05),RED,120,-230),
 Kd('2. Canh gương trái, dừng hẳn',T('moc',0,d=1.5),T('moc',2,1,.1),BLU,'mốc nhìn tùy từng xe'),
 Lb('Vạch dừng ngay dưới gương',(-1.95,20.15,.02),T('moc',1,d=1.0),T('moc',2,1,.1),RED,40,230),
 Lb('35 cm: ĐẠT',(1.1,19.82,.05),T('dung',0,d=1.1),T('dung',0,1,.2),GRN,60,150),
 Kd('3. Đứng hẳn rồi mới đi',T('di',0,d=.6),t0+.7,BLU,'nhả côn chậm, xe rung thì buông phanh'),
 Lb('Còn đủ 100 điểm',l(-.055,.69,1.02),T('loa2',0,1,-1.1),T('loa2',0,1,.5),GRN,60,330),
 dict(t='table',title='MẤT ĐIỂM Ở BÀI 2',rows=[['-5','Không dừng',T('loi',1)],['-5','Dừng sớm, cách quá 50 cm',T('loi',2)],['-5','Dừng quá vạch',T('loi',3)],['-5','Chết máy, mỗi lần',T('loi',4)]],a=T('loi',0,d=.6),b=T('ket',0,d=1.0)),
 Lb('Dừng sớm',(1.0,VD-1.3,.3),s1,T('loi',2,1,.1),RED,-40,260),Lb('Quá vạch',(1.0,VD+.72,.3),s2-.1,T('loi',4,d=.2),RED,40,270),
 Kd('Côn trước, phanh sau',T('ket',0,d=1.1),T('ket',1,d=.1),GRN,'dừng sát vạch, không quá 50 cm'),
 Kd('Tập 3: Dừng ngang dốc',T('ket',1,d=.5),TOTAL+1,RED,'dừng và khởi hành không trôi xe'),dict(t='cta',text='Theo dõi để học trọn 11 bài sa hình',a=T('ket',2),b=TOTAL+1),
 dict(t='note',text='Mô phỏng 3D minh họa. Lời loa và cách bố trí sân có thể khác tùy trung tâm',a=h1+.2,b=TOTAL)]
# ---------- tiếng ----------
NHAC=.75
SFX=[(0,'boom',.55),(h1+.1,'whoosh',.35),(T('loa1',0,d=-.95),'bingbong',.6),(T('bien',0,d=.5),'whoosh',.35),(T('bien',1,d=.2),'whoosh',.25),(T('giam',0,d=.6),'whoosh',.3),(tC+.1,'gat',.3),(tB+.1,'gat',.25),(T('moc',0,d=.6),'whoosh',.25),(T('dung',0,d=-.2),'whoosh',.35),(T('di',0,d=.4),'whoosh',.3),(T('loa2',0,d=-.95),'bingbong',.7),(T('loi',0,d=.1),'whoosh',.4),(T('ket',1,d=.3),'whoosh',.4)]
ENG=[(0,900,.05),(T('loa1'),950,.05),(tC,950,.055),(tC+.6,820,.045),(tN+.6,820,.045),(tN+1.6,1150,.10),(t0+.9,950,.09),(T('loa2',0),1200,.07),(T('loa2',1),1450,.06),(END,820,.03),(TOTAL,820,.015)]
