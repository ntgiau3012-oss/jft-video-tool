"""Sa hình tập 3 - Bài 3: dừng và khởi hành xe ngang dốc. Một cú máy liền: xe 09 tụt dốc -> loa -> biển, vạch -> dặn 3 việc -> lên dốc -> canh gương trái -> phanh tay -> ga, côn -> hạ phanh tay, qua vạch -> xe 07 làm mẫu lỗi -> đường tới bài 4."""
from sahinh import *
from cabin import *
RED,GRN,BLU,YEL,NAV='#d71920','#0f8a4b','#0b62a8','#8a6a00','#0c1f33'
S=San(SIGN); X=Khoang('05'); XC=1.75; bpy.context.scene.camera.data.clip_start=.03
VD,MUI=56.0,2.2; YD=VD-MUI-.35                                        # mép vạch dừng; tâm xe -> thanh cản trước; chỗ dừng cách vạch 0,35 m
def mat_doc(y): a,b=S.hz(y-1.3),S.hz(y+1.3); return (a+b)/2+.004,math.atan2(b-a,2.6)     # cao độ và độ nghiêng của xe đứng trên dốc
# ---------- mốc thời gian ----------
tG=T('len',0,d=.5); tC=T('dung',0,d=1.55); tB=T('dung',0,d=2.1); tD=T('dung',0,1,-.25)
tK=T('b1',0,d=1.0); tGa=T('b2',0,d=.35); tN=T('b2',0,d=2.7); tR=T('b2',1,d=.35); tH=T('b3',0,d=.55); t0=T('b3',0,d=1.55)   # kéo phanh tay; chân sang ga; nhả côn; xe rung; hạ phanh tay; lăn bánh
END=TOTAL
yf=pchip([0,T('loa1'),T('bien',1,1),T('dan'),T('len'),tC-.2,tD-.9,tD,t0,t0+.8,t0+2.4,T('b3',1,1),T('loa2',0),T('loa2',1,1),T('loi',2),T('ket',0),TOTAL],[23.6,26.8,31.0,37.0,44.6,50.2,YD-.33,YD,YD,YD+.16,YD+1.25,YD+3.2,YD+4.7,66.5,69.5,79,88.5])
v=lambda t:max(0,(yf(t+.06)-yf(t-.06))/.12)
tV=next(t0+i*.02 for i in range(500) if yf(t0+i*.02)>=VD-MUI)         # thanh cản trước qua mép vạch
def step(*k): f=pchip([a for a,_ in k],[b for _,b in k]); return f
con=step((0,0),(tC,0),(tC+.5,1),(tN,1),(tR-.1,.55),(T('b3',1),.5),(T('b3',1,1),0),(TOTAL,0))
ph=step((0,0),(tB,0),(tB+.5,.45),(tD-.5,.6),(tD,1),(tGa-.1,1),(tGa+.12,0),(T('loa2',1,1),0),(T('loa2',1,1,1),.25),(TOTAL,.25))
ga=step((0,0),(tG,0),(tG+.6,.45),(T('dung',0,d=.9),.45),(T('dung',0,d=1.3),0),(tGa+.6,0),(tGa+1.2,.35),(t0,.38),(t0+1.4,.5),(T('loa2',0),.4),(T('loa2',0,1),0),(TOTAL,0))
pt=step((0,0),(tK,0),(tK+.8,1),(tH,1),(tH+.75,0),(TOTAL,0))
rp=step((0,1.0),(tG,1.0),(tG+1,1.7),(T('dung',0,d=.9),1.6),(tC+.5,.85),(tGa+.6,.85),(tGa+1.4,1.75),(tR-.1,1.4),(t0,1.35),(t0+2,1.7),(T('loa2',0),1.6),(T('loi',0),1.2),(TOTAL,1.2))
def chuyen(ds,t):
    cur=ds[0]
    for a,b,n in ds[1:]:
        if t<a: return cur
        if t<b: return (cur,n,(t-a)/(b-a))
        cur=n
    return cur
