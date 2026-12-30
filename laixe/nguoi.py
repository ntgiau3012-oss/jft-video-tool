"""Người đúng giải phẫu (dữ liệu MakeHuman CC0 trong nguoi/): khung xương 50 khớp, da và quần áo uốn theo khớp.
N=Nguoi('nam',ao='#5d87b8',quan='#2f3a4f'); N.dat(gốc xương chậu); N.G[...] là góc quay tuyệt đối từng xương; N.chi(...) duỗi/gập tay chân tới đích; N.ve() cập nhật lưới."""
from lib3d import *
from lib3d import _M,_new
D_NG=HERE+'/nguoi'; _X=json.load(open(D_NG+'/_xuong.json')) if 'json' in globals() else __import__('json').load(open(D_NG+'/_xuong.json')); TEN=_X['ten']; CHA=_X['cha']; IX={n:i for i,n in enumerate(TEN)}
V3=lambda *a:np.array(a,float); un=lambda v:np.asarray(v,float)/max(1e-9,np.linalg.norm(v))
def quay(truc,g):
    x,y,z=un(truc); c,s=math.cos(g),math.sin(g); C=1-c; return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
RX,RY,RZ=(lambda a:quay((1,0,0),a)),(lambda a:quay((0,1,0),a)),(lambda a:quay((0,0,1),a))
def khung(d,n): d=un(d); n=un(np.asarray(n)-d*np.dot(n,d)); return np.stack([d,n,np.cross(d,n)],1)
def mu(R,k):
    """R mũ k: quay một phần"""
    q=Matrix(R.tolist()).to_quaternion(); return np.array(Matrix.Identity(3).to_quaternion().slerp(q,k).to_matrix())
def xoan(R,d):
    """phần xoắn của R quanh trục d"""
    q=Matrix(R.tolist()).to_quaternion(); d=un(d); w,p=q.w,np.dot((q.x,q.y,q.z),d); return 2*math.atan2(p,w) if w>=0 else 2*math.atan2(-p,-w)
def _anh(p,r=.5,n=None,alpha=False,mau=None,coat=0,sss=0):
    k=('anhng',p,r,n,mau)
    if k in _M: return _M[k]
    m,nt,b=_new(os.path.basename(p)); N=nt.nodes; L=nt.links; t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p,check_existing=True); L.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=r; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.05
    if sss: b.inputs['Emission Strength'].default_value=0; b.inputs['Sheen Weight'].default_value=.08
    if n: q=N.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(n,check_existing=True); q.image.colorspace_settings.name='Non-Color'; nm=N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=1.2; L.new(q.outputs[0],nm.inputs['Color']); L.new(nm.outputs[0],b.inputs['Normal'])
    if alpha: g=N.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.42; L.new(t.outputs['Alpha'],g.inputs[0]); L.new(g.outputs[0],b.inputs['Alpha'])
    _M[k]=m; return m
def _ao(ten,ao,quan):
    """nhuộm áo và quần: ảnh gốc màu xám, nhân với màu chọn; hình in trên áo được làm mờ"""
    p=f'{TEX}/ao_{ten}_{ao[1:]}_{quan[1:]}.png'
    if not os.path.exists(p):
        from PIL import ImageFilter
        im=Image.open(f'{D_NG}/ao_{ten}.jpg').convert('L'); mo=np.array(im.filter(ImageFilter.GaussianBlur(26)),float); g=np.array(im,float); h,w=g.shape; Y,X=np.mgrid[0:h,0:w]/h; pt=(Y>.408)&(X<(.735 if ten in('nam','nam2') else .775 if ten=='embe' else .725)); g=np.where(pt,g/208,mo/214); g=np.where(pt,1+(g-1)*4.5,g); a,q=(np.array([int(c[i:i+2],16) for i in(1,3,5)],float) for c in(ao,quan)); r=np.random.default_rng(1).normal(0,.03,(h,w)); im=(np.where(pt[...,None],q,a)*(g+r*pt)[...,None]).clip(0,255); Image.fromarray(im.astype('u1')).save(p)
    return p
