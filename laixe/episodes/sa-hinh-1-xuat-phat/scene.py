"""Sa hình tập 1 - Bài 1: xuất phát. Một cú máy liền: ngoài xe -> trong xe (từng thao tác) -> ngoài xe qua vạch -> trong xe tắt xi nhan -> bay lên toàn sân."""
from sahinh import *
from cabin import *
RED,GRN,BLU,YEL,NAV='#d71920','#0f8a4b','#0b62a8','#8a6a00','#0c1f33'
S=San(SIGN); X=Khoang('05'); XC=1.75; bpy.context.scene.camera.data.clip_start=.03
# ---------- mốc thời gian ----------
tL=T('loa1',0,1,-1.05)                                               # loa đọc "Xuất phát!": đèn xanh bật, đồng hồ 20 giây chạy
tV=T('vach',0,d=.9); tC=T('vach',1,1,.35); tO=T('tat',0,1,-.55)               # thanh cản chạm vạch; xe qua vạch 5 m (chuông, đèn xanh tắt); trả cần xi nhan
tS=T('phanhtay',1); t0=T('phanhtay',2,1,-.35); tR=T('phanhtay',2,d=.55)                                        # bắt đầu lăn bánh
END=T('loa2',1,1,.1); Y0=-2.85
yf=pchip([0,t0,t0+.8,tV,tC,tC+1.5,T('loa2',1),END-1.2,END,TOTAL],[Y0,Y0,Y0+.10,-2.2,2.8,4.9,13.4,17.0,17.45,17.46])  # y tâm xe; thanh cản trước = y+2,2; dừng cách vạch bài 2 khoảng 0,35 m
v=lambda t:max(0,(yf(t+.06)-yf(t-.06))/.12)
def step(*k): f=pchip([a for a,_ in k],[b for _,b in k]); return f
day=step((0,0),(T('day',0,d=1.3),0),(T('day',0,1,-.42),1),(TOTAL,1)); tD=T('day',0,1,-.40)
so=step((0,0),(T('cho',2,d=.15),0),(T('cho',2,d=.75),1),(TOTAL,1)); pt=step((0,1),(T('phanhtay',0,d=.45),1),(T('phanhtay',0,1,.05),0),(TOTAL,0)); xn=step((0,0),(T('xinhan',0,d=.55),0),(T('xinhan',0,d=.75),1),(tO,1),(tO+.18,0),(TOTAL,0))
con=step((0,0),(T('cho',1,d=.1),0),(T('cho',1,d=.75),1),(tS+.4,1),(tR-.2,.55),(t0+.6,.5),(tV+.8,0),(END-1.6,0),(END-1.0,1),(TOTAL,1)); ph=step((0,0),(T('cho',1,d=1.15),0),(T('cho',1,d=1.6),1),(t0-.4,1),(t0+.05,0),(END-1.8,0),(END-.4,1),(TOTAL,1))
bl=lambda t:T('xinhan',0,d=.75)<=t<tO+.1 and ((t-T('xinhan',0,d=.75))%.70)<.38
def tay(ds,t):
    """ds: [(bắt đầu, kết thúc, thế tay mới)]"""
    cur=ds[0]
    for a,b,n in ds[1:]:
        if t<a: return cur
        if t<b: return (cur,n,(t-a)/(b-a))
        cur=n
    return cur
