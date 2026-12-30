"""Sân sát hạch lái xe đủ 11 bài (dùng chung cho cả loạt tập sa hình). Kích thước, vạch, biển theo QCVN 40:2024/BGTVT hình 6-16; mặt bằng tổng thể là sân minh họa.
Vòng ngoài một chiều ngược kim đồng hồ: A (x=0, đi lên) -> B (y=100, đi sang trái) -> C (x=-84, đi xuống) -> D (y=-30, đi sang phải). Đường giữa E (y=40), F (x=-42). Vạch xuất phát y=0 ở làn phải x=1.75."""
from street import *
H=3.5; HILL=(46,61,71,86); HZ=1.5                                   # dốc 15 m, 10 %, đỉnh 10 m
def hz(y): a,b,c,d=HILL; return float(np.interp(y,[a,b,c,d],[0,HZ,HZ,0]))
def _bang(ten,chu,w=1.9,h=.95):
    """bảng tên bài nền xanh chữ trắng"""
    p=f'{TEX}/bang_{ten}.png'; W,HH=int(w*420),int(h*420); im=Image.new('RGB',(W,HH),'#0b52a8'); d=ImageDraw.Draw(im); d.rounded_rectangle([12,12,W-13,HH-13],18,outline='#fff',width=7); n=len(chu)
    for i,t in enumerate(chu):
        s=int((HH-60)/n*(.80 if i else .74))
        while d.textlength(t,font=FONT(s,'Black'))>W-70: s-=2
        d.text((W/2,38+(HH-76)*(i+.5)/n-s*.06),t,font=FONT(s,'Black'),fill='#ffe04a' if i==0 and n>1 else '#fff',anchor='mm')
    im.save(p); return image_mat(p,.4,emit=.18)
def bang(ten,chu,loc,face=0,w=1.9,h=.95,z=1.5):
    r=empty(loc,face); B=Build(); B.box((0,.02,z+h/2),(w,.03,h),mat('#8f959b',.45,.6)); [B.cyl((x*w*.36,.05,0),(x*w*.36,.05,z+h*.95),.035,mat('#c9ccd0',.35,.6),12) for x in(-1,1)]; obj(B.mesh('khungbang'),parent=r); B=Build(); B.quad([(-w/2,0,z),(w/2,0,z),(w/2,0,z+h),(-w/2,0,z+h)],_bang(ten,chu,w,h)); obj(B.mesh('bang'),parent=r); return (loc[0],loc[1],loc[2]+z+h/2)
_F={}
def chu_duong(t,x,y,a=0,w=2.5,cao=2.2,z=.012):
    """chữ sơn trên mặt đường, đọc từ phía xe chạy tới"""
    f=_F.setdefault('b',None) or bpy.data.fonts.load(f'{HERE}/fonts/BeVietnamPro-Bold.ttf'); _F['b']=f; c=bpy.data.curves.new('t','FONT'); c.font=f; c.body=t; c.align_x='CENTER'; c.align_y='BOTTOM'; o=bpy.data.objects.new('chu',c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); d=o.dimensions; me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); k=(w/d.x,cao/d.y); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(paint(W_)); return obj(me,(x,y,z),a,(*k,1))