_D={}
class Nguoi:
    def __init__(s,ten='nam',ao='#5d87b8',quan='#33415c',parent=None,dau=None,giay=None,toc=True):
        if ten not in _D: z=np.load(f'{D_NG}/{ten}.npz'); _D[ten]={k:z[k] for k in z.files}
        D=_D[ten]; s.ten=ten; s.J=D['J'].astype(float); s.JT=D['JT'].astype(float); g='female' if ten=='nu' else 'male'; s.o=[]; s.nb=len(TEN); s.cao=float(D['da_v'][:,2].max())
        gi=giay or {'nam':'04','nam2':'04','nu':'05','embe':'05'}[ten]; ng='nam' if ten=='embe' else ten
        MT=dict(da=_anh(f'{D_NG}/da_{g}.jpg',.46,sss=1),ao=_anh(_ao(ten,ao,quan),.88,f'{D_NG}/ao_{ten}_n.jpg'),giay=_anh(f'{D_NG}/giay{gi}.jpg',.5),toc=_anh(f'{D_NG}/toc_{ng}.png',.58,alpha=True),may=_anh(f'{D_NG}/may_{ng}.png',.7,alpha=True),mi=_anh(f'{D_NG}/mi.png',.7,alpha=True),mat=_anh(f'{D_NG}/mat.png',.08,coat=1,alpha=True))
        hb=[IX['head'],IX['neck01']]
        for n in('da','ao','giay','toc','may','mi','mat'):
            if n=='toc' and not toc: continue
            v,w=D[n+'_v'].astype(float),D[n+'_w'].astype('f'); w/=w.sum(1,keepdims=True); sz=D[n+'_s'].astype(int); F=D[n+'_f'].astype(int); U=D[n+'_u'].astype('f'); e=np.r_[0,np.cumsum(sz)]; fd=np.array([w[F[a:b]][:,hb].sum(1).mean()>.5 for a,b in zip(e,e[1:])]) if n=='da' else np.full(len(sz),n in('toc','may','mi','mat'))
            for la in(0,1):
                fi=np.flatnonzero(fd==bool(la))
                if not len(fi): continue
                li=np.concatenate([np.arange(e[i],e[i+1]) for i in fi]); ix,iv=np.unique(F[li],return_inverse=True); s2=sz[fi]; c=np.r_[0,np.cumsum(s2)]; me=bpy.data.meshes.new(f'ng_{n}'); me.from_pydata(v[ix].tolist(),[],[iv[a:b].tolist() for a,b in zip(c,c[1:])]); uv=me.uv_layers.new(name='UV'); uv.data.foreach_set('uv',U[li].ravel()); me.materials.append(MT[n]); me.shade_smooth(); me.update()
                o=obj(me,parent=(dau if la and dau else parent)); s.o.append((o,v[ix],w[ix]))
        s.nghi(); s.G={}; s.goc=s.J[0].copy()
        # khung nghỉ của tay, chân
        s.n0={}; j=lambda n:s.J[IX[n]]
        for S_ in'LR':
            u,f=j('lowerarm01.'+S_)-j('upperarm01.'+S_),j('wrist.'+S_)-j('lowerarm01.'+S_); s.n0['t'+S_]=un(np.cross(u,(0,1,0))); s.n0['u'+S_],s.n0['f'+S_]=u,f; s.n0['cU'+S_],s.n0['cS'+S_]=j('lowerleg01.'+S_)-j('upperleg01.'+S_),j('foot.'+S_)-j('lowerleg01.'+S_)
            k3,k2,k5=j('finger3-1.'+S_),j('finger2-1.'+S_),j('finger5-1.'+S_); y=un(k3-j('wrist.'+S_)); x=(k5-k2)*(1 if S_=='R' else -1); x=un(x-y*np.dot(x,y)); s.n0['h'+S_]=np.stack([x,y,np.cross(x,y)],1)     # cột: ngang, ngón, mu tay
        s.dai=lambda a,b:float(np.linalg.norm(j(a)-j(b)))
    def nghi(s): s.A=np.tile(np.eye(3),(s.nb,1,1)); s.P=s.J.copy()
    def khop(s,n): return s.P[IX[n]]
    def fk(s):
        """tính lại vị trí khớp từ góc quay tuyệt đối s.G; xương không khai báo thì đi theo xương cha"""
        for i,n in enumerate(TEN):
            p=CHA[i]; s.A[i]=s.G[n] if n in s.G else (s.A[p] if p>=0 else np.eye(3)); s.P[i]=s.goc if p<0 else s.P[p]+s.A[p]@(s.J[i]-s.J[p])
    def chi(s,ben,dich,cuc,l=None):
        """tay ben ('L'|'R') vươn cổ tay tới dich, khuỷu hướng về cuc. Gọi sau fk() của thân"""
        for _ in range(2): s._chi(ben,dich,cuc); s.fk()
    def _chi(s,ben,dich,cuc):
        a=s.khop('upperarm01.'+ben); l1,l2=np.linalg.norm(s.n0['u'+ben]),np.linalg.norm(s.n0['f'+ben]); v=np.asarray(dich,float)-a; d=np.linalg.norm(v)
        if d>.985*(l1+l2):                                            # với không tới: vai đưa theo
            th=min(.09,d-.985*(l1+l2)); a=a+un(v)*th; s.keo=getattr(s,'keo',{}); s.keo[ben]=un(v)*th
        else: s.keo=getattr(s,'keo',{}); s.keo[ben]=V3(0,0,0)
        e=ik2(a,dich,l1,l2,cuc); s.huong(ben,e-a,np.asarray(dich)-e)
    def huong(s,ben,u,f):
        n=np.cross(u,f); n=n if np.linalg.norm(n)>1e-4 else s.G.get('_n'+ben,s.n0['t'+ben]); s.G['_n'+ben]=n; A=khung(u,n)@khung(s.n0['u'+ben],s.n0['t'+ben]).T; B=khung(f,n)@khung(s.n0['f'+ben],s.n0['t'+ben]).T
        s.G['shoulder01.'+ben]=s.G.get('clavicle.'+ben,s.G.get('spine01',np.eye(3)))@mu(s.G.get('spine01',np.eye(3)).T@A,.30)
        for q in('upperarm01.','upperarm02.'): s.G[q+ben]=A
        for q in('lowerarm01.','lowerarm02.'): s.G[q+ben]=B
    def tay(s,ben,R,curl,th):
        """R: 3 cột (ngang, hướng ngón, mu bàn tay); curl 4 ngón x 3 khớp; th=(khép, gập) ngón cái"""
        H=R@s.n0['h'+ben].T; f=s.G['lowerarm01.'+ben]; x=xoan(H@f.T,f@un(s.n0['f'+ben])); d=f@un(s.n0['f'+ben]); s.G['lowerarm01.'+ben]=quay(d,.30*x)@f; s.G['lowerarm02.'+ben]=quay(d,.72*x)@f; s.G['wrist.'+ben]=H; X=R[:,0]
        for i,c in enumerate(curl):
            k=0
            for j_,q in enumerate(c): k+=q-(.10,.14,.08)[j_]; s.G[f'finger{i+2}-{j_+1}.{ben}']=quay(X,-k)@H
        sg=1 if ben=='R' else -1; a=quay(R[:,1],sg*.75*th[0])@quay(R[:,2],-sg*.55*th[0])@H; s.G[f'finger1-1.{ben}']=a; t=un(s.J[IX[f'finger1-3.{ben}']]-s.J[IX[f'finger1-2.{ben}']]); ax=un(np.cross(a@t,a@(-s.n0['h'+ben][:,2])*.6+a@s.n0['h'+ben][:,0]*sg*.8)); s.G[f'finger1-2.{ben}']=quay(ax,.7*th[1])@a; s.G[f'finger1-3.{ben}']=quay(ax,1.5*th[1])@a
    def chan(s,ben,co,cuc,ngua,mo=0):
        """cổ chân tới co, gối hướng cuc, ngua: góc nghiêng bàn chân (dương = mũi chân lên)"""
        a=s.khop('upperleg01.'+ben); l1,l2=np.linalg.norm(s.n0['cU'+ben]),np.linalg.norm(s.n0['cS'+ben]); e=ik2(a,co,l1,l2,cuc); u,f=e-a,np.asarray(co)-e; n=np.cross(f,u); s.dui(ben,u,f,n,RZ(mo)@RX(ngua))
    def dui(s,ben,u,f,n,Rf):
        A=khung(u,n)@khung(s.n0['cU'+ben],(1,0,0)).T; B=khung(f,n)@khung(s.n0['cS'+ben],(1,0,0)).T
        for q in('upperleg01.','upperleg02.'): s.G[q+ben]=A
        for q in('lowerleg01.','lowerleg02.'): s.G[q+ben]=B
        s.G['foot.'+ben]=Rf
    def ve(s):
        s.fk(); k=getattr(s,'keo',{})
        for b,v in k.items():
            if np.linalg.norm(v)>1e-5:
                for i,n in enumerate(TEN):
                    if n.endswith('.'+b) and n.split('.')[0].startswith(('upperarm','lowerarm','wrist','finger')): s.P[i]=s.P[i]+v
        T=s.P-np.einsum('bij,bj->bi',s.A,s.J); M=np.concatenate([s.A.reshape(-1,9),T],1)
        for o,v,w in s.o: q=w@M; X=np.einsum('nij,nj->ni',q[:,:9].reshape(-1,3,3),v)+q[:,9:]; o.data.vertices.foreach_set('co',X.astype('f').ravel()); o.data.update()
