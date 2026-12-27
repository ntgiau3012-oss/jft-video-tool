"""Dựng phố: lòng đường, vỉa hè tự bo góc, vạch kẻ đúng quy chuẩn, nhà, cây, cột điện; và lớp Mover cho xe/người chạy theo mốc thời gian."""
from lib3d import *
from shapely.geometry import box as R_,Point,Polygon,LineString
from shapely.ops import unary_union
from shapely import affinity
from mathutils.geometry import tessellate_polygon
W_='#f1f2f0'; Y_='#f0b41c'
def polys(g): return [g] if g.geom_type=='Polygon' else [p for p in getattr(g,'geoms',[]) if p.geom_type=='Polygon']
def flat(g,m,z,h=0,name='flat'):
    """tấm phẳng (hoặc khối cao h) theo hình bất kỳ của shapely"""
    B=Build()
    for p in polys(g):
        rs=[list(r.coords)[:-1] for r in [p.exterior,*p.interiors]]; V=[c for r in rs for c in r]; T=tessellate_polygon([[Vector((x,y,0)) for x,y in r] for r in rs])
        F=[]
        for a,b,c in T: ar=(V[b][0]-V[a][0])*(V[c][1]-V[a][1])-(V[c][0]-V[a][0])*(V[b][1]-V[a][1]); F.append((a,b,c) if ar>0 else (a,c,b))
        B.add([(x,y,z+h) for x,y in V],F,m)
        if h:
            for r in rs:
                n=len(r); B.add([(x,y,z) for x,y in r]+[(x,y,z+h) for x,y in r],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
    return obj(B.mesh(name,30))
class Street:
    def __init__(s,half=7,walk=4,y0=-60,y1=420): s.half=half; s.walk=walk; s.y0,s.y1=y0,y1; s.roads=[R_(-half,y0,half,y1)]; s.side=[]; s.rounds=[]; s.w=[]; s.y=[]; s.keep=[]; s.cut=[]
    def side_road(s,y,side,w=7,L=70): """side: 1 phải, -1 trái, 0 cả hai"""; s.side.append((y,side,w,L)); s.roads.append(R_(-L if side<=0 else 0,y-w/2,L if side>=0 else 0,y+w/2)); s.cut.append((y-w/2-3.2,y+w/2+3.2))
    def roundabout(s,y,ri=7,ro=17): s.rounds.append((y,ri,ro)); s.roads.append(Point(0,y).buffer(ro,48)); s.cut.append((y-ro-.5,y+ro+.5))
    def bay(s,x0,x1,y0,y1): s.roads.append(R_(x0,y0,x1,y1))
    def rect(s,x0,y0,x1,y1,c=W_): (s.w if c==W_ else s.y).append(R_(min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1)))
    def dash(s,x,y0,y1,on=2,off=4,w=.12,c=W_):
        y=y0
        while y<y1:
            if not any(a<y+on and y<b for a,b in s.cut): s.rect(x-w/2,y,x+w/2,min(y+on,y1),c)
            y+=on+off
    def solid(s,x,y0,y1,w=.12,c=W_):
        a=y0
        for p,q in sorted(s.cut)+[(y1,y1)]:
            if p>a and a<y1: s.rect(x-w/2,a,x+w/2,min(p,y1),c)
            a=max(a,q)
    def zebra(s,y,w=4,x0=None,x1=None):
        x0=-s.half+.5 if x0 is None else x0; x1=s.half-.5 if x1 is None else x1
        for x in np.arange(x0,x1-.4,1.0): s.rect(x,y-w/2,x+.5,y+w/2)
    def zebra_side(s,x,y,w=7):
        for q in np.arange(y-w/2+.3,y+w/2-.4,1.0): s.rect(x-1.5,q,x+1.5,q+.5)
    def arrow(s,x,y,a=0,k=1,kind='up'):
        P=[(-.08,-2.2),(.08,-2.2),(.08,.4),(.32,.4),(0,2.2),(-.32,.4),(-.08,.4)]; s.w.append(affinity.translate(affinity.rotate(affinity.scale(Polygon(P),k*1.4,k,origin=(0,0)),math.degrees(a),origin=(0,0)),x,y))
    def build(s,seed=1,nohouse=(),notree=()):
        U=unary_union(s.roads); U=U.buffer(3).buffer(-3); s.U=U; land=R_(-150,s.y0-60,150,s.y1+80)
        g=Build(); g.box((0,180,-.52),(400,640,1),asphalt()); obj(g.mesh('ground'))
        flat(land.difference(U.buffer(s.walk)),noisy('land','#a7a59c','#b9b6ab',.4,.95,.1),0,.13,'land')
        flat(U.buffer(s.walk).difference(U.buffer(.22)),noisy('walk','#b8aca0','#cbbfb2',.7,.9,.15,brick=(.4,.4)),0,.15,'walk'); flat(U.buffer(.22).difference(U),noisy('curb','#c9cac8','#dddedb',2,.85,.1),0,.16,'curb')
        flat(unary_union(s.w),paint(W_),-.016); 
        if s.y: flat(unary_union(s.y),paint(Y_),-.015)
        for y,ri,ro in s.rounds:
            flat(Point(0,y).buffer(ri,48).difference(Point(0,y).buffer(ri-.35,48)),mat('#e8e8e4',.7),0,.28); flat(Point(0,y).buffer(ri-.35,48),noisy('grass','#4d8a36','#74ad4b',2.5,.95,.4),0,.24)
            r=np.random.default_rng(4); B=Build(); bush=[noisy('b'+c,c,d,5,.85,0) for c,d in(('#d8412f','#f0705a'),('#f2c230','#ffdf6a'),('#3f7a34','#6aa84a'))]
            for k,(q,m) in enumerate(((ri-1.2,bush[0]),(ri-2.2,bush[1]),(ri-3.4,bush[2]))):
                for a in np.arange(0,2*math.pi,.62/q): B.ball((q*math.cos(a),y+q*math.sin(a),.3+.08*k),.34+.06*k,m,(1,1,.9+.25*r.random()),8,6)
            obj(B.mesh('bush')); obj(tree(9),(0,y,.2),scale=1.15)
        R=random.Random(seed); occ=[U.buffer(s.walk-.05)]+[R_(*q) for q in nohouse]; seeds=list(range(1,27))
        last=[]
        def put(x,y,a):
            """thử đặt nhà có tâm mặt tiền tại (x,y), quay góc a"""
            sd=R.choice([q for q in seeds if q%len(SHOP) not in last[-4:]]); me,w=house(sd); f=affinity.translate(affinity.rotate(R_(-w/2+.02,.02,w/2-.02,12),math.degrees(a),origin=(0,0)),x,y)
            if any(f.intersects(o) for o in occ): return 0
            occ.append(f); last.append(sd%len(SHOP)); obj(me,(x,y,.13),a); return w
        def row(p,d,L,a):
            q=0
            while q<L:
                w=0
                for _ in range(4):
                    ww=house(R.choice(seeds))[1]
                    for off in(0,2.65):
                        n=Vector((-math.sin(a),math.cos(a))); w=put(p[0]+d[0]*(q+ww/2)+n.x*off,p[1]+d[1]*(q+ww/2)+n.y*off,a)
                        if w: break
                    if w: break
                q+=w+.02 if w else .6
        e=s.half+s.walk; row((e,s.y0),(0,1),s.y1-s.y0,-math.pi/2); row((-e,s.y0),(0,1),s.y1-s.y0,math.pi/2)
        for y,sd,w,L in s.side:
            for q in((1,-1) if sd==0 else (sd,)): row((q*(e+12),y+w/2+s.walk),(q,0),L-26,0); row((q*(e+12),y-w/2-s.walk),(q,0),L-26,math.pi)
        P=[]
        for sx in(-1,1):
            y=s.y0+6
            while y<s.y1-5:
                x=sx*(s.half+1.25)
                if not any(abs(y-q[1])<q[2] and q[0]*sx>=0 for q in notree) and U.buffer(.5).intersection(Point(x,y)).is_empty and U.buffer(2.2).contains(Point(x,y)): obj(tree(R.randrange(1,5)),(x,y,.12),R.random()*6.3,R.uniform(.9,1.12)); T=Build(); T.box((x,y,.155),(1.2,1.2,.02),mat('#5b4a3a',.95)); obj(T.mesh('soil'))
                y+=R.uniform(10,13)
        ys=[y for y in np.arange(s.y0,s.y1,31) if U.buffer(.4).intersection(Point(-s.half-2.6,y)).is_empty]; [obj(pole(),(-s.half-2.6,y,.13)) for y in ys]; wires([(-s.half-2.6,y) for y in ys])