TP=['keo',(tD+.45,tD+1.25,'volang'),(T('cho',2,d=-.55),T('cho',2,d=.1),'canso'),(T('cho',2,1,.1),T('cho',2,1,.85),'volang'),(T('phanhtay',0,d=-.35),T('phanhtay',0,d=.35),'phanhtay'),(tS+.1,tS+.9,'volang')]
TT_=['volang',(T('xinhan',0,d=-.1),T('xinhan',0,d=.5),'xinhan'),(T('xinhan',0,1,-.1),T('xinhan',0,1,.55),'volang'),(tC-.1,tC+.75,'xinhan'),(tO+.6,tO+1.3,'volang')]
# màn hình thiết bị chấm điểm: đồng hồ chạy từng giây
nS=int(TOTAL-tL)+2; X.man('cho','BÀI 1: XUẤT PHÁT','CHỜ HIỆU LỆNH','#ffd84a')
b2=T('loa2',1,d=1.0); MM=[]
for i in range(nS):
    t=tL+i; k='a' if t<tC-.3 else 'b' if t<b2 else 'c'; X.man(f's{i}',*{'a':('BÀI 1: XUẤT PHÁT','XUẤT PHÁT','#5dff9b'),'b':('BÀI 1: XUẤT PHÁT','KẾT THÚC BÀI: ĐẠT','#5dff9b'),'c':('BÀI 2: DỪNG XE','NHƯỜNG NGƯỜI ĐI BỘ','#ffd84a')}[k],tg=f'00:{i:02d}')
# ---------- xe khác trong sân ----------
V=[]; A=lambda *a,**k:V.append(Mover(*a,**k))
c3=Car('#f4f5f6',plate='30A-000.03',sat_hach='03'); c7=Car('#f4f5f6',plate='30A-000.07',sat_hach='07'); c9=Car('#f4f5f6',plate='30A-000.09',sat_hach='09')
for k,c in((0,c3),(1,c7)): pass
q=[p for p in S.S]; A(c3,q,[(0,2),(TOTAL,2+.62*TOTAL)],r=.1); V[-1].lamp=lambda t:{'noc_vang':True}
A(c7,[(-85.7,92),(-85.7,-20)],[(0,0),(20,9),(TOTAL,96)],r=1); V[-1].lamp=lambda t:{'noc_vang':True}
A(c9,[(1.75,-24),(1.75,-10)],[(0,0),(1,.01),(TOTAL,.02)],r=1); V[-1].lamp=lambda t:{'brake':True}
for p,c in(((-14.5,-16.5),'#33383f'),((-18,-16.5),'#b8433a')): Car(c,plate='30A-000.00').pose(p,0)
S.ng[0].pose((-7.2,-6.4,.15),-1.4,0,0)
def update(t):
    d=yf(t); n=max(0,int(t-tL)); xanh=tL<=t<tC; hn=math.exp(-((t-tR)/.55)**2); r_=.0016*math.sin(t*61)*hn; L=dict(left=bl(t),brake=ph(t)>.35,noc_xanh=xanh,noc_vang=t>=tC)
    acc=(yf(t+.12)-2*d+yf(t-.12))/.0144; s1=T('cho',0)
    X.pose((XC,d),0,d,0,max(-.012,min(.012,acc*.003))+r_,L,day=day(t),so=so(t),phanhtay=pt(t),con=con(t),phanh=ph(t),xn=xn(t),nhay=bl(t),den='xanh' if xanh else None,man='cho' if t<tL else f's{min(n,nS-1)}',tayP=tay(TP,t),tayT=tay(TT_,t),rpm=.85+.45*hn+.12*min(1,v(t)),kmh=v(t)*3.6,nhin=.12*math.sin(t*.7)-.25*(1 if T('day')<t<tD else 0))
    [m.update(t) for m in V]