CP=['phanh',(tG-.55,tG,'ga'),(T('dung',0,d=1.3),tB,'phanh'),(tGa+.1,tGa+.65,'ga'),(T('loa2',0,1),T('loa2',0,1,.6),'phanh')]
TP=['volang',(T('b1',0,d=.05),T('b1',0,d=.75),'phanhtay'),(tH+1.2,tH+2.0,'volang')]     # tay phải giữ sẵn ở phanh tay suốt bước 2
# màn hình thiết bị chấm điểm
G0=75; nS=int(TOTAL)+2; t2=T('loa2',0,d=1.0); t3=T('loa2',1,d=1.0)
for i in range(nS):
    k=('BÀI 2: DỪNG XE','KẾT THÚC BÀI: ĐẠT','#5dff9b') if i<T('loa1') else ('BÀI 3: NGANG DỐC','DỪNG VÀ KHỞI HÀNH','#ffd84a') if i<t2 else ('BÀI 3: NGANG DỐC','KẾT THÚC BÀI: ĐẠT','#5dff9b') if i<t3 else ('BÀI 4: VỆT BÁNH XE','VÀ ĐƯỜNG VUÔNG GÓC','#ffd84a'); g=G0+i; X.man(f's{i}',*k,tg=f'{g//60:02d}:{g%60:02d}')
# ---------- xe khác ----------
V=[]; A=lambda *a,**k:V.append(Mover(*a,**k))
c3=Car('#f4f5f6',plate='30A-000.03',sat_hach='03'); c7=Car('#f4f5f6',plate='30A-000.07',sat_hach='07'); c9=Car('#f4f5f6',plate='30A-000.09',sat_hach='09')
A(c3,[p for p in S.S],[(0,2),(TOTAL,2+.55*TOTAL)],r=.1); V[-1].lamp=lambda t:{'noc_vang':True}
P9=Path([(XC,40),(XC,101.75),(-80,101.75)],5); d9=pchip([0,.3,2.5,4.3,5.5,8,16,30,60,TOTAL],[13.45,13.42,12.25,12.24,13.6,18.5,40,72,120,132])   # xe 09 tụt dốc ở câu mở đầu rồi đi tiếp
def xe9(t): c,a,st=P9.pose(d9(t)); z,g=mat_doc(c[1]) if c[1]<92 else (0,0); c9.pose((c[0],c[1],z),a,d9(t),st,0,doc=g,brake=2.0<t<4.3,noc_vang=t>4.3,noc_do=t<=4.3)
s1=T('loi',1); s2=T('loi',2); e1,e2=YD-1.05,VD-MUI+.75
y7=pchip([0,T('b1'),T('loa2',0),T('loi',0,d=.9),s1-.05,s1+1.1,s2+.1,s2+1.35,TOTAL],[15.4,17.45,40,YD-.1,YD,e1,e1-.02,e2,e2+.01])   # xe 07: dừng đúng, tụt, rồi vọt qua vạch
def xe7(t): d=y7(t); z,g=mat_doc(d); c7.pose((XC,d,z),0,d,0,0,doc=g,brake=T('loi',0)<t<s1 or t>s2+1.0 or t<T('b1',0),noc_vang=t<s1+.5,noc_do=t>=s1+.5)
S.ng[0].pose((-7.2,-6.4,.15),-1.4,0,0)
# dải màu 50 cm nằm theo mặt dốc
def dai(y0,y1,c,x0=.05,x1=3.3,h=.024):
    B=Build(); B.rings([[Vector((x1,y,S.hz(y)+h)),Vector((x0,y,S.hz(y)+h))] for y in np.linspace(y0,y1,4)],mat(c,.5,emit=.55),close=False); return obj(B.mesh('dai'))
xanh,do_=dai(VD-.5,VD,'#19c96b'),dai(VD-.85,VD-.35,'#ff3b30')
HD=[o for o in bpy.data.objects if o.parent==X.hd]
def update(t):
    d=yf(t); z,g=mat_doc(d); hn=math.exp(-max(0,abs(t-(tR+t0)/2)-(t0-tR)/2)**2/.18); r_=.0015*math.sin(t*61)*hn; nh=.010*hn; dat=t2<=t<t3
    acc=(yf(t+.12)-2*d+yf(t-.12))/.0144; gn=max(0,min(1,(t-T('dung',0,d=-.2))/.5))*max(0,min(1,(tD+.2-t)/.4))
    X.pose((XC,d,z),0,d,0,max(-.012,min(.012,acc*.003))+r_+nh,dict(brake=ph(t)>.2,noc_vang=not dat,noc_xanh=dat),day=1,so=1,phanhtay=pt(t),con=con(t),phanh=ph(t),ga=ga(t),xn=0,nhay=False,den='xanh' if dat else None,man=f's{min(int(t),nS-1)}',tayP=chuyen(TP,t),tayT='volang',chanP=chuyen(CP,t),rpm=rp(t)+.05*math.sin(t*9)*hn,kmh=v(t)*3.6,nhin=.55*gn,doc=g)
    for o in HD: o.hide_render=POV0<t<POV1
    xanh.hide_render=not(T('bien',2)<=t<T('bien',3,1,.3)); do_.hide_render=not(t<T('hook',1,1) or s1-.4<=t<s2+.2); xe7(t); xe9(t); [m.update(t) for m in V]