class Mover:
    """keys: [(giây, quãng đường)], xe chạy dọc path; ngoài khoảng thời gian thì ẩn"""
    def __init__(s,o,pts,keys,r=5,hold=True): s.o=o; s.path=Path(pts,r) if not isinstance(pts,Path) else pts; s.d=pchip([k[0] for k in keys],[k[1] for k in keys]); s.t0,s.t1=keys[0][0],keys[-1][0]; s.hold=hold; s.parts=[]; s.vis=None; s.lamp=lambda t:{}
    def kids(s,o): return [o]+[x for c in o.children for x in s.kids(c)]
    def show(s,v):
        if v!=s.vis:
            s.vis=v
            for x in s.kids(s.o.root):
                if x.type=='MESH': x.hide_render=not v
    def update(s,t):
        v=s.hold or s.t0<=t<=s.t1; s.show(v)
        if not v: return
        d=s.d(t); vel=(s.d(t+.05)-s.d(t-.05))/.1; acc=(s.d(t+.12)-2*d+s.d(t-.12))/.0144
        if isinstance(s.o,Person):
            p=s.path.at(d); q=s.path.at(min(d+.3,s.path.len))-s.path.at(max(0,d-.3)); s.o.pose((p[0],p[1],s.z(p) if hasattr(s,'z') else 0),math.atan2(-q[0],q[1]),d,min(1,vel/.8))
        elif isinstance(s.o,Bike): c,a,st=s.path.pose(d,1.25); s.o.pose(c,a,d,max(-.35,min(.35,-st*vel*.12)))
        else:
            c,a,st=s.path.pose(d); L=s.lamp(t)
            if 'brake' not in L: L['brake']=acc<-1.2 or vel<.15
            s.o.pose(c,a,d,st,max(-.018,min(.02,acc*.003)),**L)