# ---------- máy quay: tọa độ theo xe (l) hoặc theo sân ----------
l=lambda x,y,z:(lambda t:(XC+x,yf(t)+y,z)); K=[]; k=lambda t,p,q,f:K.append((t,p,q,f)); h1=T('hook',1)
k(0,(-.9,-13.2,3.5),(1.9,0,.9),50); k(1.6,(2.4,-12.0,2.7),(2.0,-1,1.0),50); k(h1-.1,(4.9,-7.6,1.75),(1.75,-2.6,.95),50); k(h1+1.7,l(1.95,.25,1.27),l(-.2,-.05,.98),55); k(T('day')+.0,l(.42,.42,1.17),l(-.33,-.24,.93),60)
k(T('day',0,d=1.2),l(.10,.40,1.16),l(-.38,-.26,.93),62); k(tD-.2,l(.08,.18,1.02),l(-.20,-.23,.64),58); k(T('day',1,d=.1),l(.06,.16,1.01),l(-.18,-.23,.62),56); k(T('day',1,1,-.2),l(.02,.24,1.12),l(-.22,-.10,.78),60)
k(T('cho',0,d=.55),l(-.16,-.13,1.22),l(-.13,1.6,.96),66); k(T('cho',0,1,.05),l(-.15,-.10,1.20),l(-.14,1.5,.90),66)
k(T('cho',1,d=-.25),l(.10,.12,.98),l(-.25,.85,.66),72); k(T('cho',1,d=.12),l(-.06,.46,.66),l(-.38,.82,.42),80); k(T('cho',1,d=.45),l(-.43,.50,.61),l(-.43,.80,.36),88); k(T('cho',1,1,-.25),l(-.43,.51,.60),l(-.43,.80,.36),84); k(T('cho',2,d=.35),l(.33,-.04,1.03),l(-.03,.19,.64),52); k(T('cho',2,1,.15),l(.31,-.05,1.02),l(-.02,.20,.65),52); k(T('dan',0,d=.95),l(-.16,-.13,1.22),l(-.13,1.6,.96),66); k(T('dan',1,1,0),l(-.13,-.10,1.21),l(-.12,1.5,.97),65)
k(T('loa1',0,d=-.35),l(.03,.12,1.16),l(-.035,.70,1.03),54); k(tL+.9,l(-.03,.08,1.15),l(-.04,.70,1.03),52); k(T('lenh',0,d=1.2),l(-.03,.06,1.15),l(-.05,.70,1.03),52); k(T('lenh',0,1,-.5),l(-.18,-.06,1.20),l(-.16,1.2,.96),64)
k(T('xinhan',0,d=.3),l(-.69,.10,1.04),l(-.47,.36,.775),66); k(T('xinhan',0,1,-.2),l(-.68,.12,1.03),l(-.47,.37,.78),64)
k(T('phanhtay',0,d=.25),l(.36,.10,1.00),l(-.01,-.23,.60),55); k(T('phanhtay',0,1,.15),l(.36,.09,.99),l(-.0,-.23,.59),54)
k(tS+.75,l(-.43,.50,.61),l(-.43,.80,.36),88); k(t0+.2,l(-.43,.51,.60),l(-.43,.80,.36),85); k(t0+.58,l(-.08,.42,.68),l(-.38,.78,.48),78); k(t0+.95,l(.25,.18,1.10),l(-.35,.3,.95),64); k(t0+1.45,l(1.45,-.25,1.30),l(-.1,.35,.95),62)
k(tV+.15,(4.3,-6.4,1.75),(1.5,-.2,.45),56); k(T('vach',0,1,.1),(.3,-7.6,2.5),(1.5,1.4,.35),52); k(T('vach',1,1,-.55),(-1.9,-4.0,1.9),(1.6,3.2,.6),54)
k(tC+.05,l(-1.25,-.30,1.22),l(-.36,.42,.93),58); k(tC+.85,l(-.74,.08,1.06),l(-.43,.40,.83),80); k(tO+.75,l(-.70,.11,1.05),l(-.42,.41,.84),78); k(T('loa2',0,d=.5),l(-.66,.06,1.19),l(-.03,.70,1.03),58); k(T('loa2',1,d=1.6),l(-.40,.17,1.17),l(-.01,.70,1.04),48); k(T('loa2',1,1,-.75),l(-.42,.12,1.18),l(-.05,1.4,.98),58)
k(T('loi',0,d=.35),l(-.45,1.55,1.75),l(-.2,6.5,.6),62); k(T('loi',0,d=1.9),(3.0,21,9),(1.0,34,0),60); k(T('loi',1,1),(5.0,3,20),(-3,30,0),58); k(T('loi',4),(1,-26,34),(-16,30,0),56); k(T('ket',0,d=.5),(-30,-94,86),(-39,28,0),61); k(T('ket',0,1,.55),(-36,-98,88),(-39,28,0),61)
k(T('ket',1,d=1.2),(-14,-22,22),(0,22,0),50); k(T('ket',2,d=.2),(-3.6,7.6,4.6),(1.6,20.0,.7),52); k(TOTAL,(-2.9,9.4,3.8),(1.7,20.2,.8),52)
CAM=Camera(K)
TR=[(0,0),(h1+1.5,0),(T('day'),.5),(t0+.9,.5),(t0+1.7,0),(tC+.1,0),(tO+.4,.12),(T('loa2',0,d=.5),.45),(T('loa2',1,1,-.3),.45),(T('loi',0,d=.8),0),(TOTAL,0)]; EXPO=pchip([a for a,_ in TR],[b for _,b in TR])
# ---------- chữ trên hình ----------
Lb=lambda text,p,a,b,c=NAV,dx=0,dy=-150:dict(t='label',text=text,p=p,a=a,b=b,c=c,dx=dx,dy=dy); Kd=lambda text,a,b,c=NAV,sub='',y=0:dict(t='card',text=text,sub=sub,a=a,b=b,c=c,y=y); DYN_LABEL=False
OVER=[dict(t='hook',tag='THI SA HÌNH · TẬP 1',l1='BÀI 1: XUẤT PHÁT',l2='ĐỪNG MẤT 5 ĐIỂM',a=0,b=h1+.2),
 Lb('Xe sát hạch',l(.0,-.25,1.72),h1+.25,h1+1.6,BLU,-40,-190),
 Kd('1. Thắt dây an toàn',T('day',0,d=1.5),T('day',1,1,.1),BLU,'quên thắt dây: trừ 5 điểm'),
 Kd('2. Côn hết, giữ phanh, vào số 1',T('cho',1,d=.1),T('cho',2,1,.3),BLU,'xe số sàn'),
 Lb('Côn',l(-.505,.72,.43),T('cho',1,d=.45),T('cho',1,1,-.1),NAV,-60,-230),Lb('Phanh',l(-.355,.72,.43),T('cho',1,d=1.25),T('cho',1,1,-.1),RED,150,-230),Lb('Số 1',l(-.045,.21,.70),T('cho',2,d=.5),T('cho',2,1,.2),GRN,60,-260),
 Lb('Đèn xanh = lệnh xuất phát',l(-.158,.665,1.0),tL+.15,T('lenh',0,1,-1.3),GRN,60,330),
 dict(t='clock',a=T('lenh',0,d=.1),b=tV+1.5,s=round(tV-T('lenh',0,d=.1),2),o=round(T('lenh',0,d=.1)-tL,2)),
 Lb('Gạt xuống: xi nhan trái',l(-.53,.32,.80),T('xinhan',0,d=.6),T('xinhan',0,1,-.05),GRN,40,-300),Lb('Hạ phanh tay',l(.035,-.22,.58),T('phanhtay',0,d=.35),T('phanhtay',0,1,.35),GRN,-80,-300),
 Lb('Nhả côn từ từ',l(-.505,.72,.43),tS+.75,tR-.1,NAV,120,-280),Lb('Xe rung: giữ yên côn',l(-.505,.72,.43),tR,t0-.55,GRN,170,-280),Lb('Buông phanh',l(-.355,.72,.43),t0-.5,t0+.4,RED,40,-280),
 dict(t='table',title='CÓ LỆNH: LÀM 3 VIỆC',rows=[['1','Bật xi nhan trái',T('dan',1)],['2','Hạ phanh tay',T('dan',1,d=1.05)],['3','Nhả côn từ từ',T('dan',1,d=1.95)]],a=T('dan',0,d=1.2),b=T('loa1',0,d=-.6)),
 Lb('Qua vạch xuất phát',(-.6,0,.02),tV+.35,T('vach',0,1,.3),RED,-60,260),Lb('5 m sau vạch',(.1,5,.02),T('vach',1,d=-.25),tC-.75,NAV,40,-300),
 Lb('Đèn xanh tắt: tắt xi nhan',l(-.158,.66,1.0),tC+.8,T('tat',0,1,.0),GRN,-330,-20),
 Lb('Còn đủ 100 điểm',l(-.055,.69,1.02),T('loa2',0,1,-1.2),T('loa2',0,1,.5),GRN,60,330),
 dict(t='table',title='MẤT ĐIỂM Ở BÀI XUẤT PHÁT',rows=[['-5','Không thắt dây an toàn',T('loi',1)],['-5','Không bật xi nhan trái',T('loi',1,d=.95)],['-5','Không tắt xi nhan sau 5 m',T('loi',2)],['-5','Chết máy, mỗi lần',T('loi',2,d=1.75)],['-5','Quá 20 giây chưa qua vạch',T('loi',3)],['LOẠI','Quá 30 giây chưa qua vạch',T('loi',4)]],a=T('loi',0,d=.5),b=T('ket',0,d=.1)),
 Kd('11 bài · 18 phút · đạt từ 80 điểm',T('ket',0,d=.4),T('ket',1,d=.1),BLU,'sát hạch sa hình hạng B'),
 Kd('Tập 2: Nhường người đi bộ',T('ket',1,d=.3),TOTAL+1,RED,'dừng cách vạch không quá 50 cm'),dict(t='cta',text='Theo dõi để học trọn 11 bài sa hình',a=T('ket',2),b=TOTAL+1),
 *[Lb(str(i+1),(x,y,.5),T('ket',0,d=.55)+.1*i,T('ket',0,1,.55),BLU,0,-62) for i,(x,y) in enumerate(((0,0),(0,23),(0,66),(-19,72),(-42,40),(-60,72),(-48,21),(-47,-17),(-42,0),(-84,45),(-24,-30)))],
 dict(t='note',text='Mô phỏng 3D minh họa. Lời loa và cách bố trí sân có thể khác tùy trung tâm',a=h1+.5,b=TOTAL)]