class San:
    def __init__(s,sign_png,houses=True):
        SG=sign_png; s.sg={}; b=1.75
        R=[R_(-H,-33.5,H,103.5),R_(-87.5,96.5,H,103.5),R_(-87.5,-33.5,-80.5,103.5),R_(-87.5,-33.5,H,-26.5),R_(-87.5,36.5,H,43.5),R_(-45.5,-33.5,-38.5,103.5)]
        # bài 4: vệt bánh xe (đường hẹp) + đường vòng vuông góc rộng 2,2b = 3,94 m
        s.vg=LineString([(-13,98),(-13,72),(-21.8,72),(-21.8,41)]); vg=s.vg.buffer(1.97,cap_style=2,join_style=2)      # QCVN 40:2024 mục 2.1.15.4: rộng 2,2b, dài 2a
        # bài 6: đường quanh co hình chữ S rộng 2,2b
        q=[(-63,41),(-63,50)]+[(-63+9*(1-math.cos(a)),50+9*math.sin(a)) for a in np.linspace(.1,math.pi/2,10)]; q=[(-64,41),(-64,48)]+[(-64+8-8*math.cos(a),48+8*math.sin(a)) for a in np.linspace(.1,math.pi*.5,10)]+[(-56+3*0+0,56)]
        t=np.linspace(0,1,60); q=[(-63+7.5*math.sin(2*math.pi*u)*min(1,6*u,6*(1-u)),41+57*u) for u in t]; s.S=q; sc=LineString(q).buffer(1.925,cap_style=2)
        # bài 7: ghép dọc rộng b+0,6 dài a+1; bài 8: ghép ngang dài 1,5a rộng 1,25b (xe con a=4,4)
        s.doc=R_(-51,20,-45,22.35); s.ngang=R_(-47.7,-20,-45,-13.4)
        U=unary_union(R+[vg,sc,s.doc,s.ngang]); U=U.buffer(1.2).buffer(-2.4).buffer(1.2) if 0 else U; U=U.union(unary_union([Point(x,y).buffer(0) for x,y in[(0,0)]])); C=[]
        big=unary_union(R); U=unary_union([big.buffer(4).buffer(-4),U]); s.U=U
        hill=R_(-H,HILL[0],H,HILL[3])
        g=Build(); g.box((-42,35,-.52),(190,230,1),asphalt()); g.box((-42,35,-.6),(1600,1600,1),mat('#8f9a7c',.95)); obj(g.mesh('nen'))
        land=R_(-136,-79,52,149).difference(U.buffer(.2)); flat(land,noisy('co','#5b7a43','#83a05c',1.6,.95,.45),0,.12,'co')
        # bó vỉa đỏ trắng cao 0,16 m, từng khúc 1 m
        K=[Build(),Build()]; 
        for P in polys(U):
            for rg in[P.exterior,*P.interiors]:
                L=LineString(rg.coords); n=max(2,int(L.length/1.0)); n+=n%2; pt=[np.array(L.interpolate(i/n,normalized=True).coords[0]) for i in range(n)]
                for i in range(n):
                    a,c=pt[i],pt[(i+1)%n]; d=c-a; l=np.linalg.norm(d); 
                    if l<.05: continue
                    m=(a+c)/2; nn=np.array([-d[1],d[0]])/l
                    if U.contains(Point(*(m+nn*.08))): nn=-nn
                    if hill.buffer(.3).contains(Point(*m)): continue
                    K[i%2].box((*(m+nn*.1),.08),(l+.06,.2,.17),mat(('#d2232a','#f3f3f0')[i%2],.6),(0,0,math.atan2(d[1],d[0])))
        [obj(k.mesh('via')) for k in K]
        W=[U.buffer(-.15).difference(U.buffer(-.25))]                 # vạch giới hạn trắng rộng 0,1 m cách bó vỉa 0,15 m
        def dash(x0,y0,x1,y1,on=1.5,off=2.5,w=.1):
            L=math.hypot(x1-x0,y1-y0); u=((x1-x0)/L,(y1-y0)/L); d=0
            while d<L: e=min(L,d+on); W.append(LineString([(x0+u[0]*d,y0+u[1]*d),(x0+u[0]*e,y0+u[1]*e)]).buffer(w/2,cap_style=2)); d+=on+off
        rc=lambda *a:W.append(R_(min(a[0],a[2]),min(a[1],a[3]),max(a[0],a[2]),max(a[1],a[3])))
        for y0,y1 in((-24,-1),(5,18.5),(27.2,33),(89,95)): dash(0,y0,0,y1)
        for a in((-6,100,-37,100),(-47,100,-79,100),(-84,95,-84,45),(-84,35,-84,-25),(-79,-30,-47,-30),(-37,-30,-5,-30),(-5,40,-33,40),(-51,40,-79,40),(-42,-25,-42,-9),(-42,8,-42,31),(-42,49,-42,95)): dash(*a)
        # bài 1: vạch xuất phát rộng 0,3 m + chữ phía sau vạch theo hướng đi
        rc(-3.3,-.15,3.3,.15); [chu_duong('XUẤT PHÁT',x,1.0) for x in(1.72,-1.72)]
        # bài 2: vạch dừng + vạch đi bộ vuông góc
        rc(-3.3,20,3.3,20.3); [rc(x,22,x+.45,25.5) for x in np.arange(-3.1,3.0,.95)]
        # bài 5: ngã tư đèn: vạch dừng + vạch đi bộ 4 nhánh
        for sx,sy in((0,-1),(0,1),(1,0),(-1,0)):
            if sy: y=40+sy*6; [rc(-42+x,y-1.2,-42+x+.45,y+1.2) for x in np.arange(-3.1,3.0,.95)]; rc(-42 if sy<0 else -45.3,40+sy*8.2,-38.7 if sy<0 else -42,40+sy*8.5)
            else: x=-42+sx*6; [rc(x-1.2,40+q,x+1.2,40+q+.45) for q in np.arange(-3.1,3.0,.95)]; rc(-42+sx*8.2,40 if sx>0 else 36.7,-42+sx*8.5,43.3 if sx>0 else 40)
        # bài 9: đường sắt cắt ngang F tại y=0, vạch dừng cách ray ngoài 5 m
        rc(-45.3,-6.1,-42,-5.8) if 0 else rc(-42,-6.1,-38.7,-5.8); rc(-45.3,5.8,-42,6.1)
        # bài 11: vạch kết thúc trên D
        rc(-24.15,-33.3,-23.85,-26.7); [chu_duong('KẾT THÚC',-23,y,-math.pi/2) for y in(-31.75,-28.25)]
        # bài 4: MỘT vệt bánh xe bên phải theo chiều xe chạy (xe đi về -y): 2 vạch song song, lòng rộng B1+0,2 = 0,4 m, dài bằng xe 4,4 m
        s.vet=(-13.775,84.6,89.0); [rc(s.vet[0]+q*.2,84.6,s.vet[0]+q*.3,89.0) for q in(-1,1)]; rc(-23.45,58,-20.15,58.3)
        wh=unary_union(W); flat(wh.difference(hill.buffer(.02)),paint(W_),-.014,0,'vach')
        # dốc cầu
        B=Build(); ys=np.linspace(HILL[0],HILL[3],41); zz=[hz(y) for y in ys]; zz=[(zz[max(0,i-1)]+2*z+zz[min(40,i+1)])/4 for i,z in enumerate(zz)]; s.hz=lambda y:float(np.interp(y,ys,zz)); A=asphalt()
        B.rings([[Vector((x,y,z+.004)) for x in(-3.5,3.5)][::-1] for y,z in zip(ys,zz)],A,close=False); G=mat('#c9cac6',.8)
        for x in(-1,1): B.rings([[Vector((x*3.72,y,-.1)),Vector((x*3.72,y,z+.17)),Vector((x*3.5,y,z+.17)),Vector((x*3.5,y,z-.1))][::x] for y,z in zip(ys,zz)],G,close=False)
        obj(B.mesh('doc')); K=[Build(),Build()]
        for x in(-1,1):
            for i,y in enumerate(np.arange(HILL[0]+.5,HILL[3],1)): t_=math.atan2(s.hz(y+.5)-s.hz(y-.5),1); K[i%2].box((x*3.61,y,s.hz(y)+.085),(.23,1.03,.19),mat(('#d2232a','#f3f3f0')[i%2],.6),(t_,0,0))
        [obj(k.mesh('viadoc')) for k in K]; B=Build(); P=paint(W_)
        def st(x0,y0,x1,y1): Y=np.linspace(y0,y1,max(2,int((y1-y0)/1.0)+1)); B.rings([[Vector((x1,y,s.hz(y)+.012)),Vector((x0,y,s.hz(y)+.012))] for y in Y],P,close=False)
        st(-3.3,56,3.3,56.3); [st(x*3.3-.05,46,x*3.3+.05,86) for x in(-1,1)]; [st(-.05,y,.05,y+1.5) for y in np.arange(47,85,4) if not 54<y<57]; obj(B.mesh('vachdoc'))
        # ray
        B=Build(); [B.box((x,0,.02),(.24,2.5,.10),mat('#8c8a84',.9)) for x in np.arange(-62,-20,.62) if not -46.2<x<-37.8]; [B.box((-42,yy,.035 if 0 else .012),(44,.075,.06 if 0 else .05),mat('#8a7a6d',.35,.8)) for yy in(-.72,.72)]; [B.box((q,yy,.10),(18,.07,.14),mat('#8a7a6d',.35,.8)) for yy in(-.72,.72) for q in(-55.4,-28.6)]; obj(B.mesh('ray'))
        # ---- biển báo ---- góc quay: 0 hướng lên, pi/2 xe đi sang trái, pi đi xuống, -pi/2 sang phải
        g=lambda n,x,y,f=0,w=.7,**k:s.sg.setdefault((n,x,y),sign(SG(n),(x,y,.12),f,w,**k)); L_,D_,Q_=math.pi/2,math.pi,-math.pi/2
        s.b1=bang('1',['BÀI 1','XUẤT PHÁT'],(5.2,2.6,.12)); s.b2=bang('2',['BÀI 2','DỪNG VÀ NHƯỜNG ĐƯỜNG','CHO NGƯỜI ĐI BỘ'],(5.4,14.6,.12),w=2.3,h=1.15); g('P122',4.35,19.9); g('W224',4.35,17.4)
        bang('3',['BÀI 3','DỪNG VÀ KHỞI HÀNH','XE NGANG DỐC'],(5.4,44.2,.12),w=2.3,h=1.15); g('W220',4.35,45.4); g('P122',4.5,55.8,z=2.6); g('W219',4.5,68.5,z=3.2)
        bang('4',['BÀI 4','QUA VỆT BÁNH XE VÀ','ĐƯỜNG VUÔNG GÓC'],(-9.6,94.4,.12),D_,w=2.3,h=1.15)
        bang('5',['BÀI 5','QUA NGÃ TƯ CÓ ĐÈN','TÍN HIỆU ĐIỀU KHIỂN'],(-36.6,28.5,.12),w=2.3,h=1.15); g('W209',-37.6,25.5); g('W205a',-37.6,22.8); g('R301a' if 1 else '',-37.6,33.0)
        g('W209',-46.4,54.5,D_); g('W209',-17,44.4,L_); g('W209',-57 if 0 else -70,35.6,Q_)
        bang('6',['BÀI 6','QUA ĐƯỜNG VÒNG','QUANH CO'],(-59.4,44.8,.12),0,w=2.3,h=1.15)
        bang('7',['BÀI 7','GHÉP XE DỌC','VÀO NƠI ĐỖ'],(-50,17.6,.12),0,w=2.1,h=1.1); g('I408',-51.9,24.2)
        bang('8',['BÀI 8','GHÉP XE NGANG','VÀO NƠI ĐỖ'],(-49.6,-22.2,.12),0,w=2.1,h=1.1); g('I408',-49.2,-11.8)
        bang('9',['BÀI 9','DỪNG NƠI GIAO NHAU','VỚI ĐƯỜNG SẮT'],(-36.4,-10.8,.12),w=2.3,h=1.15); g('P122',-37.6,-6.0); g('W211a',-37.6,-8.4); g('P122',-46.4,6.0,D_)
        bang('10',['BÀI 10','THAY ĐỔI SỐ TRÊN','ĐƯỜNG BẰNG'],(-89.6,88,.12),D_,w=2.3,h=1.15)
        for y,t_ in((68,['BẮT ĐẦU TĂNG SỐ','TĂNG TỐC ĐỘ']),(43+0,['BẮT ĐẦU GIẢM SỐ','GIẢM TỐC ĐỘ']),(18,['KẾT THÚC GIẢM SỐ','GIẢM TỐC ĐỘ'])): bang('t'+str(y),t_,(-89.2,y,.12),D_,w=1.5,h=.7)
        bang('11',['BÀI 11','KẾT THÚC'],(-22,-35.4,.12),Q_)
        # đèn tín hiệu ngã tư
        for x,y,f,on in((-37.7,31.2,0,0),(-46.3,48.8,D_,0),(-33.2,44.3,L_,1),(-50.8,35.7,Q_,1)):
            r=empty((x,y,.12),f); B=Build(); B.cyl((0,0,0),(0,0,3.0),.055,mat('#c9ccd0',.35,.6),14); B.box((0,-.02,2.65),(.34,.2,.98),mat('#17191c',.5)); [B.ball((0,-.125,2.96-.31*i),.115,mat(c if i==(2 if on else 0) else dk,.3,emit=5 if i==(2 if on else 0) else 0),(1,.35,1),18,9) for i,(c,dk) in enumerate((('#ff2a22','#4a1512'),('#ffb21a','#4a3a12'),('#19d66a','#0f3f24')))]; obj(B.mesh('dentinhieu'),parent=r)
        # ---- nhà điều hành, mái che chờ thi, cây, tường rào ----
        NX,NY=-22,2; B=Build(); w1,gl=mat('#f2ead8',.85),mat('#1b2c38',.08); tr_=mat('#0b57a4',.5); B.box((NX,NY,3.6),(9,18,7.2),w1); B.box((NX,NY,7.35),(9.8,18.8,.35),mat('#e9ecef',.7)); B.box((NX,NY,3.62),(9.12,18.12,.35),tr_)
        for z in(1.9,5.4):
            for y in np.arange(NY-7.3,NY+7.4,2.9): B.box((NX+4.5,y,z),(.08,1.9,1.7),gl); B.box((NX+4.53,y,z),(.06,.06,1.7),mat('#ffffff',.5)); B.box((NX+4.53,y,z+.0),(.06,1.9,.05),mat('#ffffff',.5))
            for x in(NX-2.6,NX,NX+2.6): [B.box((x,NY+q*9,z),(1.7,.08,1.7),gl) for q in(-1,1)]
        obj(B.mesh('nhadieuhanh',30)); p=f'{TEX}/nhadh.png'; im=Image.new('RGB',(1600,190),'#0b57a4'); d=ImageDraw.Draw(im); d.text((800,88),'NHÀ ĐIỀU HÀNH SÁT HẠCH',font=FONT(112,'Black'),fill='#fff',anchor='mm'); im.save(p); B=Build(); X=NX+4.6; B.quad([(X,NY-7,6.55),(X,NY+7,6.55),(X,NY+7,8.2),(X,NY-7,8.2)],image_mat(p,.5,emit=.1)); obj(B.mesh('bienh')); 
        B=Build(); [B.cyl((x,y,.1),(x,y,3),.05,mat('#c9ccd0',.35,.6)) for x in(-13.4,-7.4) for y in(-9,-4.5,0,4.5)]; B.box((-10.4,-2.2,3.1),(7.2,15,.1),mat('#2f7cc0',.45,.2),(0,-.05,0)); [B.box((x,y,.52),(.45,2.2,.06),mat('#d9dde1',.5)) for x in(-12,-10,-8.8) for y in(-7,-3.5,0,3.2)]; [B.box((x,y+q,.3),(.4,.05,.4),mat('#777c82',.5)) for x in(-12,-10,-8.8) for y in(-7,-3.5,0,3.2) for q in(-.8,.8)]; flat(R_(-17.2,-10.5,-6.6,6.5),noisy('gach','#b8aca0','#cbbfb2',.7,.9,.15,brick=(.4,.4)),.1,.05,'nenche'); obj(B.mesh('maiche')); bang('cho',['KHU VỰC CHỜ THI'],(-6.4,-10.2,.15),L_*-1+math.pi,w=2.2,h=.6,z=2.0) if 0 else None
        s.ng=[]; rg=random.Random(4)
        for i,(x,y,a) in enumerate(((-7.2,-6.4,-1.4),(-7.4,-5.5,-1.8),(-7.1,-2.2,-1.5),(-7.3,1.2,-1.3),(-7.0,2.0,-1.7),(-9.4,-1.2,-1.6),(-9.5,-5.0,-1.4))): q=Person(['#d8dfe8','#b04a5a','#3a6ea5','#e9e4d8','#5a7a4a','#c98a3c','#7a5a8a'][i],['#2b3442','#4a3b34','#223f78'][i%3]); q.pose((x,y,.15),a,0,0); s.ng.append(q)
        occ=U.buffer(1.4); no=[R_(NX-7,NY-12,-4,NY+12)]; TR=[(9.6,y) for y in(-36,32,41,52,63,74,85,96,107)]+[(x,108.5) for x in np.arange(-88,6,11)]+[(-93.5,y) for y in np.arange(-30,110,12)]+[(x,-39.5) for x in np.arange(-88,-30,11)]+[(-32,60),(-33,85),(-20,54),(-20,88),(-7.5,56),(-7.5,72),(-50,62),(-50,88),(-75,55),(-75,72),(-75,88),(-52,50),(-68,28),(-60,20),(-72,8),(-60,-14),(-70,-18),(-33,28),(-14,28),(-30,-20),(-12,-20)]
        for i,(x,y) in enumerate(TR):
            if occ.contains(Point(x,y)) or any(q.contains(Point(x,y)) for q in no): continue
            obj(tree(1+i%4),(x,y,.1),i*1.7,.8+.25*((i*7)%5)/5)
        B=Build(); w2=mat('#e6dfcf',.85); x0,x1,y0,y1=-99,13,-46,114
        for a,bb in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))): c_=((a[0]+bb[0])/2,(a[1]+bb[1])/2); l=(abs(a[0]-bb[0])+.25,.25) if a[1]==bb[1] else (.25,abs(a[1]-bb[1])+.25); B.box((*c_,1.1),(*l,2.0),w2); B.box((*c_,2.13),(l[0]+.1,l[1]+.1,.1),tr_)
        obj(B.mesh('tuong'))
        if houses:
            rr=random.Random(9)
            for a,xs in((0,[(x,y1+2) for x in np.arange(-110,26,5.6)]),(math.pi/2*3,[(x1+3,y) for y in np.arange(-44,118,5.6)]),(math.pi/2,[(x0-3,y) for y in np.arange(-44,118,5.6)])):
                for x,y in xs: obj(house(rr.randrange(1,27))[0],(x,y,.1),a)
    @staticmethod
    def _co(SG,n): return os.path.exists(f'{HERE}/signs/{n}.svg')
