"""Sa hình tập 4 - Bài 4: qua vệt bánh xe và đường vòng vuông góc. Một cú máy liền: xe 09 trượt vệt -> loa -> vệt bánh xe -> dặn 3 việc -> qua vệt -> góc phải -> góc trái -> qua vạch kết thúc -> xe 07 cua sớm đè vạch -> đường tới bài 5."""
from sahinh import *
from cabin import *
from duongxe import *
RED,GRN,BLU,YEL,NAV='#d71920','#0f8a4b','#0b62a8','#8a6a00','#0c1f33'
S=San(SIGN); X=Khoang('05'); bpy.context.scene.camera.data.clip_start=.03
R,(p0,p1,p2,p3,q1,q2,q3)=lo4()                                        # p0 bắt đầu đánh phải, p1 hết lái, p2 trả lái, p3 thẳng = bắt đầu đánh trái, q1 hết lái, q2 trả lái, q3 thẳng
# ---------- xe 05 đi theo mốc giây (quãng đường của bánh sau) ----------
g1b,g2b=T('g1',1),T('g2',1); t2=T('loa2',0,d=.1); t3=T('loa2',1,d=1.0)
df=pchip([0,T('loa1'),T('bien'),T('dan'),T('vao',0,d=-.3),T('vao',1,1,.1),g1b-.1,g1b+.8,g1b+2.4,T('g1',2,d=1.3),T('g1',2,1,.4),T('g2',0,d=1.6),g2b+.7,g2b+2.0,T('g2',2,d=.9),T('g2',2,1,-.1),t2-.35,T('loa2',1,1),T('loi',2),T('loi',4),T('ket',0,d=.5),TOTAL],
         [2.2,5.2,8.8,15.2,20.0,30.9,p0-.6,p0,p1,p2,p3-.35,p3+.0,p3+.12,q1+.1,q2,q3+.3,59.9,64.6,65.8,67.6,72.0,86.0])
v=lambda t:max(0,(df(t+.06)-df(t-.06))/.12)
def step(*k): f=pchip([a for a,_ in k],[b for _,b in k]); return f
con=step((0,.3),(T('vao'),.3),(T('vao',0,d=1.1),.55),(T('g1',0),.45),(g1b,.6),(T('g2',0),.65),(g2b+1.5,.5),(t2,.2),(T('loa2',1,1),0),(TOTAL,0))
# màn hình thiết bị chấm điểm
G0=128; nS=int(TOTAL)+2
for i in range(nS):
    k=('BÀI 3: NGANG DỐC','KẾT THÚC BÀI: ĐẠT','#5dff9b') if i<T('loa1') else ('BÀI 4: VỆT BÁNH XE','VÀ ĐƯỜNG VUÔNG GÓC','#ffd84a') if i<t2 else ('BÀI 4: VỆT BÁNH XE','KẾT THÚC BÀI: ĐẠT','#5dff9b') if i<t3 else ('BÀI 5: NGÃ TƯ','CÓ ĐÈN TÍN HIỆU','#ffd84a'); g=G0+i; X.man(f's{i}',*k,tg=f'{g//60:02d}:{g%60:02d}')
# ---------- xe khác ----------
V=[]; c3=Car('#f4f5f6',plate='30A-000.03',sat_hach='03'); c7=Car('#f4f5f6',plate='30A-000.07',sat_hach='07'); c9=Car('#f4f5f6',plate='30A-000.09',sat_hach='09')
V.append(Mover(c3,[p for p in S.S],[(0,2),(TOTAL,2+.55*TOTAL)],r=.1)); V[-1].lamp=lambda t:{'noc_vang':True}
XT=-12.42; y9=pchip([0,2.5,3.1,60],[91.4,87.0,86.75,86.75])          # xe 09: lệch trái nên hai bánh bên phụ trượt ngoài vệt
def xe9(t):
    n=T('loa1',0,d=.6); c9.pose((XT,y9(t),0) if t<n else (60,-70,0),math.pi,-y9(t),0,0,brake=2.3<t,noc_vang=t<1.0,noc_do=t>=1.0)