# ---------- máy quay: l = theo xe (nghiêng theo dốc), h = cao so với mặt dốc ----------
def l(x,y,z):
    def f(t): d=yf(t); q,g=mat_doc(d); return (XC+x,d+y*math.cos(g)-z*math.sin(g),q+y*math.sin(g)+z*math.cos(g))
    return f
h=lambda x,y,z:(x,y,S.hz(y)+z); K=[]; k=lambda t,p,q,f:K.append((t,p,q,f)); h1=T('hook',1)
k(0,h(-3.9,58.2,1.9),h(1.5,54.6,-.75),60); k(2.9,h(-3.9,58.0,1.9),h(1.5,54.1,-.8),60); k(h1+1.0,(-3.3,46,3.4),(1.7,34,.6),58); k(T('loa1',0,d=-1.0),l(-2.3,3.2,1.6),l(0,-.3,.85),52)
k(T('loa1',0,d=-.1),l(-1.15,-.05,1.24),l(-.1,.65,1.0),60); k(T('loa1',0,d=.8),l(-.40,.14,1.17),l(-.03,.70,1.035),52); k(T('loa1',0,1,-.2),l(-.38,.15,1.17),l(-.03,.70,1.035),51)
k(T('bien',0,d=.25),l(-.30,1.7,1.75),(4.6,43.5,1.9),58); k(T('bien',0,d=.95),(.5,35.4,2.1),(5.0,44.8,1.9),52); k(T('bien',0,d=1.75),(.6,36.4,2.2),(5.0,44.8,1.95),51); k(T('bien',0,d=2.9),(-.3,46.8,3.2),(3.3,55.8,2.3),54); k(T('bien',1,1,.1),(-.35,47.6,3.3),(3.2,56,2.3),54)
k(T('bien',2,d=.7),h(-2.3,54.0,2.1),h(1.6,55.4,.1),55); k(T('bien',3,1,-.7),h(-2.5,54.2,2.0),h(1.6,55.6,.1),55); k(T('dan',0,d=-.05),(-3.4,46.5,3.6),l(.0,1,.6),58)
k(T('dan',0,d=.6),l(-2.2,1.6,1.55),l(0,.1,1.0),56); k(T('dan',0,d=1.15),l(-1.2,-.05,1.27),l(-.1,.65,1.0),60); k(T('dan',0,d=1.75),l(-.42,.05,1.20),l(-.10,1.3,1.0),64); k(T('dan',0,d=2.4),l(-.14,-.13,1.22),l(-.10,1.6,1.02),66); k(T('dan',3,1,-.2),l(-.12,-.10,1.22),l(-.08,1.6,1.02),65)
k(T('len',0,d=.05),l(-.42,.05,1.20),l(-.30,1.3,1.0),64); k(T('len',0,d=.5),l(-1.25,.1,1.27),l(-.6,1.6,1.0),62); k(T('len',0,d=1.3),l(-3.6,3.6,1.5),l(0,.2,.75),58); k(T('len',0,1,-.35),l(-3.5,3.4,1.35),l(0,.1,.72),57)
k(T('len',0,1,.2),l(-2.1,1.2,1.42),l(-.2,.4,1.0),58); k(T('dung',0,d=.2),l(-1.15,.0,1.27),l(-.5,.75,1.02),62); k(T('dung',0,d=.75),l(-.36,-.24,1.235),l(-.98,.62,1.0),58); k(tD+.05,l(-.36,-.23,1.235),l(-.98,.62,.98),56)
k(tD+.45,l(.05,-.10,1.17),l(-.18,.10,.82),62); k(tK-.05,l(.36,.10,1.00),l(-.01,-.23,.60),55); k(T('b1',0,1,.0),l(.36,.09,.99),l(0,-.23,.59),54)
k(tGa+.1,l(-.05,.45,.67),l(-.36,.82,.44),80); k(tGa+.6,l(-.36,.50,.61),l(-.38,.80,.37),88); k(T('b2',0,1),l(-.37,.50,.605),l(-.39,.80,.36),88); k(tR+.1,l(-.38,.505,.60),l(-.40,.80,.36),86); k(tR+1.0,l(-.10,.42,.70),l(-.38,.78,.55),78)
k(tR+1.7,l(-.10,.05,1.10),l(-.36,.62,.96),60); k(T('b2',1,1,-.1),l(-.11,.03,1.11),l(-.36,.62,.97),56); k(tH+.0,l(.36,.10,1.00),l(-.01,-.23,.60),55); k(tH+.85,l(.37,.08,1.01),l(0,-.22,.60),55)
k(tH+1.35,l(1.35,-.15,1.30),l(.2,.35,.9),62); k(tV-.1,h(4.7,58.0,1.15),h(1.7,55.3,.35),54); k(T('b3',1,1,-.2),h(4.6,59.2,1.35),h(1.6,56.6,.45),54); k(T('b3',1,1,.35),l(2.2,.6,1.5),l(.2,.2,1.0),56)
k(T('b3',1,1,.8),l(1.2,-.12,1.30),l(-.05,.6,1.0),60); k(T('loa2',0,d=-.1),l(.16,.02,1.18),l(-.04,.70,1.03),54); k(T('loa2',1,d=1.6),l(.02,.05,1.17),l(-.04,.70,1.03),53)
k(T('loa2',1,1,-.45),l(-.30,.15,1.18),l(-.5,1.5,1.0),60); k(T('loi',0,d=.35),l(-1.9,.3,1.7),l(-2.6,-3.5,.8),62); k(T('loi',0,d=1.7),h(-3.8,59.0,2.3),h(1.5,54.6,.75),58); k(T('loi',1,1),h(-3.8,58.0,2.0),h(1.5,54.0,.8),58); k(T('loi',2,1),h(-3.7,58.8,2.0),h(1.5,55.0,.8),58)
k(T('loi',4),h(-3.4,60.8,2.5),h(1.5,55.0,1.0),58); k(T('loi',5,1),h(-2.6,62.8,2.9),h(1.6,55.0,.8),56)
k(T('ket',0,d=.9),(-2.8,70,6.2),(1.6,84,.8),56); k(T('ket',0,1,-.1),(-2.8,73,6.4),(1.4,87,.6),56); k(T('ket',1,d=1.1),(-3.6,82,8.6),(-12.5,92.5,.2),58); k(TOTAL,(-4.6,82.6,9.4),(-13.5,91,0),58)
CAM=Camera(K); POV0,POV1=T('dung',0,d=.1),tD+.4
TR=[(0,0),(T('loa1',0,d=-.6),0),(T('loa1',0,d=.6),.42),(T('loa1',0,1,-.2),.42),(T('bien',0,d=.7),0),(T('dan',0,d=.9),0),(T('dan',0,d=2.2),.35),(T('dan',3,1),.35),(T('len',0,d=.8),0),(T('dung',0,d=.2),0),(T('dung',0,d=.8),.1),(tD,.1),(tK-.1,.5),(tH+.8,.52),(tH+1.5,0),(T('b3',1,1,.7),0),(T('loa2',0,d=.1),.42),(T('loa2',1,1,-.4),.4),(T('loi',0,d=.6),0),(TOTAL,0)]; EXPO=pchip([a for a,_ in TR],[b for _,b in TR])
# ---------- chữ trên hình ----------
Lb=lambda text,p,a,b,c=NAV,dx=0,dy=-150:dict(t='label',text=text,p=p,a=a,b=b,c=c,dx=dx,dy=dy); Kd=lambda text,a,b,c=NAV,sub='',y=0:dict(t='card',text=text,sub=sub,a=a,b=b,c=c,y=y); DYN_LABEL=False
OVER=[dict(t='hook',tag='THI SA HÌNH · TẬP 3',l1='TỤT DỐC 50 CM',l2='LÀ TRƯỢT!',a=0,b=h1-.05),
 Kd('Bài 3: Dừng ngang dốc',h1+.1,T('loa1',0,d=-.5),RED,'ba bước để xe không trôi'),
 Lb('Dốc lên',(4.35,45.4,2.45),T('bien',0,d=.85),T('bien',0,d=2.1),YEL,-60,-210),Lb('Dừng lại',(4.5,55.8,S.hz(0)+3.05),T('bien',0,d=2.7),T('bien',1,1,.3),RED,-60,-210),Lb('Vạch dừng',h(1.2,56.15,.02),T('bien',0,d=3.2),T('bien',1,1,.3),RED,-120,260),
 Kd('Cách vạch không quá 50 cm',T('bien',2,d=.3),T('bien',3,d=-.15),GRN,'tính từ thanh cản trước'),Kd('Quá vạch: ĐÌNH CHỈ',T('bien',3,d=.2),T('dan',0,d=-.1),RED,'bài 2 chỉ trừ 5 điểm'),
 dict(t='table',title='TRONG 30 GIÂY, 3 VIỆC',rows=[['1','Kéo phanh tay',T('dan',1)],['2','Xe rung + thêm ga',T('dan',2)],['3','Hạ phanh tay',T('dan',3)]],a=T('dan',0,d=2.4),b=T('len',0,d=.1)),
 Kd('Lên dốc: thêm chút ga',T('len',0,d=.7),T('dung',0,d=.0),BLU,'vẫn đi số 1'),
 Kd('Canh gương trái, dừng hẳn',T('dung',0,d=.5),tD-.1,BLU,'mốc nhìn tùy từng xe'),Lb('Vạch dừng ngay dưới gương',h(-1.95,56.15,.02),tD-.95,tD+.15,RED,40,230),
 dict(t='clock',lim=30,a=tD+.1,b=tV+1.3,s=round(tV-tD-.1,2),o=.1),
 Lb('1. Kéo phanh tay',l(.035,-.22,.60),tK+.1,T('b1',0,1,.2),GRN,-60,330),
 Lb('Chân ga: nhấn nhẹ',l(-.245,.72,.42),tGa+.8,T('b2',0,d=3.2),GRN,40,300),Lb('2. Nhả côn thật chậm',l(-.505,.72,.43),tN+.1,tR,NAV,90,-230),Lb('Xe rung: giữ yên côn',l(-.505,.72,.43),tR+.02,tR+.95,GRN,130,-230),
 Lb('Đầu xe nhấc nhẹ',l(-.30,1.05,.97),tR+1.75,T('b2',1,1,.0),GRN,40,-190),
 Lb('3. Hạ phanh tay',l(.035,-.22,.58),tH+.02,tH+.95,GRN,-60,330),
 Lb('Đã qua vạch',h(3.0,56.15,.03),tV+.1,T('b3',1,d=.15),GRN,-40,260),
 dict(t='table',title='LỖI Ở BÀI 3',rows=[['LOẠI','Tụt dốc quá 50 cm',T('loi',1)],['LOẠI','Không dừng, quá vạch',T('loi',2)],['LOẠI','Quá 30 giây',T('loi',3)],['-5','Dừng sớm, chết máy',T('loi',4)]],a=T('loi',0,d=.6),b=T('loi',5,d=-.1)),
 Kd('Xe tụt? Đạp phanh chân',T('loi',5,d=.2),T('ket',0,d=.2),GRN,'giữ xe lại, rồi làm lại từ bước 1'),
 Kd('Xe rung rồi mới hạ phanh tay',T('ket',0,d=.6),T('ket',1,d=.1),GRN,''),
 Kd('Tập 4: Vệt bánh xe',T('ket',1,d=.5),TOTAL+1,RED,'và đường vuông góc'),dict(t='cta',text='Theo dõi để học trọn 11 bài sa hình',a=T('ket',2),b=TOTAL+1),
 dict(t='note',text='Mô phỏng 3D minh họa. Lời loa và cách bố trí sân có thể khác tùy trung tâm',a=h1+.2,b=TOTAL)]
