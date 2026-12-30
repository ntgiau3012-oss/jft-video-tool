"""Xe hơi dựng theo mặt cong thật (thay thân xe cũ): vỏ, nắp ca-pô, khoang kính, khe cửa, cụm đèn, lưới tản nhiệt đều là khối riêng.
Cách làm: mỗi mặt cong là hàm S(a,b)->(x,y,z); mọi chi tiết là một mảnh phẳng (shapely) cắt trên miền (a,b) rồi uốn theo S, nên mép luôn sắc và bóng đổ mượt.
Kích thước xe con: dài 4,4 rộng 1,79 cao 1,47, trục cơ sở 2,68 m, bánh bán kính 0,32."""
from lib3d import *
from lib3d import _M,_new
from shapely.geometry import Polygon,LineString,Point,box as R_
from shapely.ops import unary_union
WY=(1.36,-1.32); WZ=.32
def P1(X,Y):                                                         # nội suy mượt, chạy trên mảng
    X=np.array(X,float); Y=np.array(Y,float); o=np.argsort(X); X,Y=X[o],Y[o]; h=np.diff(X); d=np.diff(Y)/h; m=np.zeros(len(X)); m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(X)-1):
        if d[i-1]*d[i]>0: w1=2*h[i]+h[i-1]; w2=h[i]+2*h[i-1]; m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    def f(t):
        t=np.clip(np.asarray(t,float),X[0],X[-1]); i=np.clip(np.searchsorted(X,t,side='right')-1,0,len(h)-1); u=(t-X[i])/h[i]; return (1+2*u)*(1-u)**2*Y[i]+u*(1-u)**2*h[i]*m[i]+u*u*(3-2*u)*Y[i+1]+u*u*(u-1)*h[i]*m[i+1]
    return f
def _muot(v,k):
    """làm mượt đường cong nửa xe, hai đầu đối xứng qua trục giữa (x đổi dấu, y giữ)"""
    n=int(k*3); g=np.exp(-.5*(np.arange(-n,n+1)/k)**2); g/=g.sum(); x,y=v[:,0],v[:,1]; x=np.r_[-x[n:0:-1],x,-x[-2:-n-2:-1]]; y=np.r_[y[n:0:-1],y,y[-2:-n-2:-1]]; o=np.stack([np.convolve(x,g,'valid'),np.convolve(y,g,'valid')],1); o[0,0]=o[-1,0]=0; return o
KI={'sedan':dict(yf=2.2,yr=-2.2,W=.893,dz=0,
        hc=([2.25,2.12,1.95,1.7,1.4,1.2,.9,0,-1,-1.5,-1.85,-2.06,-2.2,-2.25],[.665,.715,.77,.832,.898,.935,.945,.950,.975,1.005,1.025,1.03,1.012,1.0]),
        B=[(0,0,1.27),(.16,.42,1.215),(.29,.735,1.03),(.33,.775,.93),(.70,.765,-1.40),(.745,.70,-1.56),(.86,.36,-1.655),(1,0,-1.69)],U=[(0,0,.47),(.16,.31,.445),(.29,.515,.365),(.33,.553,.27),(.70,.54,-.70),(.745,.49,-.80),(.86,.26,-.845),(1,0,-.86)],
        R=([.5,.35,.1,-.25,-.6,-.86],[1.385,1.418,1.452,1.462,1.442,1.396]),cua=-.99),
    'suv':dict(yf=2.2,yr=-2.2,W=.915,dz=.09,
        hc=([2.25,2.12,1.95,1.7,1.4,1.2,.9,0,-1,-1.5,-2.0,-2.25],[.80,.86,.915,.96,1.00,1.03,1.04,1.045,1.06,1.075,1.085,1.085]),
        B=[(0,0,1.25),(.16,.42,1.2),(.29,.745,1.03),(.33,.79,.93),(.70,.775,-1.86),(.745,.71,-2.02),(.86,.36,-2.10),(1,0,-2.13)],U=[(0,0,.42),(.16,.32,.40),(.29,.535,.325),(.33,.575,.23),(.70,.565,-1.55),(.745,.52,-1.69),(.86,.28,-1.77),(1,0,-1.80)],
        R=([.45,.3,.05,-.4,-1.2,-1.8],[1.585,1.625,1.665,1.685,1.668,1.605]),cua=-1.03)}