R7=LoXe(bai4(.5)[0]); e0=T('loi',5); d7=pchip([0,T('loi',0),T('loi',2),e0-.5,e0+2.5,TOTAL],[4.6,5.4,7.2,8.7,12.25,12.3])       # xe 07: đánh lái sớm nửa mét, bánh sau bên phụ leo lên vạch trong góc
def xe7(t):
    d=d7(t); c,a,st=R7.pose(d); c7.pose((*c,0) if t>T('loa2',0) else (66,-70,0),a,d,st,0,brake=t>e0+2.3,noc_vang=t<e0+1.9,noc_do=t>=e0+1.9)
S.ng[0].pose((-7.2,-6.4,.15),-1.4,0,0)
# ---------- dải màu trên mặt đường ----------
def bang_mau(g,c,z=.018,e=.6): B=Build(); return flat(g,mat(c,.5,emit=e),z,0,'dai')
VX,Y0,Y1=S.vet; vet=bang_mau(R_(VX-.2,Y0,VX+.2,Y1),'#19c96b')
def ruy(a,b,c,w=.16): return bang_mau(LineString([tuple(R.sau(d)[0]) for d in np.arange(a,b,.1)]).buffer(w,cap_style=2),c,.022)
r1,r2,r3=ruy(21,32,'#19c96b'),ruy(32,p3,'#1f8fff'),ruy(p3,q3+3,'#ffb400')
b1=bang_mau(R_(-11.28-.34,74.3,-11.28,83.5),'#1f8fff',.02); b2=bang_mau(R_(-20.6,73.72-.34,-15.2,73.72),'#ffb400',.02)
goc=bang_mau(LineString([(-14.77,76.2),(-14.77,73.77),(-17.6,73.77)]).buffer(.06,cap_style=2,join_style=2),'#ff3b30',.024,.9)
HD=[o for o in bpy.data.objects if o.parent==X.hd]
A7=[(T('g1',0,1,.05),T('g1',1,1,-.15)),(T('g2',0,1,.25),g2b+2.4)]    # quãng nhìn bằng mắt người lái: ẩn đầu
def update(t):
    d=df(t); c,a,st=R.pose(d); dat=t2<=t<t3; w=math.radians
    nh=.3*math.exp(-max(0,abs(t-g1b-.35)-.6)**2/.08)-.3*math.exp(-max(0,abs(t-g2b-.3)-.5)**2/.08)
    X.pose((*c,0),a,d,st,.0008*math.sin(t*23),dict(noc_vang=not dat,noc_xanh=dat),day=1,so=1,phanhtay=0,con=con(t),phanh=0,ga=0,xn=0,nhay=False,den='xanh' if dat else None,man=f's{min(int(t),nS-1)}',tayP='canso' if t<T('vao',0,d=2.2) and t>T('vao',0,d=-1) else 'volang',tayT='volang',chanP='phanh',rpm=.95+.05*math.sin(t*3),kmh=v(t)*3.6,nhin=nh,vl=-st*12.3)
    for o in HD: o.hide_render=any(x<t<y for x,y in A7)
    vet.hide_render=not(T('hook',0,d=.2)<t<T('hook',1) or T('bien',0,d=1.2)<t<T('dan') or v0+2.7<t<T('g1',0,d=.6)); r1.hide_render=not T('dan',1)<t<T('vao',0,d=.0); r2.hide_render=b1.hide_render=not T('dan',2)<t<T('vao',0,d=.0); r3.hide_render=b2.hide_render=not T('dan',3)<t<T('vao',0,d=.0)
    goc.hide_render=not T('loi',5,d=.2)<t<T('ket',0,d=.3); xe7(t); xe9(t); [m.update(t) for m in V]
# ---------- máy quay: l = theo xe (quay theo hướng xe), g = điểm cố định ----------
def l(x,y,z):
    def f(t): c,a,_=R.pose(df(t)); return (c[0]+x*math.cos(a)-y*math.sin(a),c[1]+x*math.sin(a)+y*math.cos(a),z)
    return f
