"""Khoang lái xe sát hạch số sàn + người lái thao tác được (tay có khớp ngón, chân, dây an toàn). Tọa độ theo xe: +Y đầu xe, -X bên trái (ghế lái).
Dùng: X=Khoang(so='05'); X.pose(c,a,d,steer,**trạng thái). Trạng thái: day(0-1), so(0-1 vào số 1), phanhtay(1 kéo-0 hạ), con/phanh/ga(0-1 đạp), xn(0-1 gạt trái), nhay(bool), den('xanh'|'do'|None), man(tên ảnh màn hình), tayP/tayT = tên thế tay hoặc (a,b,k)"""
from lib3d import *
from nguoi import Nguoi,RX,RY,RZ,mu,quay
SKIN='#dcab8a'
V3=lambda *a:np.array(a,float)
def _unit(v): return v/max(1e-9,np.linalg.norm(v))
def basis(f,p):
    """ma trận bàn tay: f = hướng ngón, p = hướng lòng bàn tay"""
    y=_unit(np.array(f,float)); z=-np.array(p,float); z=_unit(z-y*np.dot(z,y)); return np.stack([np.cross(y,z),y,z],1)
def _rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def _rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def _ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
FG=[((-.031,.088,0),.10,(.043,.026,.021),.0098),((-.010,.093,.002),.03,(.047,.030,.022),.0101),((.0115,.089,.001),-.04,(.044,.028,.022),.0096),((.031,.080,-.002),-.13,(.034,.021,.019),.0084)]
TH=((-.024,.022,-.010),(.044,.034,.027),.0125)
class Hand:
    """bàn tay phải (tay trái = lật gương). curl: 4 ngón x 3 khớp + ngón cái (khép, gập)"""
    def __init__(s,left=False,parent=None):
        s.left=left; B=Build(); m=mat(SKIN,.5); s.J=[]; J=s._joints(((0,0,0),)*4,(0,0))
        for p,_,L,r in FG: B.capsule((p[0]*.45,.012,-.002),p,.0145,m,.0125,12,3); B.capsule((p[0]*.75,.03,-.006),(p[0],p[1]-.008,-.006),.0125,m,.011,12,3)
        for i,f in enumerate(J[1:]):
            r=FG[i][3] if i<4 else TH[2]
            for k,(R,o) in enumerate(f): L=(FG[i][2] if i<4 else TH[1])[k]; B.capsule(o,o+R@V3(0,L-r*.4*(k==2),0),r*(1-.07*k),m,r*(.95-.09*k),14,4)
        B.capsule((-.018,.014,-.008),(-.034,.045,-.013),.0165,m,.0135); B.capsule((.02,.012,-.006),(.029,.06,-.006),.0145,m,.0125); B.ring=None
        B.rings([[Vector((x*math.cos(a),y,z*math.sin(a)-.001)) for a in np.linspace(0,2*math.pi,18,endpoint=False)] for y,x,z in((-.07,.027,.022),(-.02,.026,.0195),(.02,.031,.017))],m)
        me=B.mesh('hand',0); o=obj(me); q=o.modifiers.new('r','REMESH'); q.mode='VOXEL'; q.voxel_size=.0021; w=o.modifiers.new('s','SMOOTH'); w.factor=.5; w.iterations=5; dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg).to_mesh(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
        n=len(me.vertices); P=np.zeros(n*3,'f'); me.vertices.foreach_get('co',P); P=P.reshape(-1,3).astype(float); segs=[(V3(0,-.02,0),V3(0,.07,0))]; s.nb=16
        for f,Ls in zip(J[1:],[q[2] for q in FG]+[TH[1]]):
            for (R,o_),L in zip(f,Ls): segs.append((o_,o_+R@V3(0,L,0)))
        D=[]
        for i,(a,b) in enumerate(segs):
            u=np.clip(((P-a)@(b-a))/np.dot(b-a,b-a),0,1); d=np.linalg.norm(P-(a+u[:,None]*(b-a)),axis=1)
            if i==0: d=np.where((P[:,1]<.078),np.minimum(d*.25,.006),np.maximum(.004,(P[:,1]-.078)*1.1+.004))
            D.append(d)
        D=np.array(D).T; W=1/(D+.0012)**5; f0=np.argmin(D[:,1:],1)//3                       # mỗi đỉnh chỉ theo một ngón
        for i in range(1,16): W[(f0!=(i-1)//3),i]=0
        s.W=W/W.sum(1,keepdims=True); s.P=P; s.R0=[(np.eye(3),V3(0,0,0))]+[x for f in J[1:] for x in f]
        # móng tay
        NB=Build(); nm=mat('#e3b49c',.25,coat=.4); s.nv=[]
        for i,f in enumerate(J[1:]):
            R,o_=f[2]; L=(FG[i][2] if i<4 else TH[1])[2]; r=(FG[i][3] if i<4 else TH[2])*.86; b0=len(NB.v); NB.ball((0,0,0),1,nm,(r*.70,r*.86,r*.30),12,8); NB.v[b0:]=[tuple(o_+R@(np.array(v)+V3(0,L-r*.62,r*.78))) for v in NB.v[b0:]]; s.nv+=[i*3+3]*(len(NB.v)-b0)
        s.NP=np.array(NB.v); 
        if left: P=P*[-1,1,1]; me.flip_normals()
        me.vertices.foreach_set('co',P.ravel()); me.shade_smooth(); me.materials.clear(); me.materials.append(m); s.o=obj(me,parent=parent); s.no=obj(NB.mesh('nail'),parent=parent)
        if left: s.no.data.flip_normals()
    def _joints(s,c,th):
        """trả về [[palm],[3 đốt]x4,[3 đốt ngón cái]] với (R,o) trong hệ bàn tay phải"""
        out=[[(np.eye(3),V3(0,0,0))]]
        for (p,sp,L,r),cu in zip(FG,c):
            R=_rz(sp*(1-.6*min(1,cu[0]))); o=np.array(p,float); q=[]
            for k in range(3): R=R@_rx(-cu[k]); q.append((R,o)); o=o+R@V3(0,L[k],0)
            out.append(q)
        R=_rz(.72)@_rx(-.32-.5*th[0])@_rz(-.75*th[0])@_ry(-.9); o=np.array(TH[0],float); q=[]
        for k in range(3): R=R@_rx(0 if k==0 else -th[1]*(.8 if k==1 else 1)); q.append((R,o)); o=o+R@V3(0,TH[1][k],0)
        return out+[q]
    def set(s,R,w,curl,th,fore=None):
        """fore = hướng cẳng tay -> cổ tay xoay theo, không bị gãy khúc"""
        J=s._joints(curl,th); T=[(np.eye(3),V3(0,0,0))]+[x for f in J[1:] for x in f]; Q=np.zeros_like(s.P); N=np.zeros_like(s.NP); nb=np.array(s.nv)
        for i,((Ra,oa),(R0,o0)) in enumerate(zip(T,s.R0)):
            M=Ra@R0.T; Q+=s.W[:,i:i+1]*((s.P-o0)@M.T+oa); k=nb==i
            if k.any(): N[k]=(s.NP[k]-o0)@M.T+oa
        F=np.array([-1,1,1.]) if s.left else 1
        Q=(Q*F)@R.T; N=(N*F)@R.T
        if fore is not None:
            k=np.clip((.022-s.P[:,1])/.05,0,1)[:,None]; k=k*k*(3-2*k); M=np.array(Vector(R[:,1].tolist()).rotation_difference(Vector(np.array(fore).tolist())).to_matrix()); Q=Q*(1-k)+(Q@M.T)*k
        for o,X in((s.o,Q),(s.no,N)): X=X+w; o.data.vertices.foreach_set('co',X.astype('f').ravel()); o.data.update()
class Tube:
    """ống tay áo / ống quần: vòng tròn dọc theo đường cong qua các điểm, cập nhật mỗi khung"""
    def __init__(s,m,n=16,k=22,parent=None): s.n,s.k=n,k; B=Build(); B.rings([[Vector((math.cos(a),i,math.sin(a))) for a in np.linspace(0,2*math.pi,n,endpoint=False)] for i in range(k)],m); s.o=obj(B.mesh('tube',80),parent=parent)
    def set(s,P,r,fold=0):
        P=np.array(P,float); t=np.linspace(0,1,s.k); q=len(P); C=np.array([(1-u)**2*P[0]+2*u*(1-u)*P[1]+u*u*P[2] for u in t]) if q==3 else None
        a,b,c=P; l1,l2=np.linalg.norm(b-a),np.linalg.norm(c-b); d=t*(l1+l2); C=np.where((d<l1)[:,None],a+(b-a)*(d/l1)[:,None],b+(c-b)*((d-l1)/l2)[:,None]); 
        for _ in range(5): C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
        T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); up=_unit(np.cross(c-a,b-a)+1e-6); U=up-T*(T@up)[:,None]; U/=np.linalg.norm(U,axis=1,keepdims=True); W=np.cross(T,U); rr=np.interp(t,np.linspace(0,1,len(r)),r); A=np.linspace(0,2*math.pi,s.n,endpoint=False); f=1+fold*np.sin(t[:,None]*46+2.3*np.sin(A*2)+A)*np.exp(-((t-.5)/.17)[:,None]**2)+fold*.5*np.sin(t[:,None]*75+A*1.0)
        X=C[:,None]+(rr[:,None]*f)[...,None]*(np.cos(A)[None,:,None]*U[:,None]+np.sin(A)[None,:,None]*W[:,None]); s.o.data.vertices.foreach_set('co',X.astype('f').ravel()); s.o.data.update()
def ik(a,c,l1,l2,pole):
    a,c=np.array(a,float),np.array(c,float); v=c-a; d=min(np.linalg.norm(v),(l1+l2)*.999); v=_unit(v); x=(l1*l1-l2*l2+d*d)/(2*d); h=math.sqrt(max(0,l1*l1-x*x)); p=np.array(pole,float); p=_unit(p-v*np.dot(p,v)); return a+v*x+p*h
# ---------- hình cho đồng hồ, màn hình chấm điểm ----------
def _img(name,w,h,bg,fn,emit=1.0):
    p=f'{TEX}/{name}.png'; im=Image.new('RGB',(w,h),bg); fn(ImageDraw.Draw(im),im); im.save(p); return image_mat(p,.35,emit=emit)
def man_hinh(ten,bai,dong,mau='#ffffff',diem='100',tg='00:00',so='05'):
    """màn hình thiết bị chấm điểm trên xe: bài đang thi, trạng thái, tổng điểm, thời gian (nội dung hiển thị theo QCVN 40:2024 mục 2.3.4.2.6)"""
    def f(d,im):
        d.rectangle([0,0,960,92],fill='#0b57a4'); d.text((30,44),f'XE SỐ {so}',font=FONT(46),fill='#fff',anchor='lm'); d.text((930,44),'HẠNG B',font=FONT(46),fill='#ffd84a',anchor='rm')
        s=66
        while d.textlength(bai,font=FONT(s,'Black'))>900: s-=3
        d.text((480,165),bai,font=FONT(s,'Black'),fill='#fff',anchor='mm'); s=58
        while d.textlength(dong,font=FONT(s))>900: s-=3
        d.text((480,262),dong,font=FONT(s),fill=mau,anchor='mm')
        for x,a,b,c in((30,'ĐIỂM',diem,'#5dff9b'),(495,'THỜI GIAN',tg,'#ffffff')): d.rounded_rectangle([x,335,x+435,580],24,fill='#14304f'); d.text((x+217,374),a,font=FONT(38),fill='#a9c6e6',anchor='mm'); d.text((x+217,480),b,font=FONT(118,'Black'),fill=c,anchor='mm')
    return _img('man_'+ten,960,600,'#071a30',f,1.1)
def _dongho(d,im):
    for cx,lab,mx,st in((330,'x1000 v/ph',8,1),(1070,'km/h',180,20)):
        d.ellipse([cx-215,35,cx+215,465],outline='#8fa3b5',width=6)
        N=int(mx/st)
        for i in range(N+1): a=math.radians(135+270*i/N); c,s=math.cos(a),math.sin(a); d.line([cx+c*196,250+s*196,cx+c*170,250+s*170],fill='#fff' if not(lab[0]=='x' and i>=6) else '#ff4a3a',width=7); d.text((cx+c*138,250+s*138),str(i*st),font=FONT(32),fill='#f3f6fa',anchor='mm')
        d.text((cx,350),lab,font=FONT(28),fill='#b9c6d2',anchor='mm')
    d.rounded_rectangle([600,240,800,440],16,fill='#10263c'); d.text((700,300),'12:05',font=FONT(48),fill='#cfe6ff',anchor='mm'); d.text((700,375),'5 °km'.replace('°',''),font=FONT(32),fill='#9fc0dd',anchor='mm')
VL=V3(-.36,.27,.84); VN=_unit(V3(0,-.90,.43)); VX=V3(1,0,0); VU=np.cross(VN,VX)*-1; VU=VU if VU[2]>0 else -VU; VR=.182    # vô lăng: tâm, pháp tuyến, ngang, dọc
QV=1 if np.dot(np.cross(VX,VU),VN)>0 else -1                          # chiều dương của góc trên vành quanh trục VN
rim=lambda a:VL+VR*(math.cos(a)*VX+math.sin(a)*VU)
FLAT=((.12,.18,.12),)*4; FIST=((1.15,1.35,.75),(1.2,1.4,.8),(1.2,1.4,.8),(1.15,1.35,.8)); HOLD=((.75,1.15,.6),(.8,1.2,.6),(.85,1.2,.65),(.85,1.15,.65)); KNOB=((.55,.75,.45),(.6,.85,.5),(.6,.9,.5),(.55,.85,.5)); PINCH=((.75,.7,.35),(.8,.8,.4),(1.1,1.2,.7),(1.2,1.3,.8)); POINT=((.2,.25,.15),(.45,.55,.3),(1.1,1.2,.7),(1.2,1.3,.8))
class Khoang:
    def __init__(s,so='05',color='#f4f5f6',ao='#5d87b8',plate='30A-000.05'):
        sc=bpy.context.scene; sc.cycles.transparent_max_bounces=12; s.car=Car(color,plate=plate,sat_hach=so,trong=True); s.root=s.car.root; s.so=so; P=s.root; K=mat('#34373c',.62); D=mat('#85817a',.8); G=mat('#6d6f72',.85); SV=mat('#b7bbc0',.28,.85); FB=noisy('vaighe','#5d6066','#6b6e74',60,.95,.3)
        # sàn, trần, ốp cửa
        B=Build(); B.box((0,-.3,.255),(1.5,2.7,.03),noisy('tham','#55565a','#66686c',40,.98,.4)); B.box((0,.98,.5),(1.5,.03,.55),D); obj(B.mesh('san'),parent=P)
        B=Build(); [B.box((x*.79,.42,.62),(.05,1.15,.62),D) for x in(-1,1)]; [B.box((x*.745,.35,.76),(.07,.5,.05),K) for x in(-1,1)]; [B.box((x*.755,.42,.83),(.02,.12,.025),SV) for x in(-1,1)]; [B.box((x*.79,-.75,.62),(.05,1.0,.62),D) for x in(-1,1)]; obj(B.mesh('cua'),parent=P,bevel=.015)
        # táp lô: biên dạng kéo ngang
        pr=[(1.14,.90),(.80,.955),(.60,.95),(.535,.915),(.51,.84),(.545,.70),(.60,.58),(.95,.56)]; B=Build(); xs=(-.765,-.6,.6,.765); B.rings([[Vector((x,y-(.0 if abs(x)<.7 else -.05),z)) for y,z in pr] for x in xs],K); s.dash=obj(B.mesh('dash',25),parent=P,bevel=.012)
        B=Build(); B.rings([[Vector((-.36+.198*math.copysign(abs(math.cos(a))**.6,math.cos(a)),y,.90+h*abs(math.sin(a))**.6)) for a in np.linspace(0,math.pi,20)] for y,h in((.70,.10),(.46,.125),(.46,.117),(.70,.09))],K,close=False); obj(B.mesh('vom',60),parent=P,bevel=.004); B=Build(); B.quad([(-.53,.545,.905),(-.19,.545,.905),(-.19,.575,1.01),(-.53,.575,1.01)],_img('dongho',1400,500,'#0a0f15',_dongho,.9)); obj(B.mesh('dongho'),parent=P)
        # kim đồng hồ, đèn xi nhan
        def needle(cx,c='#ff5a3c'): B=Build(); B.box((0,-.002,.017),(.0035,.002,.036),mat(c,.4,emit=2)); o=obj(B.mesh('kim'),(-.53+.34*cx/1400,.553,.957),(-.28,0,0),parent=P); return o
        s.kv,s.ks=needle(330),needle(1070); B=Build(); g=mat('#1fe06a',.3,emit=6); x,z=-.36,.995; B.add([(x-.02,.566,z),(x-.004,.566,z+.012),(x-.004,.566,z+.005),(x+.012,.566,z+.005),(x+.012,.566,z-.005),(x-.004,.566,z-.005),(x-.004,.566,z-.012)],[(0,2,1),(0,5,2),(0,6,5),(2,5,4,3)],g); s.mt=obj(B.mesh('muiten',0),parent=P)
        # cụm giữa: cửa gió, đầu phát, nút, nút khẩn cấp
        B=Build(); [B.box((x,.522,.875),(.13,.02,.05),mat('#101113',.4)) for x in(-.075,.075,-.66,.66)]; [B.box((x,.512,.875+q),(.125,.01,.004),D) for x in(-.075,.075,-.66,.66) for q in(-.015,0,.015)]; B.box((0,.515,.79),(.27,.02,.09),mat('#0d1117',.15)); B.box((0,.505,.735),(.034,.02,.022),mat('#d8262a',.35)); [B.cyl((x,.55,.67),(x,.518,.675),.024,SV,24) for x in(-.08,0,.08)]; B.box((.38,.527,.80),(.40,.012,.004),D); obj(B.mesh('giua'),parent=P,bevel=.004)
        # thiết bị chấm điểm trên táp lô: màn hình, đèn 2 màu xanh-đỏ, loa
        B=Build(); B.box((0,.70,.965),(.09,.09,.03),K); B.box((0,.70,1.045),(.232,.022,.152),mat('#15181c',.45),(-.12,0,0)); s.manbox=obj(B.mesh('thietbi'),parent=P,bevel=.006); B=Build(); B.box((.18,.70,1.0),(.085,.06,.10),mat('#e4e6e8',.45)); [B.cyl((.18+(i%4-1.5)*.014,.668,.975+(i//4)*.013),(.18+(i%4-1.5)*.014,.671,.975+(i//4)*.013),.004,K,8) for i in range(12)]; obj(B.mesh('loa'),parent=P,bevel=.008)
        B=Build(); B.box((-.158,.70,1.03),(.052,.05,.122),mat('#e4e6e8',.45)); obj(B.mesh('hopden'),parent=P,bevel=.006); s.den={}
        for nm,z,c,dk in(('do',1.06,'#ff2a22','#5a1512'),('xanh',1.0,'#1ee66e','#0f4a26')):
            for on in(0,1): B=Build(); B.ball((-.158,.675,z),.0195,mat(c if on else dk,.2,emit=7*on,coat=.5),(1,.55,1),22,12); o=obj(B.mesh('dentrong'),parent=P); s.den[nm,on]=o
        s.scr={}; s.root_scr=P
        # vô lăng
        s.vl=empty(); s.vl.parent=P; B=Build(); A=np.linspace(0,2*math.pi,72,endpoint=False); lt=mat('#1d1e21',.5)
        R=[[Vector(tuple((VR+.0155*math.cos(b))*(math.cos(a)*VX+math.sin(a)*VU)+VN*.0155*math.sin(b))) for b in np.linspace(0,2*math.pi,16,endpoint=False)] for a in A]; B.rings(R+[R[0]],lt,cap=False)
        hub=lambda r,h:[Vector(tuple(r*(math.cos(a)*VX+.82*math.sin(a)*VU)+VN*h)) for a in np.linspace(0,2*math.pi,32,endpoint=False)]; B.rings([hub(.055,-.05),hub(.078,-.02),hub(.076,.006),hub(.055,.018),hub(.01,.022)],lt); B.rings([hub(.02,.0225),hub(.018,.025)],SV)
        for a in(math.radians(4),math.radians(176),math.radians(270)): u=math.cos(a)*VX+math.sin(a)*VU; w=np.cross(VN,u); B.rings([[Vector(tuple(u*r+w*q*hw+VN*(h+dz))) for q,dz in((-1,0),(1,0),(1,-.014),(-1,-.014))] for r,hw,h in((.06,.027,.002),(.12,.02,-.004),(.18,.015,0))],lt)
        s.vlm=obj(B.mesh('volang',50),parent=s.vl); s.vl.location=tuple(VL); B=Build(); B.cyl(tuple(VL-VN*.03),tuple(VL-VN*.30),.045,K,20,.06); obj(B.mesh('truc'),parent=P)
        s.can=empty(); s.can.parent=P; s.can.location=tuple(VL-VN*.075+V3(-.04,0,0)); B=Build(); B.capsule((0,0,0),(-.125,-.012,.012),.0062,K,.0078); B.capsule((-.125,-.012,.012),(-.172,-.018,.016),.0105,K,.0095); B.cyl((-.139,-.0138,.013),(-.143,-.0143,.0134),.0112,SV,18); obj(B.mesh('canxinhan'),parent=s.can); B=Build(); q=VL-VN*.075; B.capsule(tuple(q+V3(.04,0,0)),tuple(q+V3(.17,-.015,.015)),.0065,K,.0095); obj(B.mesh('cangat'),parent=P)
        # bệ giữa, cần số, phanh tay
        B=Build(); B.box((0,.18,.40),(.21,.80,.24),D); B.box((0,-.36,.42),(.20,.34,.28),D); B.box((0,.17,.523),(.15,.2,.008),mat('#17191c',.3)); obj(B.mesh('be'),parent=P,bevel=.02); s.cs=empty(); s.cs.parent=P; s.cs.location=(0,.17,.50); B=Build(); B.rings([[Vector((r*math.cos(a),r*1.1*math.sin(a),z)) for a in np.linspace(0,2*math.pi,24,endpoint=False)] for z,r in((.025,.058),(.045,.044),(.055,.046),(.075,.031),(.085,.033),(.105,.018),(.115,.012))],mat('#1b1c1f',.8)); B.cyl((0,0,.1),(0,0,.165),.0065,SV); B.rings([[Vector((r*math.cos(a),r*math.sin(a),z)) for a in np.linspace(0,2*math.pi,28,endpoint=False)] for z,r in((.155,.011),(.165,.019),(.182,.0255),(.198,.0255),(.209,.020),(.213,.012))],mat('#1a1b1e',.35,coat=.4)); obj(B.mesh('canso',60),parent=s.cs)
        def so_(d,im):
            for x in(70,150,230): d.line([x,75,x,225],fill='#fff',width=9)
            d.line([70,150,230,150],fill='#fff',width=9)
            for x,y,t in((70,42,'1'),(70,258,'2'),(150,42,'3'),(150,258,'4'),(230,42,'5'),(230,258,'R')): d.text((x,y-3),t,font=FONT(50),fill='#ff5b4d' if t=='R' else '#fff',anchor='mm')
        B=Build(); c=.0155; B.quad([(-c,-c,.2138),(c,-c,.2138),(c,c,.2138),(-c,c,.2138)],_img('so',300,300,'#1a1b1e',so_,.3)); obj(B.mesh('nhanso'),parent=s.cs)
        s.pt=empty(); s.pt.parent=P; s.pt.location=(.035,-.40,.545); B=Build(); B.box((0,.06,0),(.022,.14,.02),SV); B.capsule((0,.10,.002),(0,.215,.004),.0155,K,.0165); B.cyl((0,.225,.004),(0,.239,.004),.0085,SV,16); obj(B.mesh('phanhtay'),parent=s.pt,bevel=.003); B=Build(); B.rings([[Vector((.035+.024*math.cos(a),-.36+.075*math.sin(a),z)) for a in np.linspace(0,2*math.pi,20,endpoint=False)] for z in(.55,.575)],mat('#1b1c1f',.85)); obj(B.mesh('bo'),parent=P)
        # bàn đạp
        s.bd={}
        for nm,x,w,h in(('con',-.505,.062,.055),('phanh',-.355,.075,.055),('ga',-.245,.05,.115)):
            e=empty(); e.parent=P; e.location=(x,.80,.66); B=Build(); B.box((0,-.035,-.13),(.014,.012,.27),SV,(-.25,0,0)); B.box((0,-.085,-.27 if nm!='ga' else -.285),(w,.016,h),mat('#17181a',.8),(-.55,0,0)); [B.box((0,-.0935-.0,-.27+q if nm!='ga' else -.285+q),(w*.8,.006,.006),mat('#4a4d52',.6),(-.55,0,0)) for q in np.linspace(-h*.32,h*.32,4 if nm!='ga' else 6)]; obj(B.mesh('bandap'),parent=e,bevel=.004); s.bd[nm]=e
        # ghế
        def dem(B,c,d,m,rot=0,e=.42,cong=0):                          # tấm đệm phồng bo tròn (siêu bầu dục), cong: lõm ở giữa
            R=Euler((rot,0,0)).to_matrix(); sg=lambda v,k:math.copysign(abs(v)**k,v); rs=[]
            for q in np.radians(np.linspace(-90,90,17)):
                r=max(.002,abs(math.cos(q))**e); rs.append([Vector(c)+R@Vector((d[0]/2*r*sg(math.cos(a),e),d[1]/2*r*sg(math.sin(a),e)-cong*(1-min(1,abs(r*sg(math.cos(a),e)))**2)*(1 if math.sin(a)>0 else .3),d[2]/2*sg(math.sin(q),e))) for a in np.linspace(0,2*math.pi,44,endpoint=False)])
            B.rings(rs,m)
        DA=noisy('vienghe','#2c2e32','#34363b',70,.85,.3)
        for x in(-.36,.36):
            B=Build(); dem(B,(x,-.17,.405),(.40,.54,.15),FB,.10); [dem(B,(x+q*.215,-.17,.425),(.10,.52,.15),DA,.10) for q in(-1,1)]; dem(B,(x,-.51,.79),(.38,.15,.66),FB,-.20,.40,.02); [dem(B,(x+q*.195,-.485,.77),(.10,.19,.56),DA,-.20) for q in(-1,1)]; dem(B,(x,-.545,1.05),(.36,.13,.16),DA,-.20); dem(B,(x,-.615,1.235),(.25,.10,.155),DA,-.12); [B.cyl((x+q*.055,-.585,1.08),(x+q*.055,-.61,1.19),.006,SV,10) for q in(-1,1)]; B.box((x,-.16,.31),(.38,.42,.08),K); obj(B.mesh('ghe',60),parent=P)
        B=Build(); [dem(B,(q*.33,-1.12,.42),(.66,.50,.2),FB,.05) for q in(-1,1)]; [dem(B,(q*.33,-1.42,.72),(.66,.16,.54),FB,-.25) for q in(-1,1)]; [dem(B,(q*.36,-1.50,1.03),(.24,.10,.13),DA,-.2) for q in(-1,1)]; obj(B.mesh('ghesau',60),parent=P)
        B=Build(); B.box((0,.42,1.315),(.23,.03,.062),K); B.quad([(-.105,.404,1.29),(.105,.404,1.29),(.105,.404,1.34),(-.105,.404,1.34)],mat('#aebfca',.05,1)); B.cyl((0,.43,1.33),(0,.47,1.38),.008,K); obj(B.mesh('guong'),parent=P,bevel=.006)
        # dây an toàn
        s.belt=[]; B=Build(); B.box((-.745,-.47,1.10),(.03,.05,.09),K); obj(B.mesh('moc'),parent=P,bevel=.006); B=Build(); B.box((-.118,-.235,.50),(.032,.045,.09),K,(0,.12,0)); B.box((-.113,-.235,.546),(.024,.028,.006),mat('#e02a20',.4,emit=.25),(0,.12,0)); obj(B.mesh('khoa'),parent=P,bevel=.004); s.luoi=empty(); s.luoi.parent=P; B=Build(); B.box((0,0,.016),(.052,.010,.03),K); B.box((0,0,-.014),(.024,.003,.04),SV); obj(B.mesh('luoi'),parent=s.luoi,bevel=.002)
        m=noisy('day','#2b2d31','#383b40',250,.7,.3); s.bn=40; s.bm=[]
        for _ in range(2): B=Build(); B.rings([[Vector((0,i,0)),Vector((1,i,0))] for i in range(s.bn)],m,close=False); s.bm.append(obj(B.mesh('daiday',80),parent=P))
        # người lái: hông ở mặt ghế, mắt ngang gương, tay chân tự vươn tới vô lăng, cần số, bàn đạp
        s.hd=empty(); s.hd.parent=P; s.ng=Nguoi('nam',ao,'#33405a',parent=P,dau=s.hd)
        s.li=[]
        for loc,en,sz,rot in(((0,.05,1.36),9,.8,(0,0,0)),((-.40,.60,.60),.7,.25,(.5,0,0)),((.02,.60,.50),2.0,.2,(.3,-1.2,0)),((.62,-.15,1.0),2.5,.3,(0,1.35,0))):
            l=bpy.data.lights.new('trongxe','AREA'); l.energy=en; l.size=sz; l.color=(1,.98,.95); o=bpy.data.objects.new('trongxe',l); sc.collection.objects.link(o); o.parent=P; o.location=loc; o.rotation_euler=rot; o.visible_camera=False; o.visible_glossy=False; o.visible_transmission=False; s.li.append(o)
    def man(s,ten,*a,**k):
        B=Build(); y=.6975; R=Euler((-.12,0,0)).to_matrix(); c=Vector((0,.70,1.045)); w,h=.108,.0675; B.quad([c+R@Vector((x,-.0125,z)) for x,z in((-w,-h),(w,-h),(w,h),(-w,h))],man_hinh(ten,*a,so=s.so,**k)); s.scr[ten]=obj(B.mesh('man'),parent=s.root)
    # ---------- các thế tay: trả về (R, cổ tay, độ gập 4 ngón, ngón cái) ----------
    def _grip(s,tay,g,f,p,curl,th,off=(0,.088,-.026)):
        """g = điểm nắm; tay trái: tính như tay phải trong gương"""
        F=np.array([-1,1,1.]) if tay else np.ones(3); R=basis(np.array(f)*F,np.array(p)*F); w=np.array(g)*F-R@np.array(off)
        if tay: return np.diag(F)@R@np.diag(F),w*F,curl,th
        return R,w,curl,th
    def the(s,ten,tay,st):
        g=s._grip
        if ten=='volang': F=st.get('nam',0); sg=1 if tay==0 else -1; a=math.radians(-8)+F; a=a if tay==0 else math.pi-a; nh=st.get('nhac',(0,0))[tay]; Q=quay(VN,sg*F*.85*QV); c=tuple(tuple(x*(1-.35*nh) for x in y) for y in HOLD); return g(tay,rim(a)+VN*.018*nh,Q@V3(-.05*sg,.92,.36),Q@V3(-sg,0,0),c,(.55*(1-.5*nh),.55*(1-.5*nh)),(0,.080,-.024))
        if ten=='dui': return g(tay,(-.22 if tay==0 else -.50,.02,.665),(-.1 if tay==0 else .1,.95,-.15),(0,0,-1),FLAT,(.1,.2),(0,.07,-.02))
        if ten=='keo': c=s.tong(st['day']); return g(tay,c+V3(.0,0,.03),(-.80,.25,-.35) if st['day']<.5 else (-.25,.30,-.9),(-.2,-.5,-.6) if st['day']<.5 else (-.85,-.2,.0),PINCH,(.75,.35),(-.012,.118,-.040))
        if ten=='canso': k=s.so_pos(st['so']); return g(tay,k,(-.15,.80,-.52),(-.05,-.5,-.85),KNOB,(.45,.5),(-.004,.080,-.038))
        if ten=='phanhtay': a=s.pt_a(st['phanhtay']); d=V3(0,math.cos(a),math.sin(a)); q=V3(.035,-.40,.545)+d*.165; return g(tay,q,(.80,.52,-.30),(-.30,.05,-.95),FIST,(.35,.55),(.0,.080,-.026))
        if ten=='xinhan': q=s.can_tip(st['xn']); return g(tay,q,(.55,.80,.12),(.35,-.25,-.9),POINT,(.35,.35),(-.034,.150,-.022))
        if ten=='xinhan_len': q=s.can_tip(st['xn']); return g(tay,q,(.55,.78,.30),(.35,-.35,-.85),POINT,(.35,.35),(-.034,.146,.016))
    def tong(s,k):
        """đường đi của lưỡi khóa: vai trái -> trước ngực -> khóa hông phải"""
        P=[V3(-.70,-.24,.80),V3(-.52,-.06,.90),V3(-.28,-.02,.80),V3(-.14,-.12,.66),V3(-.122,-.232,.578)]; x=[0,.3,.6,.85,1]; return V3(*[pchip(x,[p[i] for p in P])(k) for i in range(3)])
    def so_ang(s,k): a=min(1,k*2); b=max(0,k*2-1); return (-.30*b,-.22*a)                   # về trái rồi đẩy lên = số 1
    def so_pos(s,k): ax,ay=s.so_ang(k); return V3(0,.17,.50)+np.array(Euler((ax,ay,0)).to_matrix()@Vector((0,0,.195)))
    pt_a=staticmethod(lambda k:math.radians(4+30*k))
    def can_tip(s,k): return np.array(s.can.location)+np.array(Euler((0,-.30*k,0)).to_matrix()@Vector((-.150,-.015,.0145)))*1.0
    def _chan(s,nm,con,phanh,ga):
        if nm=='san': return V3(-.50,.60,.355),-.30
        k={'con':con,'phanh':phanh,'ga':ga}[nm]; e=s.bd[nm]; z=-.27 if nm!='ga' else -.285; pad=np.array(e.location)+np.array(Euler(e.rotation_euler).to_matrix()@Vector((0,-.10,z))); pi=.62-.50*k; return pad-np.array(Euler((pi,0,0)).to_matrix()@Vector((0,.105,-.078))),pi
    bvh=None
    def _ap(s,C):
        """cho dây an toàn nằm sát ngoài áo: chiếu từng điểm từ phía trước-trên xuống thân người, lấy chỗ nằm ngoài cùng"""
        C=C.copy(); e=Vector((0,.80,.60)).normalized(); n=len(C); H=np.zeros(n)
        for i in range(1,n-1):
            q=Vector(C[i].tolist()); p,_n,_i,d=s.bvh.ray_cast(q+e*.45,-e,.60)
            H[i]=.45-d+.010 if p is not None else -1
        H=np.array([H[max(0,i-1):i+2].max() for i in range(n)]); H=np.clip(H,0,None); H=np.convolve(np.r_[[H[0]]*2,H,[H[-1]]*2],[.1,.2,.4,.2,.1],'valid'); H[0]=H[-1]=0
        return C+H[:,None]*np.array(e)
    def pose(s,c,a,d=0,steer=0,pitch=0,lamps={},day=1,so=1,phanhtay=0,con=0,phanh=0,ga=0,xn=0,nhay=False,den=None,man=None,tayP='volang',tayT='volang',chanT='con',chanP='phanh',rpm=.8,kmh=0,nhin=0,rung=0,doc=0,vl=0):
        # vl: góc vô lăng (rad, dương = đánh sang phải). Hai tay kéo - đẩy: mỗi nhịp 105 độ, một tay nắm quay theo vành, tay kia trượt về chỗ đón
        s.car.pose(c,a,d,steer,pitch,doc=doc,**lamps); NH=math.radians(105); u=(abs(vl)/NH+.5)%2; tr=u if u<1 else 2-u; F0=math.radians(-44)+tr*NH; ph_=1 if u<1 else 0; mem=min(1,abs(vl)/.05); hd_=mem*min(1,min(tr,1-tr)*6)
        giu=(1 if vl>0 else 0) if ph_ else (0 if vl>0 else 1); st=dict(day=day,so=so,phanhtay=phanhtay,xn=xn,nam=F0+math.radians(-8)*0,nhac=tuple(hd_*(i!=giu) for i in(0,1))); s.vl.rotation_euler=Matrix(quay(VN,-vl*QV).tolist()).to_euler()
        s.mt.hide_render=not nhay; [setattr(o,'hide_render',on!=(1 if den==nm else 0)) for (nm,on),o in s.den.items()]; [setattr(o,'hide_render',n!=man) for n,o in s.scr.items()]
        kq=Euler((-.28,0,0)).to_matrix(); s.kv.rotation_euler=(kq@Euler((0,math.radians(-135+270*rpm/8),0)).to_matrix()).to_euler(); s.ks.rotation_euler=(kq@Euler((0,math.radians(-135+270*kmh/180),0)).to_matrix()).to_euler()
        ax,ay=s.so_ang(so); s.cs.rotation_euler=(ax,ay,0); s.pt.rotation_euler=(s.pt_a(phanhtay),0,0); s.can.rotation_euler=(0,-.30*xn,0)
        for nm,k in(('con',con),('phanh',phanh),('ga',ga)): s.bd[nm].rotation_euler=(.34*k*(1 if nm!='phanh' else .55),0,0)
        # dây
        q=s.tong(day); top=V3(-.73,-.47,1.11); low=V3(-.60,-.30,.36); k=min(1,max(0,(day-.15)/.6)); mid=[top,V3(-.525,-.385,1.075)*k+(top*.75+q*.25)*(1-k),V3(-.455,-.285,1.0)*k+(top*.55+q*.45)*(1-k),V3(-.36,-.232,.86)*k+(top*.35+q*.65)*(1-k),V3(-.25,-.205,.72)*k+(top*.15+q*.85)*(1-k),q]; lap=[low,V3(-.53,-.10,.55)*k+(low*.6+q*.4)*(1-k),V3(-.33,-.075,.575)*k+(low*.3+q*.7)*(1-k),q]
        s.luoi.location=tuple(q); s.luoi.rotation_euler=(0,1.0*(1-k)+.12,0)
        # người: thân ngả theo ghế, đầu thẳng và quay theo mắt nhìn
        N=s.ng; N.G={}; N.goc=V3(-.36,-.255,.575); G=N.G; G['root']=RX(.36); G['spine05']=RX(.30); G['spine04']=RX(.20); G['spine03']=RX(.14); G['spine02']=RX(.08); G['spine01']=RX(.04); G['neck01']=RZ(.45*nhin)@RX(-.05); G['head']=RZ(nhin)@RX(.02); N.fk()
        for i,p in enumerate((tayP,tayT)):
            A,B,k=p if isinstance(p,tuple) else (p,p,0); RA,wA,cA,tA=s.the(A,i,st)
            if k>0 and B!=A:
                RB,wB,cB,tB=s.the(B,i,st); k=k*k*(3-2*k); qA,qB=Matrix(RA.tolist()).to_quaternion(),Matrix(RB.tolist()).to_quaternion(); R=np.array(qA.slerp(qB,k).to_matrix()); w=wA*(1-k)+wB*k+V3(0,-.03,.05)*math.sin(math.pi*k); cu=np.array(cA)*(1-k)+np.array(cB)*k; cu=cu*(1-.45*math.sin(math.pi*k)); th=np.array(tA)*(1-k)+np.array(tB)*k
            else: R,w,cu,th=RA,wA,np.array(cA),tA
            x=1 if i==0 else -1; b='RL'[i]; N.chi(b,w,(x*.55,-.15,-.8)); N.tay(b,R,cu,th)
        for i in(0,1):
            nm=chanP if i==0 else chanT; f,pi=s._chan(nm,con,phanh,ga) if not isinstance(nm,tuple) else (0,0)
            if isinstance(nm,tuple):                                   # (bàn đạp A, bàn đạp B, 0..1): nhấc chân chuyển sang bàn đạp khác
                (fA,pA),(fB,pB),q=s._chan(nm[0],con,phanh,ga),s._chan(nm[1],con,phanh,ga),nm[2]; q=q*q*(3-2*q); f=fA*(1-q)+fB*q+V3(0,-.045,.012)*math.sin(math.pi*q); pi=pA*(1-q)+pB*q
            x=1 if i==0 else -1; N.chan('RL'[i],f,(x*.12,.1,1),pi)
        N.ve()
        if s.bvh is None:
            from mathutils.bvhtree import BVHTree
            o=next(o for o,_,_ in N.o if o.name.startswith('ng_ao')); me=o.data; s.bvh=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[tuple(f.vertices) for f in me.polygons])
        for o,pts,sd in((s.bm[0],mid,V3(.75,.1,.62)),(s.bm[1],lap,V3(0,-.35,.95))):
            pts=np.array(pts); u=np.linspace(0,1,s.bn); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; L/=L[-1]; C=np.stack([[pchip(L,pts[:,i])(x) for x in u] for i in range(3)],1); C=s._ap(C) if day>.17 else C; T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); S_=sd-T*(T@sd)[:,None]; S_/=np.linalg.norm(S_,axis=1,keepdims=True); w=.023; X=np.stack([C-S_*w,C+S_*w],1); o.data.vertices.foreach_set('co',X.astype('f').ravel()); o.data.update()