class Chevrons:
    """dải mũi tên trên mặt đường hiện dần để chỉ hướng đi; màu đỏ = sai, xanh = đúng"""
    def __init__(s,pts,c,t0,t1,out,step=1.5,r=4,k=1.0):
        p=Path(pts,r); m=mat(c,.5,emit=1.1); s.o=[]; s.t=(t0,t1,out)
        for d in np.arange(.8,p.len-.4,step):
            a,b=p.at(d-.25),p.at(d+.25); g=math.atan2(-(b-a)[0],(b-a)[1]); B=Build(); w,h,e=.75*k,.55*k,.42*k; B.add([(x,y,0) for x,y in((-w,-h),(0,0),(0,e+.1),(-w,-h+e+.1),(w,-h),(w,-h+e+.1))],[(0,1,2,3),(1,4,5,2)],m); c_=p.at(d); q=obj(B.mesh('chev',0),(c_[0],c_[1],.03),g); q.hide_render=True; s.o.append(q)
    def update(s,t):
        a,b,o=s.t; n=len(s.o)
        for i,q in enumerate(s.o): h=not(a+(b-a)*i/n<=t<o); q.hide_render=h if q.hide_render!=h else q.hide_render
class Camera:
    """keys: (giây, vị trí, điểm nhìn, góc mở). Vị trí/điểm nhìn có thể là hàm của t để bám theo xe. Nội suy mượt qua mọi mốc"""
    def __init__(s,keys): s.k=keys; s.T=[k[0] for k in keys]
    def at(s,t):
        ev=lambda v:np.array(v(t) if callable(v) else v,float); A=[ev(k[1]) for k in s.k]; B=[ev(k[2]) for k in s.k]; f=[k[3] for k in s.k]; g=lambda L:pchip(s.T,L)(t)
        return [g([a[i] for a in A]) for i in range(3)],[g([b[i] for b in B]) for i in range(3)],g(f)