K=[]; k=lambda t,p,q,f:K.append((t,p,q,f)); h1=T('hook',1)
k(0,(-15.6,83.0,1.15),(-13.0,87.6,-.5),60); k(2.9,(-15.7,82.7,1.5),(-13.1,86.4,-.75),58); k(h1+1.1,(-15.2,65.0,17.0),(-16.6,77.5,0),62); k(h1+2.0,(-14.6,66.5,16.8),(-16.4,78.5,0),62)
k(T('loa1',0,d=-.65),l(-2.6,3.6,1.7),l(0,-.2,.9),55); k(T('loa1',0,d=.2),l(-1.15,-.05,1.24),l(-.1,.65,1.0),60); k(T('loa1',0,d=1.0),l(-.40,.14,1.17),l(-.03,.70,1.035),52); k(T('loa1',0,1,-.1),l(-.38,.15,1.17),l(-.03,.70,1.035),51)
k(T('bien',0,d=.6),(-9.5,95.0,4.5),(-13.4,87.5,0),58); k(T('bien',0,d=1.4),(-11.9,92.6,2.7),(-13.6,86.6,0),54); k(T('bien',0,1),(-12.2,92.0,2.5),(-13.7,86.6,0),53)
k(T('bien',1,d=.5),(-15.9,83.6,1.5),(-13.6,87.3,0),56); k(T('bien',2,1),(-15.7,83.2,1.7),(-13.6,87.2,0),56)
k(T('dan',0,d=1.1),(-15.4,66.0,17.5),(-17.0,77.5,0),62); k(T('dan',3,1,.0),(-16.4,65.6,16.5),(-17.2,76.8,0),62)
v0,v1=T('vao',0),T('vao',1); ge=T('g1',0,1); me1=T('g1',1,1); g20,ge2=T('g2',0),T('g2',0,1)
k(v0+.45,l(2.7,1.6,1.8),l(0,.2,.9),58); k(v0+.95,l(1.15,-.02,1.27),l(-.05,.25,.75),60); k(v0+1.4,l(.36,-.02,1.05),l(-.01,.20,.64),52); k(v0+2.3,l(.35,-.02,1.04),l(-.01,.20,.64),51)
k(v0+2.8,l(1.2,.15,1.28),l(.6,1.1,.6),62); k(v1+.1,l(2.35,4.7,1.5),l(.72,.7,-.35),56); k(v1+3.0,l(2.3,4.4,1.4),l(.72,.3,-.4),56)
k(T('g1',0,d=.35),l(.3,6.0,1.9),l(-.3,1.2,.1),56); k(T('g1',0,d=1.1),l(-1.75,4.9,1.6),l(-.95,1.45,-.35),52); k(ge-.5,l(-1.85,4.5,1.6),l(-.95,1.4,-.35),52)
k(ge+.05,l(-1.3,.25,1.3),l(.4,.7,1.0),62); k(ge+.5,l(-.02,.02,1.26),l(.98,.68,.92),56); k(g1b+.75,l(-.02,.02,1.26),l(.98,.68,.92),55); k(g1b+1.15,l(-.36,-.13,1.27),l(-.36,.5,.90),68); k(me1-.25,l(-.36,-.13,1.27),l(-.36,.5,.90),68)
k(me1+.2,l(-1.25,.1,1.32),l(-.3,.8,.9),64); k(T('g1',2,d=.35),(-13.2,64.2,7.6),l(0,0,.3),56); k(g20,(-14.0,63.6,7.4),l(0,0,.3),56); k(ge2-.25,(-15.2,64.0,6.6),l(0,.2,.3),54)
k(ge2+.25,l(-1.3,.1,1.32),l(-.75,.8,1.0),62); k(g2b+.0,l(-.37,-.20,1.24),l(-.98,.66,1.0),56); k(g2b+.65,l(-.37,-.20,1.24),l(-.98,.66,.99),55); k(g2b+1.1,l(-.36,-.13,1.27),l(-.36,.5,.90),68); k(g2b+2.0,l(-.36,-.13,1.27),l(-.36,.5,.90),68)
k(g2b+2.42,l(-1.35,-.1,1.32),l(-.6,-.6,.6),62); k(g2b+2.95,(-18.2,68.0,1.5),(-19.95,70.1,.2),56); k(T('g2',2,d=.3),(-18.1,67.8,1.5),(-20.1,69.6,.2),56); k(T('g2',2,1,-.1),(-18.3,65.5,2.3),l(0,-.3,.5),58)
k(t2-1.1,(-17.4,56.2,1.8),(-21.4,59.8,.4),56); k(t2-.1,(-17.6,56.0,1.7),(-21.5,58.2,.4),56); k(t2+.45,l(-1.25,-.02,1.27),l(-.1,.65,1.0),60); k(t2+1.0,l(-.40,.14,1.17),l(-.03,.70,1.035),52); k(T('loa2',1,1,-.2),l(-.38,.15,1.17),l(-.03,.70,1.035),51)
k(T('loi',0,d=-.15),l(-1.25,-.02,1.3),l(-.1,.65,1.0),60); k(T('loi',0,d=.55),(-17.2,65.5,5.0),(-14.4,73.6,.5),60); k(T('loi',1,d=-.1),(-18.4,77.6,3.0),(-13.2,75.0,.5),58); k(T('loi',4,1),(-18.0,77.4,2.7),(-13.3,74.8,.5),58); k(e0+.5,(-16.3,76.0,2.5),(-14.6,73.6,-.1),56); k(e0+3.3,(-16.2,75.8,2.4),(-14.65,73.5,-.1),55)
k(T('ket',0,d=1.0),(-26.8,60.0,8.0),(-21.6,48.0,0),58); k(T('ket',0,1,-.1),(-27.6,58.2,8.2),(-23.0,44.5,0),58); k(T('ket',1,d=1.1),(-28.6,54.0,9.8),(-37.4,41.0,0),62); k(TOTAL,(-29.2,53.4,10.2),(-38.0,40.6,0),62)
CAM=Camera(K); POV=(ge+.1,me1+.1)
TR=[(0,0),(T('loa1',0,d=.1),0),(T('loa1',0,d=1.0),.42),(T('loa1',0,1),.42),(T('bien',0,d=.5),0),(v0+.5,0),(v0+1.4,.5),(v0+2.3,.5),(v0+2.9,0),(ge-.1,0),(ge+.6,.35),(me1-.2,.4),(me1+.3,0),(ge2,0),(g2b,.35),(g2b+2.0,.4),(g2b+2.55,0),(t2+.2,0),(t2+1.0,.42),(T('loa2',1,1,-.1),.42),(T('loi',0,d=.3),0),(TOTAL,0)]; EXPO=pchip([a for a,_ in TR],[b for _,b in TR])
# ---------- chữ trên hình ----------
Lb=lambda text,p,a,b,c=NAV,dx=0,dy=-150:dict(t='label',text=text,p=p,a=a,b=b,c=c,dx=dx,dy=dy); Kd=lambda text,a,b,c=NAV,sub='',y=0:dict(t='card',text=text,sub=sub,a=a,b=b,c=c,y=y); DYN_LABEL=False
OVER=[dict(t='hook',tag='THI SA HÌNH · TẬP 4',l1='TRƯỢT VỆT NÀY',l2='LÀ BỊ LOẠI!',a=0,b=h1-.05),
 Lb('Bánh trượt ra ngoài',(-13.2,85.6,.1),.9,h1-.1,RED,150,-330),
 Kd('Bài 4: Vệt bánh xe',h1+.1,T('loa1',0,d=-.4),RED,'và đường vòng vuông góc'),
 Lb('Vệt bánh xe',(VX,86.8,.02),T('bien',0,d=1.5),T('bien',0,1,.3),GRN,190,-260),
 Kd('Hai bánh bên phụ lọt vào vệt',T('bien',1,d=.3),T('bien',2,d=-.15),GRN,'cả bánh trước và bánh sau'),Kd('Trượt ra ngoài: ĐÌNH CHỈ',T('bien',2,d=.1),T('dan',0,d=-.05),RED,'dừng bài thi ngay'),
 dict(t='table',title='NHỚ TRƯỚC 3 VIỆC',rows=[['1','Thẳng xe rồi vào vệt',T('dan',1)],['2','Rẽ phải: bám trái',T('dan',2)],['3','Rẽ trái: bám phải',T('dan',3)]],a=T('dan',0,d=.7),b=v0+.05),
 Lb('Số 1, rà côn',l(-.01,.20,.70),v0+1.2,v0+2.5,BLU,-60,-260),
 Lb('Bánh trước và bánh sau',l(.78,1.36,.1),v1+.5,v1+2.2,GRN,-150,260),Kd('Xe thẳng: giữ yên vô lăng',v1+.4,T('g1',0,d=.1),GRN,'cho hai bánh bên phụ lăn trọn trong vệt'),
 Kd('Sát trái, chừng một gang tay',T('g1',0,d=.7),ge-.1,BLU,'tính từ bánh xe tới vạch'),
 Lb('Gương ngang góc',l(.98,.72,1.0),g1b-.1,g1b+.9,BLU,-190,-250),Kd('Đánh hết lái sang PHẢI',g1b+1.15,me1+.1,BLU,'mốc nhìn tùy từng xe'),
 Kd('Đầu xe thẳng: trả lái',T('g1',2,d=.1),g20-.1,GRN,'xe vẫn bò thật chậm'),
 Kd('Sát sang phải',g20+.1,ge2+.05,YEL,'chuẩn bị rẽ trái'),
 Lb('Gương ngang góc',l(-.98,.66,1.0),g2b-.1,g2b+.8,YEL,160,-250),Kd('Đánh hết lái sang TRÁI',g2b+.95,T('g2',1,1,.2),YEL,'xe vẫn bò thật chậm'),
 Lb('Canh bánh sau với góc',(-19.95,70.15,.02),T('g2',1,1,.35),T('g2',2,d=1.5),RED,60,300),
 Lb('Vạch kết thúc bài 4',(-20.8,58.15,.02),t2-1.2,t2-.05,GRN,-40,230),
 dict(t='table',title='LỖI Ở BÀI 4',rows=[['LOẠI','Bánh không qua vệt',T('loi',1)],['-5','Đè vạch, mỗi lần',T('loi',2)],['-5','Đè quá 5 giây',T('loi',3)],['-5','Quá 2 phút, chết máy',T('loi',4)]],a=T('loi',0,d=.7),b=e0-.1),
 Kd('Cua sớm: bánh sau đè vạch',e0+.2,T('ket',0,d=.2),RED,'chờ gương ngang góc rồi mới đánh lái'),
 Kd('Rẽ phải bám trái',T('ket',0,d=.6),T('ket',1,d=.1),GRN,'rẽ trái bám phải'),
 Kd('Tập 5: Ngã tư có đèn',T('ket',1,d=.5),TOTAL+1,RED,'tín hiệu điều khiển giao thông'),dict(t='cta',text='Theo dõi để học trọn 11 bài sa hình',a=T('ket',2),b=TOTAL+1),
 dict(t='note',text='Mô phỏng 3D minh họa. Lời loa và cách bố trí sân có thể khác tùy trung tâm',a=h1+.2,b=TOTAL)]