# ---------- tiếng ----------
tb=T('xinhan',0,d=.75); NHAC=.6
SFX=[(0,'boom',.55),(h1+.5,'whoosh',.35),(T('day',0,d=1.3),'keoday',.30),(tD,'tach',.8),(T('cho',0,d=.0),'whoosh',.25),(T('cho',1,d=.55),'gat',.3),(T('cho',1,d=1.4),'gat',.3),(T('cho',2,d=.35),'vaoso',.65),(T('loa1',0,d=-1.05),'bingbong',.6),(T('xinhan',0,d=.6),'gat',.6),(T('phanhtay',0,d=.42),'phanhtay',.6),(tS+.1,'whoosh',.18),(t0+.9,'whoosh',.35),(tC,'bingbong',.75),(tO,'gat',.6),(T('loi',0,d=.1),'whoosh',.45),(T('ket',1,d=.2),'whoosh',.4)]+[(round(tb+i*.35,3),'role',.32 if i%2==0 else .22) for i in range(int((tO+.1-tb)/.35)+1)]
ENG=[(0,820,.05),(h1+1.5,820,.05),(T('day'),820,.035),(tR-.8,820,.04),(tR,1150,.10),(t0+.8,950,.10),(tV,1150,.13),(tC,1450,.13),(tC+1,1500,.07),(T('loa2',1),1500,.05),(END,820,.05),(T('loi',0,d=1.5),820,.02),(TOTAL,820,.015)]