def ik2(a,c,l1,l2,cuc):
    a,c=np.asarray(a,float),np.asarray(c,float); v=c-a; d=min(np.linalg.norm(v),(l1+l2)*.999); v=un(v); x=(l1*l1-l2*l2+d*d)/(2*d); h=math.sqrt(max(0,l1*l1-x*x)); p=np.asarray(cuc,float); p=un(p-v*np.dot(p,v)); return a+v*x+p*h
class Person:
    """người đi bộ / đứng chờ. kid=True: học sinh đeo cặp, khăn quàng đỏ. nu=True: phụ nữ. pose(vị trí, hướng, quãng đường, walk 0..1)"""
    def __init__(s,shirt='#3a6ea5',pants='#2b3442',kid=False,hair=None,hat=None,scale=None,nu=False,ten=None):
        s.root=empty(); s.k=scale or 1; s.root.scale=(s.k,)*3; s.n=Nguoi(ten or ('embe' if kid else 'nu' if nu else 'nam' if (sum(map(ord,shirt))%2) else 'nam2'),shirt,pants,parent=s.root); s.cu=None; h=s.n.cao; B=Build(); s.pk=None
        if hat: B.cyl((0,0,h-.10),(0,0,h+.12),.25,mat('#e2cf9c',.8),32,.005)
        if kid: Q=mat('#1f63c4',.6); z=h*.70; B.box((0,-.165,z),(.27,.13,.33),Q); B.box((0,-.235,z-.06),(.20,.05,.16),mat('#f2b01e',.6)); R=mat('#d8202a',.7); B.box((.016,.098,h*.775),(.045,.012,.13),R,(.15,0,.1)); B.box((-.018,.100,h*.78),(.04,.012,.11),R,(.15,0,-.15))
        if hat or kid: s.pk=obj(B.mesh('phukien'),parent=s.root,bevel=.012)
        s.pose((0,0),0,0,0)
    def pose(s,p,a,d=0,walk=1):
        n=s.n; walk=max(0,walk); buoc=1.40*n.cao/1.68; ph=d/s.k*2*math.pi/buoc; s.root.location=(p[0],p[1],p[2] if len(p)>2 else 0); s.root.rotation_euler=(0,0,a); key=(round(ph%(2*math.pi),3),round(walk,2))
        if key==s.cu: return
        s.cu=key; n.G={}; G=n.G; tw=.09*math.sin(ph)*walk; G['root']=RZ(tw)@RX(-.03*walk); G['spine03']=RZ(-tw*.3)@RX(-.03*walk); G['spine01']=RZ(-tw)@RX(-.02); G['head']=RX(.0); n.goc=n.J[0].copy(); n.fk(); lo=9
        for b,x in(('R',1),('L',-1)):
            u=ph+(0 if x>0 else math.pi); hip=.40*math.sin(u)*walk+.05*walk; kn=(.10+.95*max(0,math.cos(u))**1.5+.12*max(0,-math.cos(u)))*walk; th=V3(x*.045,math.sin(hip),-math.cos(hip)); sh=V3(x*.015,math.sin(hip-kn),-math.cos(hip-kn)); ft=(hip-kn)*.55+.22*max(0,math.sin(u))*walk-.55*max(0,-math.sin(u)-.45)*walk; n.dui(b,th,sh,(1,0,0),RZ(-x*.10)@RX(ft))
            g=-.38*math.sin(u)*walk; kh=.20+.30*walk+.18*max(0,-math.sin(u))*walk; up=V3(x*.17,math.sin(g),-math.cos(g)); fo=V3(x*.06,math.sin(g+kh),-math.cos(g+kh)); n.huong(b,up,fo); R=np.stack([V3(0,1,0)*1.0,un(fo),V3(0,0,0)],1); y=un(fo); z=un(V3(x,.25,0)-y*np.dot(V3(x,.25,0),y)); n.tay(b,np.stack([np.cross(y,z),y,z],1),((.35,.45,.3),(.4,.5,.3),(.45,.55,.35),(.5,.55,.35)),(.35,.3))
        n.fk(); lo=min(float((n.P[IX['foot.'+b]]+n.G['foot.'+b]@(np.array([0,q,0])-[0,0,n.J[IX['foot.L']][2]]))[2]) for b in'LR' for q in(-.05,.17)); n.goc=n.J[0]+V3(0,0,-lo); n.ve()