# ---------- tiếng ----------
NHAC=.75
SFX=[(0,'boom',.55),(2.3,'brake',.10),(h1+.1,'whoosh',.35),(T('loa1',0,d=-.95),'bingbong',.6),(T('bien',0,d=.2),'whoosh',.35),(T('bien',1,d=.0),'whoosh',.22),(T('dan',0,d=.3),'whoosh',.35),(T('dan',2),'pop',.2),(T('dan',3),'pop',.2),(v0+.2,'whoosh',.35),(v0+2.5,'whoosh',.28),(T('g1',0,d=.1),'whoosh',.2),(ge,'whoosh',.28),(me1+.1,'whoosh',.28),(ge2,'whoosh',.28),(g2b+2.2,'whoosh',.28),(t2-.35,'ding',.25),(t2-1.0,'bingbong',.7),(T('loi',0,d=.1),'whoosh',.4),(e0+2.2,'brake',.12),(T('ket',0,d=.2),'whoosh',.35),(T('ket',1,d=.3),'whoosh',.4)]
ENG=[(0,900,.05),(T('loa1'),1000,.06),(v0,950,.08),(v1,1050,.09),(g1b,1000,.09),(T('g1',2),1100,.09),(g2b,1000,.09),(T('g2',2),1100,.09),(T('loa2',0),1100,.05),(T('loi'),1000,.035),(TOTAL,1000,.015)]