# ---------- tiếng ----------
NHAC=.75
SFX=[(0,'boom',.55),(.5,'brake',.10),(h1+.1,'whoosh',.35),(T('loa1',0,d=-.95),'bingbong',.6),(T('bien',0,d=.5),'whoosh',.35),(T('bien',0,d=2.2),'whoosh',.25),(T('bien',2,d=.2),'whoosh',.25),(T('dan',0,d=.0),'whoosh',.35),(T('len',0,d=.4),'whoosh',.3),(T('dung',0,d=-.1),'whoosh',.3),(tC+.1,'gat',.3),(tB+.1,'gat',.25),(tK+.05,'phanhtay',.6),(tGa+.1,'whoosh',.18),(tH+.15,'phanhtay',.55),(tH+1.2,'whoosh',.3),(tV,'ding',.25),(T('b3',1,1,.4),'whoosh',.25),(T('loa2',0,d=-.95),'bingbong',.7),(T('loi',0,d=.1),'whoosh',.4),(s1+.1,'brake',.14),(T('ket',0,d=.0),'whoosh',.35),(T('ket',1,d=.3),'whoosh',.4)]
ENG=[(0,900,.05),(T('loa1'),950,.05),(T('len'),1000,.05),(tG+1,1700,.10),(T('dung',0,d=.9),1600,.09),(tC+.5,850,.045),(tGa+.6,850,.045),(tGa+1.5,1750,.10),(tR,1400,.12),(t0,1350,.12),(t0+2,1700,.11),(T('loa2',0),1500,.06),(T('loi'),1100,.035),(TOTAL,1000,.015)]