class Vo:
    """ba mặt cong của vỏ xe, nửa bên phải (x>=0); nửa trái là gương"""
    def __init__(s,kind):
        k=s.k=KI[kind]; W,yf,yr=k['W'],k['yf'],k['yr']; s.dz=k['dz']; P=[(x,yf-.105*(x/W)**2-.10*(x/W)**6) for x in np.linspace(0,W-.10,40)]+[(W-.012,yf-.42),(W,yf-.75),(W,-1.0),(W-.012,yr+.48)]+[(x,yr+.06*(x/W)**2+.07*(x/W)**6) for x in np.linspace(W-.08,0,40)]; P=np.array(P)
        a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=1400; P=np.stack([np.interp(np.linspace(0,a[-1],n),a,P[:,i]) for i in(0,1)],1); P=_muot(P,.085/(a[-1]/n)); a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s.L=a[-1]; s.a=np.linspace(0,s.L,n); s.P=np.stack([np.interp(s.a,a,P[:,i]) for i in(0,1)],1); T=np.gradient(s.P,s.a,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); s.N=np.stack([-T[:,1],T[:,0]],1); s.N*=np.sign(s.N[n//2,0])
        s.pf=P1([.16,.2,.25,.33,.50,.56,.62,.70,.80,.9],[.15,.09,.035,0,0,.010,.022,.045,.085,.13]); s.ps=P1([.16,.2,.28,.38,.52,.66,.735,.765,.80,.88,1.0],[.075,.045,.016,.017,.020,.008,.001,.0015,.009,.026,.052]); s.pr=P1([.16,.2,.27,.36,.55,.60,.635,.70,.85,.95,1.02],[.15,.09,.03,0,0,.012,.034,.040,.034,.022,.012])
        s.hc=P1(*k['hc']); s.Rc=P1(*k['R']); s.r=.05; u=np.linspace(0,1,900); f=lambda Q:_muot(np.stack([np.interp(u,[q[0] for q in Q],[q[j] for q in Q]) for j in(1,2)],1),14); s.u=u; s.B,s.U=f(k['B']),f(k['U'])
        s.zt=None; e=s._edge(s.a); s.zt=s.h(e[:,0],e[:,1])
    def h(s,x,y): x=np.abs(x); return s.hc(y)-.052*(x/.85)**2.4-.006*np.exp(-((x-.50)/.05)**2)*np.clip((y-1.1)/.3,0,1)
    def R(s,x,y): return s.Rc(y)-.042*(np.abs(x)/.55)**2.2
    def d(s,a,z):
        z=z-s.dz*np.clip((z-.2)/.35,0,1); Nx,Ny=(np.interp(a,s.a,s.N[:,i]) for i in(0,1)); y=np.interp(a,s.a,s.P[:,1]); o=np.maximum(Ny,0)**2*s.pf(z)+np.maximum(-Ny,0)**2*s.pr(z)+Nx**2*s.ps(z)
        for wy in WY: q=np.hypot(y-wy,z-WZ); o=o-.017*np.exp(-((q-.40)/.07)**2)*Nx**2*np.clip((.86-z)/.2,0,1)
        return o
    def _edge(s,a,o=0): return np.stack([np.interp(a,s.a,s.P[:,i])-np.interp(a,s.a,s.N[:,i])*(.045+s.r+o) for i in(0,1)],1)
    def S(s,a,b):
        """mặt hông: a = độ dài dọc viền xe từ giữa mũi xe, b = cao độ; phần trên cùng bo tròn vào nắp"""
        a=np.asarray(a,float); b=np.asarray(b,float); zt=np.interp(a,s.a,s.zt); r=s.r; z0=zt-r; z=np.minimum(b,z0); D=s.d(a,z); q=np.clip((b-z0)/r,0,math.pi/2); end=.045+r; d0=s.d(a,z0); D=np.where(b>z0,d0+(end-d0)*(1-np.cos(q)),D); z=np.where(b>z0,z0+r*np.sin(q),z)
        x=np.interp(a,s.a,s.P[:,0])-np.interp(a,s.a,s.N[:,0])*D; y=np.interp(a,s.a,s.P[:,1])-np.interp(a,s.a,s.N[:,1])*D; return np.stack([x,y,z],-1)
    def top(s,a): return np.interp(a,s.a,s.zt)-s.r+s.r*math.pi/2
    def T(s,x,y): x=np.asarray(x,float); return np.stack([x,np.asarray(y,float),s.h(x,y)],-1)
    def Rf(s,x,y): x=np.asarray(x,float); return np.stack([x,np.asarray(y,float),s.R(x,y)],-1)
    KA,KB=6.2,.48                                                    # đổi miền khoang kính sang cỡ gần mét
    def G(s,a,b):
        u=np.asarray(a,float)/s.KA; t=np.asarray(b,float)/s.KB; B=np.stack([np.interp(u,s.u,s.B[:,i]) for i in(0,1)],-1); U=np.stack([np.interp(u,s.u,s.U[:,i]) for i in(0,1)],-1); p0=np.concatenate([B,s.h(B[...,0],B[...,1])[...,None]-.004],-1); p1=np.concatenate([U,s.R(U[...,0],U[...,1])[...,None]-.004],-1)
        n=np.cross(np.gradient(s.B,axis=0)[0],[0,1]) if 0 else None; T=np.stack([np.interp(u,s.u,np.gradient(s.B[:,i])) for i in(0,1)],-1); T/=np.linalg.norm(T,axis=-1,keepdims=True)+1e-9; N=np.stack([-T[...,1],T[...,0],np.zeros_like(u)+.5],-1); t=t[...,None]; return p0*(1-t)+p1*t+N*(.020*4*t*(1-t))
    def sa(s,y): i=slice(len(s.a)//6,5*len(s.a)//6); return float(np.interp(-y,-s.P[i,1],s.a[i]))
    def sx(s,x,sau=False): n=len(s.a)//4; return float(np.interp(x,s.P[:n,0],s.a[:n])) if not sau else float(np.interp(x,s.P[-1:-n:-1,0],s.a[-1:-n:-1]))
    def gu(s,y,t):                                                   # miền kính: a tại điểm có tọa độ y (bên hông) ở độ cao t
        m=(s.u>.31)&(s.u<.72); Y=s.B[m,1]*(1-t)+s.U[m,1]*t; return float(np.interp(-y,-Y,s.u[m]))*s.KA
class Manh:
    """gom các mảnh vỏ thành một lưới, pháp tuyến lấy từ mặt cong nên phản chiếu mượt; tự nhân đôi sang nửa trái"""
    def __init__(s): s.v=[]; s.n=[]; s.f=[]; s.m=[]; s.mats=[]
    def add(s,S,dom,m,off=0,st=(.03,.03),doi=True,lat=False):
        if dom.is_empty: return
        ps=[dom] if dom.geom_type=='Polygon' else [g for g in dom.geoms if g.geom_type=='Polygon']
        from shapely.prepared import prep
        ID={}; A=[]; F=[]
        def vid(p):
            k=(round(p[0],5),round(p[1],5))
            if k not in ID: ID[k]=len(A); A.append(k)
            return ID[k]
        for D in ps:
            if D.area<1e-8: continue
            x0,y0,x1,y1=D.bounds; pd=prep(D); xs=np.arange(math.floor(x0/st[0]),math.ceil(x1/st[0])+1)*st[0]; ys=np.arange(math.floor(y0/st[1]),math.ceil(y1/st[1])+1)*st[1]
            for i in range(len(xs)-1):
                for j in range(len(ys)-1):
                    c=R_(xs[i],ys[j],xs[i+1],ys[j+1])
                    if pd.contains(c): F.append([vid(p) for p in((xs[i],ys[j]),(xs[i+1],ys[j]),(xs[i+1],ys[j+1]),(xs[i],ys[j+1]))]); continue
                    if not pd.intersects(c): continue
                    q=D.intersection(c)
                    for g in([q] if q.geom_type=='Polygon' else getattr(q,'geoms',[])):
                        if g.geom_type!='Polygon' or g.area<1e-9: continue
                        if g.interiors:
                            from shapely import constrained_delaunay_triangles as cdt; gs=list(cdt(g).geoms)
                        else: gs=[g]
                        for h in gs:
                            r=[vid(p) for p in list(h.exterior.coords)[:-1]]; r=[a for k,a in enumerate(r) if a!=r[k-1]]
                            if h.exterior.is_ccw is False: r=r[::-1]
                            if len(r)>2: F.append(r)
        A=np.array(A,float); e=.0015; p=S(A[:,0],A[:,1]); du=S(A[:,0]+e,A[:,1])-S(A[:,0]-e,A[:,1]); dv=S(A[:,0],A[:,1]+e)-S(A[:,0],A[:,1]-e); n=np.cross(du,dv); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
        out=np.array([0,0,1.]) if lat else np.stack([p[:,0],p[:,1]*.25,p[:,2]*0+.02],1); fl=np.sum((n*out).sum(-1))<0; n=-n if fl else n; F=[f[::-1] for f in F] if fl else F
        if hasattr(off,'__call__'): off=off(A[:,0],A[:,1])[:,None]
        s.raw(p+n*off,n,F,m)
        if doi: s.raw((p+n*off)*[-1,1,1],n*[-1,1,1],[f[::-1] for f in F],m)
    def raw(s,p,n,F,m):
        if m not in s.mats: s.mats.append(m)
        o=len(s.v); s.v+=p.tolist(); s.n+=n.tolist(); s.f+=[[a+o for a in f] for f in F]; s.m+=[s.mats.index(m)]*len(F)
    def dai(s,P,Q,m,doi=True,lat=(0,0,1)):
        """dải nối hai đường cong P,Q (n x 3)"""
        n=len(P); T=np.gradient(P,axis=0); N=np.cross(T,Q-P); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; F=[(i,i+1,n+i+1,n+i) for i in range(n-1)]
        if (N@np.array(lat)).sum()<0: N=-N; F=[f[::-1] for f in F]
        V=np.r_[P,Q]; N=np.r_[N,N]; s.raw(V,N,F,m)
        if doi: s.raw(V*[-1,1,1],N*[-1,1,1],[f[::-1] for f in F],m)
    def mesh(s,name):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); [me.materials.append(m) for m in s.mats]; me.polygons.foreach_set('material_index',s.m); me.update(); me.shade_smooth(); me.normals_split_custom_set_from_vertices(s.n); return me
def bo(g,r): return g.buffer(-r).buffer(2*r).buffer(-r)
def son(color,mot=False):
    """sơn xe: lớp màu + lớp bóng; mặt trong vỏ là ốp trần màu be (nhìn từ trong xe)"""
    k=('son',color,mot)
    if k in _M: return _M[k]
    m,nt,b=_new('son'); N=nt.nodes; L=nt.links; c=np.array(lin(color))*(.80 if min(lin(color))>.6 else 1); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.33; b.inputs['Metallic'].default_value=0 if min(lin(color))>.6 else .25; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.03
    if mot: _M[k]=m; return m
    g=N.new('ShaderNodeNewGeometry'); t=N.new('ShaderNodeBsdfPrincipled'); t.inputs['Base Color'].default_value=(*lin('#b9b6ae'),1); t.inputs['Roughness'].default_value=.95; t.inputs['Emission Color'].default_value=(*lin('#b9b6ae'),1); t.inputs['Emission Strength'].default_value=.22; x=N.new('ShaderNodeMixShader'); L.new(g.outputs['Backfacing'],x.inputs[0]); L.new(b.outputs[0],x.inputs[1]); L.new(t.outputs[0],x.inputs[2]); L.new(x.outputs[0],N['Material Output'].inputs[0]); _M[k]=m; return m
def kinh(c=(.80,.86,.86),ior=1.35):
    k=('kinh',c)
    if k in _M: return _M[k]
    m,nt,b=_new('kinh'); N=nt.nodes; L=nt.links; tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*c,1); gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.02; fr=N.new('ShaderNodeFresnel'); fr.inputs[0].default_value=ior; ge=N.new('ShaderNodeNewGeometry'); iv=N.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; fa=N.new('ShaderNodeMath'); fa.operation='MULTIPLY'; L.new(ge.outputs['Backfacing'],iv.inputs[1]); L.new(fr.outputs[0],fa.inputs[0]); L.new(iv.outputs[0],fa.inputs[1])
    x=N.new('ShaderNodeMixShader'); L.new(fa.outputs[0],x.inputs[0]); L.new(tr.outputs[0],x.inputs[1]); L.new(gl.outputs[0],x.inputs[2]); L.new(x.outputs[0],N['Material Output'].inputs[0]); _M[k]=m; return m
def vo_xe(kind,color,trong):
    """trả về (lưới vỏ, dict vùng đèn để làm đèn sáng, Vo)"""
    k=('vo',kind,color,trong)
    if k in _M: return _M[k]
    V=Vo(kind); M=Manh(); C=son(color); K=mat('#0d0e10',.55); KB=mat('#08090a',.22,coat=.5); CR=mat('#d5d8dc',.12,1); G=kinh() if trong else mat('#0b0f13',.04,coat=1); dz=V.dz; S,T=V.S,V.T; sa,sx=V.sa,V.sx; L=V.L
    zg=lambda z:z+dz*np.clip((z-.2)/.35,0,1)                          # cao độ thiết kế -> cao độ thật (xe gầm cao)
    al=np.linspace(0,L,500); zb=.225+dz*.5; full=Polygon([(a,zb) for a in al]+[(a,V.top(a)) for a in al[::-1]]); rb=.362 if kind=='sedan' else .385; wz=WZ*(1 if kind=='sedan' else 1.08)
    banh=unary_union([Point(sa(y),wz).buffer(rb,48) for y in WY]); banh=banh.union(unary_union([R_(sa(y)-rb,0,sa(y)+rb,wz-.05) for y in WY])) if 0 else banh
    PF=lambda P:Polygon([(sx(x) if y is None else sa(y),zg(z)) for x,y,z in P]); PR=lambda P:Polygon([(sx(x,True) if y is None else sa(y),zg(z)) for x,y,z in P])
    # ----- mũi xe: đèn pha ôm góc, lưới tản nhiệt, hốc gió dưới, đèn sương mù
    den=bo(Polygon([(sx(.475),zg(.612)),(sx(.52),zg(.578)),(sx(.70),zg(.583)),(sx(.80),zg(.602)),(sa(1.80),zg(.668)),(sa(1.735),zg(.722)),(sx(.79),zg(.704)),(sx(.62),zg(.664))]),.008)
    luoi=bo(Polygon([(-.5,zg(.535)),(sx(.36),zg(.535)),(sx(.452),zg(.600)),(sx(.44),zg(.628)),(-.5,zg(.640))]),.012).intersection(R_(0,0,L,3)); hoc=bo(Polygon([(-.5,zg(.275)),(sx(.44),zg(.275)),(sx(.50),zg(.36)),(sx(.42),zg(.415)),(-.5,zg(.415))]),.015).intersection(R_(0,0,L,3))
    mu=bo(Polygon([(sx(.60),zg(.30)),(sx(.74),zg(.31)),(sx(.80),zg(.40)),(sx(.70),zg(.43)),(sx(.60),zg(.36))]),.012)
    # ----- đuôi xe
    hau=bo(Polygon([(sx(.46,1),zg(.80)),(sx(.50,1),zg(.735)),(sx(.72,1),zg(.715)),(sa(-1.90),zg(.745)),(sa(-1.83),zg(.845)),(sx(.76,1),zg(.885)),(sx(.52,1),zg(.862))]),.012); bien=bo(R_(sx(.30,1),zg(.655),L+.5,zg(.775)),.012).intersection(R_(0,0,L,3)); can=bo(R_(sx(.56,1),zg(.24),L+.5,zg(.335)),.012).intersection(R_(0,0,L,3)); pq=bo(R_(sx(.80,1),zg(.40),sx(.64,1),zg(.43)),.008)
    lo=[den,luoi,hoc,mu,hau,bien,can,pq]
    # ----- khe cửa, khe cản
    top=lambda y:float(V.top(sa(y)))+.01; z=lambda q:zg(q); cu=V.k['cua']
    khe=[[(sa(.985),top(.985)),(sa(.975),z(.70)),(sa(.93),z(.45)),(sa(.905),z(.30)),(sa(.80),z(.285)),(sa(0),z(.285)),(sa(-.70),z(.285)),(sa(-.80),z(.31)),(sa(-.865),z(.47)),(sa(cu+.0),z(.64)),(sa(cu-.13),z(.78)),(sa(cu-.17),top(cu-.17))],[(sa(-.14),top(-.14)),(sa(-.13),z(.6)),(sa(-.13),z(.285))],[(sa(1.755),z(.665)),(sa(1.66),z(.60))],[(sa(-1.86),z(.74)),(sa(-1.68),z(.64))],[(sx(.62,1),top(-2.15)),(sx(.625,1),z(.87))],[(sx(.60,1),z(.72)),(sx(.58,1),z(.615)),(L,z(.612))]]
    ks=unary_union([LineString(q).buffer(.0028,cap_style=2,join_style=1) for q in khe]+[bo(R_(sa(-1.45),z(.74),sa(-1.60),z(.875)),.02).exterior.buffer(.0018)])
    nguong=R_(0,0,L,z(.262)).difference(unary_union([R_(0,0,sa(.95),3),R_(sa(-.9),0,L,3)]))
    vo=full.difference(unary_union([g.buffer(.004) for g in lo]+[banh,ks])); M.add(S,vo.difference(nguong),C,0,(.028,.022)); M.add(S,full.difference(banh).intersection(nguong),K,-.002,(.04,.03)); M.add(S,ks.intersection(full).buffer(.004).difference(banh),K,-.009,(.05,.05))
    for g in lo: 
        e=np.array(g.exterior.coords); 
        e=np.concatenate([np.linspace(p,q,max(2,int(np.hypot(*(q-p))/.02)+1))[:-1] for p,q in zip(e,e[1:])]+[e[-1:]]); keep=(e[:,0]>1e-3)&(e[:,0]<L-1e-3); a,b=e[:,0],e[:,1]; p=S(a,b); n=np.stack([np.interp(a,V.a,V.N[:,0]),np.interp(a,V.a,V.N[:,1]),a*0],1)
        i0=[i for i in range(len(e)-1) if keep[i] or keep[i+1]]; F=[(i,i+1,len(e)+i+1,len(e)+i) for i in i0]; W=np.r_[p+n*.001,p-n*.05]; NN=np.r_[n*0+[0,0,1.],n*0+[0,0,1.]]; M.raw(W,NN,F,K); M.raw(W*[-1,1,1],NN,F,K)
    # viền bánh + hốc bánh
    for y in WY:
        t=np.linspace(-.42,math.pi+.42,60); a=sa(y)+rb*np.cos(t); b=wz+rb*np.sin(t); p=S(a,b); n=np.stack([np.interp(a,V.a,V.N[:,0]),np.interp(a,V.a,V.N[:,1]),a*0],1); ok=b>zb-.02; p,n=p[ok],n[ok]; c0=np.array([0,y,wz]); rd=(p-c0)*[0,1,1]; rd/=np.linalg.norm(rd,axis=1,keepdims=True); q1=p-n*.004-rd*.012; q2=p-n*.03-rd*.010; M.dai(p,q1,C,lat=(.7,0,-.3)); M.dai(q1,q2,C,lat=(0,0,-1)); q3=q2*[0,1,1]+[.50,0,0]; M.dai(q2+rd*.02,q3+rd*.02,K,lat=(0,0,-1)); w=np.r_[[[.52,y,wz]],q3+rd*.02]; M.raw(w,w*0+[1.,0,0],[(0,i+1,i+2) for i in range(len(w)-2)],K); M.raw(w*[-1,1,1],w*0+[-1.,0,0],[(0,i+1,i+2) for i in range(len(w)-2)],K)
    # ----- ruột đèn pha
    st=(.02,.02); M.add(S,den.buffer(.004),mat('#1b1e22',.35,.4),-.045,st); M.add(S,den,kinh((.95,.97,1.0),1.5),.001,st)
    x0,y0,x1,y1=den.bounds; drl=LineString([(sx(.50),zg(.600)),(sx(.70),zg(.592)),(sx(.80),zg(.612)),(sa(1.82),zg(.668))]).buffer(.0065,cap_style=2).intersection(den.buffer(-.003)); M.add(S,drl,mat('#f2f7ff',.2,emit=1.6),-.012,(.02,.01)); M.add(S,LineString([(sx(.545),zg(.632)),(sx(.70),zg(.660)),(sx(.80),zg(.690))]).buffer(.004,cap_style=2).intersection(den.buffer(-.003)),CR,-.010,(.02,.01))
    nan=[R_(0,q-.0042,L,q+.0042).intersection(luoi) for q in np.linspace(zg(.552),zg(.624),4)]; M.add(S,luoi.buffer(.004),K,-.04,(.04,.03)); [M.add(S,q,KB,-.010+.0,(.03,.01)) for q in nan]; M.add(S,luoi.buffer(.0005).difference(luoi.buffer(-.0075)).intersection(R_(1e-6,0,L,3)),CR,.002,(.03,.02))
    M.add(S,hoc.buffer(.004),K,-.04,(.04,.03)); [M.add(S,R_(0,q-.004,L,q+.004).intersection(hoc),K,-.015,(.03,.01)) for q in np.linspace(zg(.30),zg(.39),4)]; M.add(S,mu.buffer(.004),K,-.03,(.04,.03))
    # ----- đèn hậu, cản sau
    M.add(S,hau.buffer(.004),mat('#3a0507',.4),-.035,st); M.add(S,hau,kinh((.62,.03,.035),1.5),.001,st); dv=[LineString([(sx(.50,1),zg(q)),(sx(.74,1),zg(q-.006)),(sa(-1.88),zg(q+.004))]).buffer(.008,cap_style=2).intersection(hau.buffer(-.008)) for q in(.765,.835)]; [M.add(S,q,mat('#b3161c',.3,emit=.35),-.012,(.02,.012)) for q in dv]; dx=LineString([(sx(.50,1),zg(.800)),(sx(.74,1),zg(.796)),(sa(-1.90),zg(.80))]).buffer(.013,cap_style=2).intersection(hau.buffer(-.008)); M.add(S,dx,mat('#e9c9b0',.3),.0015,(.02,.012))
    M.add(S,bien.buffer(.004),C,-.018,(.04,.03)); M.add(S,can.buffer(.004),K,-.02,(.04,.03)); M.add(S,pq,mat('#a3141a',.25,emit=.1),-.002,(.02,.02)); M.add(S,R_(sx(.40,1),zg(.783),L,zg(.797)),CR,.004,(.03,.01))
    # ----- nắp ca-pô, nắp cốp, vai xe
    eg=V._edge(V.a); fp=[(x,y) for x,y in V.B]; ngoai=Polygon([(0,eg[0,1])]+[(max(0,x),y) for x,y in eg[1:-1]]+[(0,eg[-1,1])]); trongk=Polygon([(-.01,V.B[0,1])]+fp+[(-.01,V.B[-1,1])]); hcap=[LineString([(.0,eg[0,1]-.035)]+[(x-.0,y-.035) for x,y in eg[4:len(eg)] if y>1.95 and x<.70]+[(.735,1.75),(.745,1.3),(.735,1.06)]).buffer(.0028,cap_style=2)]
    if kind=='sedan': hcap.append(LineString([(.66,-1.60),(.665,-1.8),(.64,eg[-1,1]-.0)]).buffer(.0028,cap_style=2))
    hc=unary_union(hcap); ntr=ngoai.difference(trongk); M.add(T,ntr.difference(hc),C,0,(.035,.035),lat=True); M.add(T,hc.buffer(.004).intersection(ntr),K,-.009,(.05,.05),lat=True)
    # ----- khoang kính: kính chắn gió, kính cửa, kính sau, trụ, mái
    KA,KB_=V.KA,V.KB; gd=V.G; te=.925; GA=R_(0,0,KA,te*KB_); f=lambda u,t:(u*KA,t*KB_)
    chan=bo(Polygon([f(-.1,.035),f(.255,.035),f(.272,.12),f(.268,.93),f(-.1,.93)]),.03).intersection(R_(0,0,KA,1)); sau=bo(Polygon([f(1.1,.05),f(.775,.05),f(.765,.12),f(.772,.92),f(1.1,.92)]),.03).intersection(R_(0,0,KA,1))
    b0,b1,t0,t1=-.10,-.185,.055,.90; uc=.683; w1=bo(Polygon([(.345*KA,t0*KB_),(V.gu(b0,t0),t0*KB_),(V.gu(b0,t1),t1*KB_),(.345*KA,t1*KB_)]),.018); w2=bo(Polygon([(V.gu(b1,t0),t0*KB_),(V.gu(cu-.08,t0) if kind=='sedan' else V.gu(cu-.02,t0),t0*KB_),(V.gu(-.70 if kind=='sedan' else cu+.0,t1),t1*KB_),(V.gu(b1,t1),t1*KB_)]),.018); w3=bo(Polygon([(V.gu(cu-.13,t0),t0*KB_),(uc*KA-.03,.10*KB_),(V.gu(-.775,.80),.80*KB_)]) if kind=='sedan' else Polygon([(V.gu(cu-.09,t0),t0*KB_),(uc*KA,t0*KB_),(uc*KA-.05,t1*KB_),(V.gu(cu-.06,t1),t1*KB_)]),.012)
    wall=unary_union([w1,w2,w3]); vd=unary_union([w1,w2]).convex_hull.union(unary_union([w2,w3]).convex_hull).buffer(.012); kin=unary_union([chan,sau,wall]); den2=unary_union([chan.buffer(.012),sau.buffer(.012),vd]).intersection(GA); kc=[[f(.313,.0),f(.318,.5),f(.322,te)]]
    M.add(gd,GA.difference(den2),C,0,(.05,.04)); M.add(gd,den2.difference(kin),KB,-.002,(.05,.04)); M.add(gd,chan.difference(chan.buffer(-.028)).intersection(R_(0,0,KA,1)),mat('#0a0b0c',.15),-.005,(.05,.04)); M.add(gd,unary_union([chan,sau]).buffer(.0),G,-.004,(.05,.04)); M.add(gd,wall,G,-.004,(.05,.04)); M.add(gd,R_(.335*KA,-.004,uc*KA,.010),CR,.004,(.05,.01))
    a=np.linspace(0,KA,420); p0=gd(a,a*0+te*KB_); tg=p0-gd(a,a*0+(te-.05)*KB_); tg/=np.linalg.norm(tg,axis=1,keepdims=True); Uq=np.stack([np.interp(a/KA,V.u,V.U[:,i]) for i in(0,1)],1); Tn=np.gradient(V.U,axis=0); Tn=np.stack([np.interp(a/KA,V.u,Tn[:,i]) for i in(0,1)],1); Tn/=np.linalg.norm(Tn,axis=1,keepdims=True)+1e-9; No=np.stack([-Tn[:,1],Tn[:,0]],1); r2=.055; Ui=Uq-No*r2; Ui[:,0]=np.maximum(0,Ui[:,0]); p1=V.Rf(Ui[:,0],Ui[:,1]); q=V.Rf(Ui[:,0]-No[:,0]*.01,Ui[:,1]-No[:,1]*.01)-p1; q/=np.linalg.norm(q,axis=1,keepdims=True)+1e-9; l=np.linalg.norm(p1-p0,axis=1,keepdims=True)*1.15
    ne=9; E_=[]; 
    for e in np.linspace(0,1,ne): E_.append((2*e**3-3*e*e+1)*p0+(e**3-2*e*e+e)*l*tg+(-2*e**3+3*e*e)*p1+(e**3-e*e)*l*q)
    E_=np.array(E_); du=np.gradient(E_,axis=1); dv_=np.gradient(E_,axis=0); N=np.cross(du,dv_); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-12; N*=np.sign(N[...,2].sum()); na=len(a); F=[(i*na+j,i*na+j+1,(i+1)*na+j+1,(i+1)*na+j) for i in range(ne-1) for j in range(na-1)]
    c0=np.cross(E_[0,201]-E_[0,200],E_[1,200]-E_[0,200]); F=F if c0@N[0,200]>0 else [f_[::-1] for f_ in F]; X=E_.reshape(-1,3); Nn=N.reshape(-1,3); M.raw(X,Nn,F,C); M.raw(X*[-1,1,1],Nn*[-1,1,1],[f_[::-1] for f_ in F],C)
    M.add(V.Rf,Polygon([(0,Ui[0,1])]+[(x,y) for x,y in Ui[1:-1] if x>0]+[(0,Ui[-1,1])]).buffer(0),C,0,(.05,.05),lat=True)
    # gầm
    g=Polygon([(-.01,V.P[0,1]*.985)]+[(x-.03,y*.985) for x,y in V.P[20:-20:20]]+[(-.01,V.P[-1,1]*.985)]).buffer(0).difference(unary_union([R_(.52,y-rb,2,y+rb) for y in WY])).intersection(R_(0,-3,2,3)); M.add(lambda a,b:np.stack([a,b,a*0+zb+.004],-1),g,K,0,(.2,.2),lat=True)
    # các đèn sáng: vùng để làm lưới phát sáng
    xn=LineString([(sx(.715),zg(.592)),(sx(.80),zg(.612)),(sa(1.82),zg(.668))]).buffer(.012,cap_style=2).intersection(den.buffer(-.003)); L_={'brake':(unary_union(dv+[pq]),'#ff2a1c',7),'xn_t':(xn,'#ff9a14',10),'xn_s':(dx,'#ff9a14',9)}
    _M[k]=(M.mesh('vo'),L_,V); return _M[k]
def _wheel():
    """bánh xe: lốp có gai và hông cong, la-zăng 5 chấu kép, đĩa phanh"""
    if '_wheel' in _M: return _M['_wheel']
    B=Build(); T=mat('#1a1b1d',.82); A=mat('#c3c7cc',.25,.95); D=mat('#1d1f22',.5,.5); DK=mat('#8b8f94',.35,.9); n=56; W=.098; A_=np.linspace(0,2*math.pi,n,endpoint=False)
    ring=lambda pr,m,s=1,cap=False:B.rings([[Vector((s*x,r*math.cos(a),r*math.sin(a))) for a in A_] for x,r in pr],m,cap=cap)
    ring([(-W+.012,.208),(-W-.004,.225),(-W-.007,.26),(-W,.292),(-W+.014,.312),(-W+.030,.319),(-.034,.320),(-.033,.313),(-.027,.313),(-.026,.3205),(-.004,.3205),(-.003,.313),(.003,.313),(.004,.3205),(.026,.3205),(.027,.313),(.033,.313),(.034,.320),(W-.030,.319),(W-.014,.312),(W,.292),(W+.007,.26),(W+.004,.225),(W-.012,.208)],T)
    for s in(-1,1):
        ring([(W-.012,.212),(W-.002,.211),(W-.001,.205),(W-.012,.198),(W-.05,.190),(.0,.186)],A,s); B.cyl((s*.02,0,0),(s*.035,0,0),.135,DK,40); B.cyl((s*.0,0,0),(s*.02,0,0),.188,D,40); B.cyl((s*.05,0,0),(s*(W-.018),0,0),.032,A,24,.027); B.cyl((s*(W-.018),0,0),(s*(W-.014),0,0),.024,D,24); [B.cyl((s*.05,.045*math.cos(a),.045*math.sin(a)),(s*(W-.028),.045*math.cos(a),.045*math.sin(a)),.0065,D,8) for a in np.arange(5)*2*math.pi/5+.63]
        for k in range(5):
            a=k*2*math.pi/5
            for q in(-1,1):
                P=[]
                for r,x,w,h,da in((.022,W-.030,.026,.03,.10),(.075,W-.024,.019,.026,.17),(.14,W-.018,.015,.022,.155),(.202,W-.008,.017,.022,.145)):
                    b=a+q*da; u=np.array([0,math.cos(b),math.sin(b)]); v=np.array([0,-math.sin(b),math.cos(b)]); P.append([Vector((s*(x+dx),*(u*r+v*w*e)[1:])) for dx,e in((-h,-1),(-.003,-1),(0,-.7),(0,.7),(-.003,1),(-h,1))])
                B.rings(P if s>0 else [p[::-1] for p in P],A)
    _M['_wheel']=B.mesh('wheel',32); return _M['_wheel']
class Car:
    def __init__(s,color='#e8eaec',kind='sedan',plate='30A-000.00',roof=None,taxi=None,tap_lai=False,sat_hach=None,trong=False):
        s.root=empty(); s.kind=kind; s.body=empty(); s.body.parent=s.root; vo,LP,V=vo_xe(kind,color,trong); obj(vo,parent=s.body); s.V=V; key=('chitiet',color,kind,plate,roof,taxi,tap_lai,sat_hach,trong)
        if key not in _M: _M[key]=s._phu(V,color,kind,plate,roof,taxi,tap_lai,sat_hach,trong)
        obj(_M[key],parent=s.body); s.w=[]; k=1.08 if kind=='suv' else 1; s.lamps={}; s.hide=False
        for x in(-1,1):
            for y in WY: p=empty(); p.parent=s.root; p.location=(x*.775,y,.32*k); s.w.append((p,obj(_wheel(),parent=p,scale=k),y>0))
        for nm in('brake','left','right'):
            kk=('densang',kind,nm)
            if kk not in _M:
                M=Manh()
                for vung,c,e in([LP['brake']] if nm=='brake' else [LP['xn_t'],LP['xn_s']]): M.add(V.S,vung,mat(c,.3,emit=e),.003,(.02,.012))
                if nm!='brake':                                       # chỉ giữ một bên
                    sg=1 if nm=='right' else -1; keep=[i for i,f in enumerate(M.f) if M.v[f[0]][0]*sg>0]; M.f=[M.f[i] for i in keep]; M.m=[M.m[i] for i in keep]
                _M[kk]=M.mesh(nm)
            s.lamps[nm]=obj(_M[kk],parent=s.body); s.lamps[nm].hide_render=True
        if sat_hach:
            for nm,x,c in(('noc_xanh',-.2,'#19c95a'),('noc_vang',0,'#ffb21a'),('noc_do',.2,'#ff2a22')):
                z=1.66
                for on in(0,1):
                    kk=('den_noc',nm,on)
                    if kk not in _M: B=Build(); r=.045+.004*on; m=mat(c,.25,emit=5) if on else mat(c,.25,coat=.5); B.cyl((x,-.25,z),(x,-.25,z+.05),r,m,24); B.ball((x,-.25,z+.05),r,m,(1,1,.8),24,8,0,90); _M[kk]=B.mesh('den')
                    o=obj(_M[kk],parent=s.body)
                    if on: s.lamps[nm]=o; o.hide_render=True
    def _phu(s,V,color,kind,plate,roof,taxi,tap_lai,sat_hach,trong):
        """biển số, tay nắm cửa, gương, gạt mưa, ăng-ten, biển tập lái / sát hạch"""
        suv=kind=='suv'; H=1.69 if suv else 1.462; E=Build(); C=son(color,True); DK=mat('#141618',.35); CR=mat('#d5d8dc',.12,1); dz=V.dz; zg=lambda z:z+dz*min(1,max(0,(z-.2)/.35)); u=dz
        # biển số nền trắng chữ đen
        pp=f'{TEX}/bienso_{plate}.png'; im=Image.new('RGB',(1040,220),'#fafafa'); d=ImageDraw.Draw(im); d.rounded_rectangle([8,8,1031,211],22,outline='#111',width=9); f=FONT(150,'Bold'); d.text((520,104),plate,font=f,fill='#141414',anchor='mm'); im.save(pp); IM=image_mat(pp,.4)
        y1=V.k['yf']; y0=V.k['yr']; w,h=.47,.105
        for y,z,q in((y1+.012,zg(.475),1),(y0+.012,zg(.716),-1)):
            E.box((0,y-q*.008,z),(w+.012,.016,h+.012),mat('#26282b',.5)); E.quad([(q*w/2,y+q*.0015,z-h/2),(-q*w/2,y+q*.0015,z-h/2),(-q*w/2,y+q*.0015,z+h/2),(q*w/2,y+q*.0015,z+h/2)],IM)
        E.cyl((0,y1-.012,zg(.590)),(0,y1+.012,zg(.590)),.034,CR,32); E.cyl((0,y1+.0125,zg(.590)),(0,y1+.013,zg(.590)),.026,DK,32)
        for x in(-1,1):                                               # bi cầu đèn pha
            for px,r in((.60,.027),(.70,.024)): a=V.sx(px); p=V.S(np.array([a]),np.array([zg(.632 if px<.65 else .642)]))[0]; n=np.array([np.interp(a,V.a,V.N[:,0]),np.interp(a,V.a,V.N[:,1]),0]); c=p-n*.03; c[0]*=x; nn=Vector((x*n[0]*.4,n[1],0)).normalized(); E.cyl(Vector(c)-nn*.02,Vector(c)+nn*.012,r+.005,CR,28); E.ball(Vector(c)+nn*.010,r,mat('#dfe9f5',.03,emit=.25,coat=1),(1,.5,1),24,12)
            for y in(.02,-.96):                                       # tay nắm cửa
                a=np.array([V.sa(y+q) for q in(.095,.06,0,-.06,-.095)]); p=V.S(a,a*0+zg(.80)); hh=[.004,.026,.031,.026,.004]; R=[]
                for (px,py,pz),o in zip(p,hh): R.append([Vector((x*(px+o+.009*math.cos(t)),py,pz+.0125*math.sin(t))) for t in np.linspace(0,2*math.pi,14,endpoint=False)])
                E.rings(R,C)
            Q=Euler((math.radians(-4),0,math.radians(-x*14))).to_matrix(); o=Vector((x*.99,.80,1.02+u)); se=lambda y,k,h=1:[o+Q@Vector((.104*k*math.copysign(abs(math.cos(a))**.6,math.cos(a)),y,.066*k*h*math.copysign(abs(math.sin(a))**.68,math.sin(a)))) for a in np.linspace(0,2*math.pi,40,endpoint=False)]
            E.rings([se(0,1),se(.02,1.03),se(.045,1.02),se(.07,.95),se(.09,.82),se(.105,.62),se(.113,.38),se(.116,.08)],C); E.rings([se(-.001,1.0),se(-.007,.97),se(-.007,.90),se(-.002,.88)],DK); E.rings([se(-.004,.89),se(-.0045,.02)],mat('#c3d0da',.03,1))
            E.rings([[Vector((x*xx,yy+ly*math.cos(t),zz+u+lz*math.sin(t))) for t in np.linspace(0,2*math.pi,14,endpoint=False)] for xx,yy,zz,ly,lz in((.74,.87,.962,.045,.016),(.80,.86,.972,.04,.015),(.88,.845,.985,.036,.016),(.93,.84,.995,.034,.02))],DK)
        # gạt mưa, ăng-ten vây cá
        for x0,x1,yy in((-.52,-.02,1.17),(.02,.50,1.17)):
            P=[Vector((x0+(x1-x0)*t,yy+.035-.10*t+.0*t,0)) for t in np.linspace(0,1,8)]; P=[Vector((p.x,p.y,float(V.h(p.x,p.y))+.022+.045*t)) for p,t in zip(P,np.linspace(0,1,8))]; [E.cyl(a,b,.0065,DK,8) for a,b in zip(P,P[1:])]
        z=float(V.R(0,-.66 if not suv else -1.5)); yb=-.66 if not suv else -1.5; E.rings([[Vector((w_*math.cos(t),yb+dy+l_*math.sin(t),z+zz)) for t in np.linspace(0,2*math.pi,20,endpoint=False)] for zz,w_,l_,dy in((-.01,.032,.085,0),(.012,.026,.072,-.004),(.035,.012,.042,-.022),(.055,.004,.016,-.04))],C)
        if suv: [E.rings([[Vector((x*.515+.014*math.cos(t),y,float(V.R(.515,y))+o+.012*math.sin(t))) for t in np.linspace(0,2*math.pi,10,endpoint=False)] for y,o in((.12,.0),(.02,.035),(-.5,.035),(-1.35,.035),(-1.48,.0))],mat('#b9bdc2',.3,.9)) for x in(-1,1)]
        if roof or taxi:
            t=(roof or (taxi,))[0]; nen=roof[1] if roof and len(roof)==2 else '#f4c400'; ch='#c8102e' if roof and len(roof)==2 else '#111111'; im=Image.new('RGB',(620,200),nen); d=ImageDraw.Draw(im); d.text((310,98),t,font=FONT(104,'Black'),fill=ch,anchor='mm'); pp=f'{TEX}/roof_{abs(hash((t,nen)))%10**6}.png'; im.save(pp); IM=image_mat(pp,.4); y=-.2; z=H+.02; E.box((0,y,z+.115),(.66,.13,.23),mat('#ffffff',.4)); [E.quad([(-q*.31,y-q*.067,z+.015),(q*.31,y-q*.067,z+.015),(q*.31,y-q*.067,z+.215),(-q*.31,y-q*.067,z+.215)],IM) for q in(1,-1)]
        if tap_lai:                                                  # 2 biển TẬP LÁI theo Phụ lục I NĐ 94/2026: trước 350x150, sau 450x200 mm, xanh lam chữ trắng, viền trắng 5 mm, bo góc 10 mm, lắp bên trái
            for nm,x,y,z,w,h,ch,q in(('truoc',-.47,2.215,zg(.445),.35,.15,80,1),('sau',-.50,-2.215,zg(.49),.45,.2,100,-1)):
                W,H2=int(w*2000),int(h*2000); im=Image.new('RGB',(W,H2),'#ffffff'); d=ImageDraw.Draw(im); d.rounded_rectangle([10,10,W-11,H2-11],20,fill='#0b52a8')
                f=FONT(400,'Bold'); l,t_,r_,b_=f.getbbox('TẬP LÁI'); cap=f.getbbox('P'); k=ch*2/(cap[3]-cap[1]); tx=Image.new('L',(r_-l,b_-t_)); ImageDraw.Draw(tx).text((-l,-t_),'TẬP LÁI',font=f,fill=255); tx=tx.resize((int(W*.87),int((b_-t_)*k)),Image.LANCZOS); im.paste('#ffffff',((W-tx.width)//2,(H2-tx.height)//2),tx)
                pp=f'{TEX}/taplai_{nm}.png'; im.save(pp); IM=image_mat(pp,.4); E.box((x,y-q*.05,z),(w,.1,h),mat('#d9dde2',.4)); E.quad([(x-q*-w/2,y+q*.003,z-h/2),(x+q*-w/2,y+q*.003,z-h/2),(x+q*-w/2,y+q*.003,z+h/2),(x-q*-w/2,y+q*.003,z+h/2)],IM)
        if sat_hach:                                                 # 2 biển SÁT HẠCH theo Phụ lục XIII NĐ 94/2026 (hạng B: 10x25 cm; trước: thanh cản bên trái; sau: giữa thành xe, không trùng biển số), số xe + đèn 3 màu trên nóc (QCVN 40:2024 mục 2.3.4.2.7)
            pp=f'{TEX}/sathach.png'; im=Image.new('RGB',(750,300),'#0b52a8'); d=ImageDraw.Draw(im); d.text((375,146),'SÁT HẠCH',font=FONT(138,'Bold'),fill='#fff',anchor='mm'); im.save(pp); IM=image_mat(pp,.4)
            for x,y,z,q in((-.45,2.205,zg(.47),1),(0,-2.205,zg(.866),-1)):
                w,h=.25,.10; E.box((x,y-q*.03,z),(w+.01,.06,h+.01),mat('#d9dde2',.4)); E.quad([(x-q*-w/2,y+q*.003,z-h/2),(x+q*-w/2,y+q*.003,z-h/2),(x+q*-w/2,y+q*.003,z+h/2),(x-q*-w/2,y+q*.003,z+h/2)],IM)
            pp=f'{TEX}/so{sat_hach}.png'; im=Image.new('RGB',(560,200),'#ffffff'); d=ImageDraw.Draw(im); d.text((280,96),f'XE SỐ {sat_hach}',font=FONT(108,'Black'),fill='#0b3f8a',anchor='mm'); im.save(pp); IM=image_mat(pp,.4)
            y=-.25; z=H+.015; E.box((0,y,z+.09),(.62,.14,.18),mat('#ffffff',.4)); [E.quad([(-q*.28,y-q*.072,z+.01),(q*.28,y-q*.072,z+.01),(q*.28,y-q*.072,z+.17),(-q*.28,y-q*.072,z+.17)],IM) for q in(1,-1)]; [E.box((x*.24,y,z),(.05,.10,.03),DK) for x in(-1,1)]
        return E.mesh('chitiet',40)
    def pose(s,c,a,d=0,steer=0,pitch=0,doc=0,**lamps):
        s.root.location=(c[0],c[1],c[2] if len(c)>2 else 0); s.root.rotation_euler=(doc,0,a); s.body.rotation_euler=(pitch,0,0)
        for p,w,f in s.w: p.rotation_euler=(0,0,steer if f else 0); w.rotation_euler=(-d/.32,0,0)
        for k,o in s.lamps.items(): o.hide_render=not lamps.get(k,False)
