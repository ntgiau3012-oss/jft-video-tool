"""Thư viện đồ vật 3D cho video học lái xe (Blender/bpy). Đơn vị mét, z lên, xe hướng +Y, đi bên phải đường."""
import bpy,bmesh,math,random,os,json,warnings
import numpy as np
from mathutils import Vector,Matrix,Euler
from PIL import Image,ImageDraw,ImageFont
warnings.filterwarnings('ignore',category=DeprecationWarning)
HERE=os.path.dirname(os.path.abspath(__file__)); TEX=os.environ.get('TEXDIR','/tmp/laixe_tex'); os.makedirs(TEX,exist_ok=True)
_luu=Image.Image.save
def _luu_gon(s,f,*a,**k):
    """ghi ra tệp tạm rồi mới đổi tên: nhiều tiến trình dựng cùng lúc không đọc phải ảnh ghi dở (ra màu hồng)"""
    if not isinstance(f,str): return _luu(s,f,*a,**k)
    b,e=os.path.splitext(f); t=f'{b}.{os.getpid()}{e}'; _luu(s,t,*a,**k); os.replace(t,f)
Image.Image.save=_luu_gon
FONT=lambda s,w='ExtraBold':ImageFont.truetype(f'{HERE}/fonts/BeVietnamPro-{w}.ttf',s)
lin=lambda h:tuple((c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(1,3,5)))
_M={}
# ---------- vật liệu ----------
def _new(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; return m,m.node_tree,m.node_tree.nodes['Principled BSDF']
def mat(c,r=.6,metal=0,emit=0,coat=0):
    k=(c,r,metal,emit,coat)
    if k not in _M:
        m,_,b=_new(f'{c}_{r}'); b.inputs['Base Color'].default_value=(*lin(c),1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal
        if emit: b.inputs['Emission Color'].default_value=(*lin(c),1); b.inputs['Emission Strength'].default_value=emit
        if coat: b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.05
        _M[k]=m
    return _M[k]
def noisy(name,c1,c2,scale=3,r=.85,bump=.15,detail=6,stretch=None,wear=None,brick=None):
    """nền có vân: trộn hai màu theo nhiễu tọa độ thế giới + gồ ghề nhẹ. wear=(màu nền,tỉ lệ) cho sơn mòn; brick=(rộng,cao) cho gạch vỉa hè"""
    if name in _M: return _M[name]
    m,nt,b=_new(name); N=nt.nodes; L=nt.links; g=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeMapping'); L.new(g.outputs['Position'],mp.inputs['Vector'])
    if stretch: mp.inputs['Scale'].default_value=stretch
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; L.new(mp.outputs[0],n.inputs['Vector'])
    rp=N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=.36; rp.color_ramp.elements[1].position=.66; rp.color_ramp.elements[0].color=(*lin(c1),1); rp.color_ramp.elements[1].color=(*lin(c2),1); L.new(n.outputs[0],rp.inputs[0]); out=rp.outputs[0]
    f=N.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=90; f.inputs['Detail'].default_value=2; L.new(g.outputs['Position'],f.inputs['Vector'])
    if wear:
        q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=9; q.inputs['Detail'].default_value=8; L.new(g.outputs['Position'],q.inputs['Vector']); h=N.new('ShaderNodeValToRGB'); h.color_ramp.elements[0].position=wear[1]; h.color_ramp.elements[1].position=wear[1]+.05; L.new(q.outputs[0],h.inputs[0])
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(h.outputs[0],x.inputs[0]); x.inputs[6].default_value=(*lin(wear[0]),1); L.new(out,x.inputs[7]); out=x.outputs[2]
    if brick:
        k=N.new('ShaderNodeTexBrick'); k.inputs['Scale'].default_value=1; k.inputs['Brick Width'].default_value=brick[0]; k.inputs['Row Height'].default_value=brick[1]; k.inputs['Mortar Size'].default_value=.012; k.offset=.5; L.new(g.outputs['Position'],k.inputs['Vector'])
        k.inputs['Color1'].default_value=(1,1,1,1); k.inputs['Color2'].default_value=(.82,.82,.82,1); k.inputs['Mortar'].default_value=(.45,.45,.45,1); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L.new(out,x.inputs[6]); L.new(k.outputs[0],x.inputs[7]); out=x.outputs[2]
    L.new(out,b.inputs['Base Color']); b.inputs['Roughness'].default_value=r
    if bump: bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.01; L.new(f.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    _M[name]=m; return m
def asphalt():
    """nhựa đường có vệt lốp dọc theo hướng Y"""
    if 'asphalt' in _M: return _M['asphalt']
    m=noisy('asphalt','#55585c','#6c6f73',.5,.82,.35); nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']; src=b.inputs['Base Color'].links[0].from_socket
    g=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(2.2,.045,1); L.new(g.outputs['Position'],mp.inputs['Vector']); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.3; n.inputs['Detail'].default_value=5; L.new(mp.outputs[0],n.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.52; r.color_ramp.elements[1].position=.72; r.color_ramp.elements[1].color=(.5,.5,.5,1); r.color_ramp.elements[0].color=(1,1,1,1); L.new(n.outputs[0],r.inputs[0])
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=.55; L.new(src,x.inputs[6]); L.new(r.outputs[0],x.inputs[7]); L.new(x.outputs[2],b.inputs['Base Color']); return m
def paint(c): return noisy('paint'+c,c,c,1,.6,.1,wear=('#7b7d7f',.30))
def image_mat(path,r=.45,emit=0,coat=0):
    k=('img',path,r)
    if k not in _M:
        m,nt,b=_new(os.path.basename(path)); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path); t.extension='EXTEND'; nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=r
        if emit: nt.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
        _M[k]=m
    return _M[k]
# ---------- dựng khối ----------
class Build:
    def __init__(s): s.v=[]; s.f=[]; s.m=[]; s.mats=[]; s.uv={}
    def mi(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def add(s,V,F,m,uv=None):
        o=len(s.v); s.v+=[tuple(v) for v in V]; i=s.mi(m)
        for k,f in enumerate(F):
            if uv: s.uv[len(s.f)]=uv[k]
            s.f.append([o+a for a in f]); s.m.append(i)
    def box(s,c,d,m,rot=None):
        x,y,z=(q/2 for q in d); V=[Vector((a*x,b*y,e*z)) for e in(-1,1) for b in(-1,1) for a in(-1,1)]
        if rot: R=Euler(rot).to_matrix(); V=[R@v for v in V]
        s.add([v+Vector(c) for v in V],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],m)
    def cyl(s,a,b,r,m,n=12,r2=None,cap=True):
        a,b=Vector(a),Vector(b); r2=r if r2 is None else r2; q=(b-a).to_track_quat('Z','Y'); V=[p+q@Vector((math.cos(2*math.pi*i/n)*R,math.sin(2*math.pi*i/n)*R,0)) for p,R in((a,r),(b,r2)) for i in range(n)]
        s.add(V,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+([tuple(range(n))[::-1],tuple(range(n,2*n))] if cap else []),m)
    def capsule(s,a,b,r,m,r2=None,n=12,k=4):
        a,b=Vector(a),Vector(b); r2=r if r2 is None else r2; q=(b-a).to_track_quat('Z','Y'); L=(b-a).length; rings=[]
        for i in range(k+1): t=-math.pi/2+math.pi/2*i/k; rings.append((r*math.sin(t),max(.0005,r*math.cos(t))))
        for i in range(k+1): t=math.pi/2*i/k; rings.append((L+r2*math.sin(t),max(.0005,r2*math.cos(t))))
        s.rings([[a+q@Vector((math.cos(2*math.pi*j/n)*R,math.sin(2*math.pi*j/n)*R,z)) for j in range(n)] for z,R in rings],m)
    def ball(s,c,r,m,sc=(1,1,1),n=16,k=10,lo=-90,hi=90):
        s.rings([[Vector(c)+Vector((r*sc[0]*max(.001,math.cos(t))*math.cos(2*math.pi*j/n),r*sc[1]*max(.001,math.cos(t))*math.sin(2*math.pi*j/n),r*sc[2]*math.sin(t))) for j in range(n)] for t in np.radians(np.linspace(lo,hi,k))],m)
    def rings(s,R,m,close=True,cap=True):
        n=len(R[0]); F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(R)-1) for j in range(n if close else n-1)]
        if cap and close: F+=[tuple(range(n))[::-1],tuple((len(R)-1)*n+j for j in range(n))]
        s.add([p for r in R for p in r],F,m)
    def quad(s,P,m,uv=True): s.add(P,[(0,1,2,3)],m,[[(0,0),(1,0),(1,1),(0,1)]] if uv else None)
    def poly(s,P,m): s.add(P,[tuple(range(len(P)))],m)
    def mesh(s,name,smooth=35):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index',s.m)
        if s.uv:
            u=me.uv_layers.new(name='UV')
            for fi,c in s.uv.items():
                for li,x in zip(me.polygons[fi].loop_indices,c): u.data[li].uv=x
        me.update()
        if smooth: me.shade_smooth() if hasattr(me,'shade_smooth') else None; me.set_sharp_from_angle(angle=math.radians(smooth))
        return me
def obj(me,loc=(0,0,0),rot=0,scale=1,parent=None,bevel=0):
    o=bpy.data.objects.new(me.name,me); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(0,0,rot) if isinstance(rot,(int,float)) else rot; o.scale=(scale,)*3 if isinstance(scale,(int,float)) else scale; o.parent=parent
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=2; b.limit_method='ANGLE'; b.angle_limit=math.radians(40); b.harden_normals=True
    return o
def empty(loc=(0,0,0),rot=0): o=bpy.data.objects.new('e',None); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(0,0,rot); return o
def pchip(X,Y):
    """nội suy mượt, không vọt lố, qua mọi mốc"""
    X=np.array(X,float); Y=np.array(Y,float); h=np.diff(X); d=np.diff(Y)/h; m=np.zeros(len(X))
    for i in range(1,len(X)-1):
        if d[i-1]*d[i]>0: w1=2*h[i]+h[i-1]; w2=h[i]+2*h[i-1]; m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    def f(t):
        if t<=X[0]: return float(Y[0])
        if t>=X[-1]: return float(Y[-1])
        i=int(np.searchsorted(X,t,side='right')-1); u=(t-X[i])/h[i]; return float((1+2*u)*(1-u)**2*Y[i]+u*(1-u)**2*h[i]*m[i]+u*u*(3-2*u)*Y[i+1]+u*u*(u-1)*h[i]*m[i+1])
    return f
class Path:
    """đường chạy của xe: các điểm (x,y) làm tròn góc, tra vị trí + hướng theo quãng đường"""
    def __init__(s,P,r=3):
        P=[np.array(p,float) for p in P]; Q=[P[0]]
        for a,b,c in zip(P,P[1:],P[2:]):
            u=(a-b)/np.linalg.norm(a-b); w=(c-b)/np.linalg.norm(c-b); k=min(r,np.linalg.norm(a-b)*.49,np.linalg.norm(c-b)*.49); Q+=[(1-t)**2*(b+u*k)+2*t*(1-t)*b+t*t*(b+w*k) for t in np.linspace(0,1,14)]
        Q.append(P[-1]); s.p=np.array([q for i,q in enumerate(Q) if i==0 or np.linalg.norm(q-Q[i-1])>1e-4]); s.s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.p,axis=0),axis=1))]; s.len=s.s[-1]
    def at(s,d): return np.array([np.interp(d,s.s,s.p[:,0]),np.interp(d,s.s,s.p[:,1])])
    def pose(s,d,wb=2.6):
        """vị trí tâm xe và góc quay, tính từ hai cầu xe nên vào cua tự nhiên"""
        d=min(max(d,wb/2+.01),s.len-wb/2-.01); f,b=s.at(d+wb/2),s.at(d-wb/2); c=(f+b)/2; v=f-b; h=s.at(min(d+wb/2+.8,s.len))-s.at(d+wb/2-.01); a=math.atan2(-v[0],v[1]); st=(math.atan2(-h[0],h[1])-a+math.pi)%(2*math.pi)-math.pi; return c,a,max(-.6,min(.6,st))
# ---------- xe hơi ----------
def _car_tex(kind,plate,taxi=None):
    """vẽ chi tiết thân xe: hình màu (alpha=0 là chỗ sơn) và hình mặt nạ kính/đèn"""
    S=420; out={}; G=(14,18,24,255); K=(22,23,25,255); LN=(30,32,36,255)
    def cv(w,h): i=Image.new('RGBA',(int(w*S),int(h*S)),(0,0,0,0)); return i,ImageDraw.Draw(i)
    suv=kind=='suv'; bz=.98 if not suv else 1.08; rz=1.36 if not suv else 1.6
    # bên hông: ngang = y (-2.35..2.35), dọc = z (0..1.8)
    i,d=cv(4.7,1.8); X=lambda y:(y+2.35)*S; Z=lambda z:(1.8-z)*S; P=lambda L:[(X(a),Z(b)) for a,b in L]
    if suv: W=[[(.98,bz),(.42,rz),(-.18,rz+.01),(-.18,bz)],[(-.27,bz),(-.27,rz+.01),(-1.1,rz),(-1.1,bz)],[(-1.18,bz),(-1.18,rz-.01),(-1.72,rz-.06),(-1.9,bz+.03)]]
    else: W=[[(1.0,bz),(.42,rz),(-.12,rz+.015),(-.12,bz)],[(-.21,bz),(-.21,rz+.015),(-.8,rz),(-1.12,bz+.12),(-1.12,bz)],[(-1.18,bz),(-1.18,bz+.1),(-1.42,bz+.02),(-1.42,bz)]]
    for w in W: d.polygon(P(w),fill=G); d.line(P(w+w[:1]),fill=K,width=9)
    for L in([(1.02,.98),(1.0,.45),(.93,.3),(-.14,.3),(-.16,1.0)],[(-.16,1.0),(-.14,.3),(-.8,.3),(-.98,.5),(-1.14,.72),(-1.15,1.0)]): d.line(P(L),fill=LN,width=5)
    for y in(-.02,-1.02): d.rounded_rectangle([X(y-.0),Z(.86),X(y+.2),Z(.82)],8,fill=(205,208,212,255))
    d.rectangle([X(-2.35),Z(.27),X(2.35),Z(0)],fill=K); d.polygon(P([(2.25,.63),(1.82,.74),(1.86,.67),(2.25,.55)]),fill=(60,68,78,255)); d.polygon(P([(-2.3,.88),(-1.86,.86),(-1.9,.76),(-2.3,.7)]),fill=(190,16,20,255)); out['side']=i
    if taxi: f=FONT(70); d.text((X(-.65),Z(.62)),taxi,font=f,fill=(255,255,255,255),anchor='mm')
    for nm in('front','rear'):
        i,d=cv(2,1.4); X2=lambda x:(x+1)*S; Z2=lambda z:(1.4-z)*S; R=lambda a,b,c,e,r,q:d.rounded_rectangle([X2(a),Z2(e),X2(c),Z2(b)],r,fill=q); d.rectangle([0,Z2(.27),2*S,1.4*S],fill=K)
        if nm=='front':
            R(-.5,.52,.5,.72,18,K); [d.line([X2(-.48),Z2(z),X2(.48),Z2(z)],fill=(120,124,130,255),width=4) for z in(.57,.62,.67)]; d.ellipse([X2(-.07),Z2(.69),X2(.07),Z2(.55)],fill=(215,218,222,255)); R(-.62,.29,.62,.4,14,K)
            for s_ in(-1,1): d.polygon([(X2(s_*a),Z2(b)) for a,b in((.46,.71),(.5,.6),(.98,.56),(.98,.76))],fill=(40,46,54,255)); [d.ellipse([X2(s_*q)-27,Z2(.645)-27,X2(s_*q)+27,Z2(.645)+27],fill=(244,248,255,255)) for q in(.57,.68)]; d.line([(X2(s_*.55),Z2(.725)),(X2(s_*.97),Z2(.755))],fill=(250,252,255,255),width=9); R(min(s_*.68,s_*.84),.33,max(s_*.68,s_*.84),.39,10,(240,240,225,255))
            z0=.44
        else:
            for s_ in(-1,1): d.polygon([(X2(s_*a),Z2(b)) for a,b in((.45,.86),(.48,.74),(.98,.7),(.98,.9))],fill=(196,14,20,255)); d.rectangle(sorted([X2(s_*.6),X2(s_*.76)])[:1]+[Z2(.81)]+sorted([X2(s_*.6),X2(s_*.76)])[1:]+[Z2(.765)],fill=(255,190,90,255)); R(min(s_*.7,s_*.86),.33,max(s_*.7,s_*.86),.37,8,(170,16,20,255))
            d.line([(X2(-.72),Z2(.98)),(X2(-.7),Z2(.62)),(X2(.7),Z2(.62)),(X2(.72),Z2(.98))],fill=LN,width=5); z0=.68
        R(-.27,z0-.06,.27,z0+.065,8,(250,250,250,255)); d.rounded_rectangle([X2(-.26),Z2(z0+.055),X2(.26),Z2(z0-.05)],6,outline=(20,20,20,255),width=4); d.text((X2(0),Z2(z0)),plate,font=FONT(38 if len(plate)<9 else 31),fill=(20,20,20,255),anchor='mm')
        if nm=='front': i=i.transpose(Image.FLIP_LEFT_RIGHT) if False else i
        out[nm]=i
    i,d=cv(2,4.7); X3=lambda x:(x+1)*S; Y3=lambda y:(2.35-y)*S; T=lambda L:[(X3(a),Y3(b)) for a,b in L]
    d.polygon(T([(-.74,1.16),(.74,1.16),(.6,.4),(-.6,.4)]),fill=G)
    d.polygon(T([(-.6,-1.55),(.6,-1.55),(.56,-1.98),(-.56,-1.98)] if suv else [(-.57,-.78),(.57,-.78),(.7,-1.5),(-.7,-1.5)]),fill=G)
    for s_ in(-1,1): d.line(T([(s_*.72,1.25),(s_*.62,2.05)]),fill=LN,width=5); d.line(T([(s_*.08-.02,1.15),(s_*.45,.98)]),fill=(8,8,8,255),width=9)
    out['top']=i; r={}
    for k,im in out.items():
        p=f'{TEX}/car_{kind}_{abs(hash((plate,taxi)))%10**6}_{k}.png'; im.save(p); r[k]=p
    return r
def _car_mat(path,color,flip=False):
    m,nt,b=_new('car'); N=nt.nodes; L=nt.links; t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path,check_existing=True); t.extension='CLIP'
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(t.outputs['Alpha'],x.inputs[0]); x.inputs[6].default_value=(*lin(color),1); L.new(t.outputs['Color'],x.inputs[7]); L.new(x.outputs[2],b.inputs['Base Color'])
    if flip:
        im=Image.open(path).convert('RGBA'); q=np.array(im).astype(int); mk=(np.abs(q-np.array([14,18,24,255])).sum(-1)<6)*255; mp=path[:-4]+'_kinh.png'; Image.fromarray(mk.astype('uint8')).save(mp)
        g=N.new('ShaderNodeTexImage'); g.image=bpy.data.images.load(mp,check_existing=True); g.image.colorspace_settings.name='Non-Color'; g.extension='CLIP'; tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.80,.86,.86,1); gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.02; fr=N.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.35
        ge=N.new('ShaderNodeNewGeometry'); fa=N.new('ShaderNodeMath'); fa.operation='MULTIPLY'; iv=N.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; L.new(ge.outputs['Backfacing'],iv.inputs[1]); L.new(fr.outputs[0],fa.inputs[0]); L.new(iv.outputs[0],fa.inputs[1])
        g1=N.new('ShaderNodeMixShader'); L.new(fa.outputs[0],g1.inputs[0]); L.new(tr.outputs[0],g1.inputs[1]); L.new(gl.outputs[0],g1.inputs[2]); tm=N.new('ShaderNodeBsdfPrincipled'); tm.inputs['Base Color'].default_value=(*lin('#b9b6ae'),1); tm.inputs['Roughness'].default_value=.95; tm.inputs['Emission Color'].default_value=(*lin('#b9b6ae'),1); tm.inputs['Emission Strength'].default_value=.22; g2=N.new('ShaderNodeMixShader'); L.new(ge.outputs['Backfacing'],g2.inputs[0]); L.new(b.outputs[0],g2.inputs[1]); L.new(tm.outputs[0],g2.inputs[2])
        g3=N.new('ShaderNodeMixShader'); L.new(g.outputs[0],g3.inputs[0]); L.new(g2.outputs[0],g3.inputs[1]); L.new(g1.outputs[0],g3.inputs[2]); L.new(g3.outputs[0],N['Material Output'].inputs[0])
    r=N.new('ShaderNodeMapRange'); L.new(t.outputs['Alpha'],r.inputs[0]); r.inputs[3].default_value=.32; r.inputs[4].default_value=.12; L.new(r.outputs[0],b.inputs['Roughness']); b.inputs['Coat Weight'].default_value=.6; b.inputs['Coat Roughness'].default_value=.04; b.inputs['Metallic'].default_value=.0
    return m
def _wheel():
    if '_wheel' in _M: return _M['_wheel']
    B=Build(); T=mat('#17181a',.85); A=mat('#c9ccd1',.28,.9); D=mat('#26282b',.5,.6); n=36; prof=[(-.1,.2),(-.105,.29),(-.075,.32),(.075,.32),(.105,.29),(.1,.2)]
    B.rings([[Vector((x,r*math.cos(a),r*math.sin(a))) for a in np.linspace(0,2*math.pi,n,endpoint=False)] for x,r in prof],T)
    for s in(-1,1): B.cyl((s*.02,0,0),(s*.085,0,0),.2,D,28); B.cyl((s*.08,0,0),(s*.108,0,0),.05,A,16); [B.box((s*.093,.12*math.cos(a),.12*math.sin(a)),(.022,.17,.045),A,(a,0,0)) for a in np.arange(5)*2*math.pi/5]; [B.cyl((s*.085,0,0),(s*.1,0,0),.205,A,28) if False else None]
    for s in(-1,1): B.rings([[Vector((s*x,r*math.cos(a),r*math.sin(a))) for a in np.linspace(0,2*math.pi,n,endpoint=False)] for x,r in((.09,.185),(.104,.19),(.104,.212),(.09,.215))],A,cap=False)
    _M['_wheel']=B.mesh('wheel'); return _M['_wheel']
class Car:
    def __init__(s,color='#e8eaec',kind='sedan',plate='30A-000.00',roof=None,taxi=None,tap_lai=False,sat_hach=None,trong=False):
        key=('car',color,kind,plate,roof,taxi,tap_lai,sat_hach,trong); s.root=empty(); s.kind=kind; s.wheels=[]
        if key not in _M: _M[key]=s._body(color,kind,plate,roof,taxi,tap_lai,sat_hach,trong)
        s.body=obj(_M[key],parent=s.root); s.w=[]; k=1.08 if kind=='suv' else 1
        for x in(-1,1):
            for y in(1.36,-1.32): p=empty(); p.parent=s.root; p.location=(x*.775,y,.32*k); w=obj(_wheel(),parent=p,scale=k); s.w.append((p,w,y>0))
        s.lamps={}; s.hide=False
        R=mat('#ff2a1c',.3,emit=9); O=mat('#ff9a14',.3,emit=12)
        for nm,m,L in(('brake',R,[(sx*.71,-2.205,.8) for sx in(-1,1)]),('right',O,[(.79,2.0,.62),(.72,-2.2,.8)]),('left',O,[(-.79,2.0,.62),(-.72,-2.2,.8)])):
            B=Build(); [B.ball(p,1,m,(.07,.03,.035),12,7) for p in L]; s.lamps[nm]=obj(B.mesh(nm),parent=s.root); s.lamps[nm].hide_render=True
        if sat_hach:
            for nm,x,c in(('noc_xanh',-.2,'#19c95a'),('noc_vang',0,'#ffb21a'),('noc_do',.2,'#ff2a22')):
                z=1.66; B=Build(); B.cyl((x,-.25,z),(x,-.25,z+.05),.045,mat(c,.25,coat=.5),20); B.ball((x,-.25,z+.05),.045,mat(c,.25,coat=.5),(1,1,.8),20,6,0,90); obj(B.mesh('den'),parent=s.root)
                B=Build(); B.cyl((x,-.25,z),(x,-.25,z+.05),.05,mat(c,.25,emit=5),20); B.ball((x,-.25,z+.05),.05,mat(c,.25,emit=5),(1,1,.8),20,6,0,90); s.lamps[nm]=obj(B.mesh('densang'),parent=s.root); s.lamps[nm].hide_render=True
    def _body(s,color,kind,plate,roof,taxi,tap_lai=False,sat_hach=None,trong=False):
        suv=kind=='suv'; H=1.7 if suv else 1.46
        # thân dưới: (y, nửa rộng, đáy, vai, giữa nắp)
        low=[(2.2,.62,.36,.6,.62),(2.13,.76,.25,.68,.72),(1.9,.85,.2,.75,.8),(1.36,.885,.2,.86,.91),(1.0,.89,.2,.93,.96),(0,.895,.2,.95,.97),(-1.0,.895,.2,.97,.99),(-1.4,.885,.2,.99,1.02),(-1.95,.85,.22,.98,1.02),(-2.14,.78,.27,.93,.97),(-2.2,.66,.38,.86,.88)]
        if suv: low=[(y,w*1.03,b+.05,t+.1 if y<1.9 else t+.07,m+.1) for y,w,b,t,m in low]
        def sec(y,w,b,t,m): h=[(0,b),(.8*w,b),(.97*w,b+.1),(w,(b+t)*.5),(.985*w,t-.1),(.92*w,t-.005),(.6*w,m-.005),(0,m)]; return [Vector((x,y,z)) for x,z in h]+[Vector((-x,y,z)) for x,z in h[-2:0:-1]]
        def ss(R,lv,cr=None):
            B=Build(); B.rings([list(r)[::-1] for r in R],mat(color)); me=B.mesh('t',0); o=obj(me); q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=lv; return o
        a=ss([sec(*l) for l in low],3); bz=low[5][3]-.06
        cab=[(1.2,.0),(.98,.18),(.42,.86),(.05,.985),(-.45,1),(-.8,.94),(-1.15,.6),(-1.62,.12),(-1.72,.0)] if not suv else [(1.2,.0),(1.0,.2),(.45,.88),(.05,.985),(-.6,1),(-1.5,.96),(-1.8,.8),(-2.0,.25),(-2.04,.0)]
        def cs(y,q): z=bz+(H-bz)*q; wb=.8; wt=.8-.2*q; return [Vector((x,y,zz)) for x,zz in((0,bz-.03),(wb,bz-.03),(wb,bz),((wb+wt)/2+.012,(bz+z)/2),(wt,z-.045*q),(wt*.72,z),(0,z+.012))]+[Vector((-x,y,zz)) for x,zz in((wt*.72,z),(wt,z-.045*q),((wb+wt)/2+.012,(bz+z)/2),(wb,bz),(wb,bz-.03))]
        c=ss([cs(*p) for p in cab],3); dg=bpy.context.evaluated_depsgraph_get
        k=Build(); K=mat('#0c0d0e',.9)
        for y in(1.36,-1.32): k.cyl((-1.2,y,.33),(-.55,y,.33),.385*(1.08 if suv else 1),K,40); k.cyl((.55,y,.33),(1.2,y,.33),.385*(1.08 if suv else 1),K,40)
        cut=obj(k.mesh('cut',0)); a.data.materials.append(K); bo=a.modifiers.new('x','BOOLEAN'); bo.object=cut; bo.solver='EXACT'; bpy.context.view_layer.update()
        T=_car_tex(kind,plate,taxi); ms={k:_car_mat(p,color,trong) for k,p in T.items()}; bm=bmesh.new()
        for o in(a,c):
            me=o.evaluated_get(dg()).to_mesh(); bm.from_mesh(me)
            if trong:                                                # khoét sàn/nắp giữa hai khối để khoang lái rỗng
                bm.normal_update()
                if o is c: bmesh.ops.reverse_faces(bm,faces=[f for f in bm.faces if not f.tag]); bm.normal_update()    # khối kính dựng ngược chiều: lật ra ngoài
                de=[f for f in bm.faces if (lambda p,n:(-1.62<p.y<1.12 and abs(p.x)<.74 and p.z>.8 and n.z>.45 and p.z<bz+.12) if o is a else (abs(n.z)>.5 and p.z<bz+.02))(f.calc_center_median(),f.normal) and not f.tag]
                bmesh.ops.delete(bm,geom=de,context='FACES'); [setattr(f,'tag',True) for f in bm.faces]
        for o in(a,c,cut): bpy.data.objects.remove(o)
        uv=bm.loops.layers.uv.new('UV'); bm.normal_update(); order=['side','front','rear','top']; cutr=.392*(1.08 if suv else 1)
        for f in bm.faces:
            n=f.normal; p=f.calc_center_median(); f.smooth=True
            if any(abs((p.y-y)**2+(p.z-.33)**2-(cutr-.007)**2)<.0035 for y in(1.36,-1.32)) and abs(n.x)<.3 and p.z<.75 or (any((p.y-y)**2+(p.z-.33)**2<cutr**2 for y in(1.36,-1.32)) and abs(p.x)<.6): f.material_index=4; continue
            top=p.z>bz+.02 and abs(n.x)<.55
            if top or (n.z>.75 and p.z>.6): i=3
            elif abs(n.x)>.55 or (p.z>bz+.02): i=0
            elif n.y>.35: i=1
            elif n.y<-.35: i=2
            else: i=0 if abs(n.x)>.2 else 3
            f.material_index=i
            for l in f.loops:
                q=l.vert.co
                l[uv].uv=((q.y+2.35)/4.7,q.z/1.8) if i==0 else (((1-q.x)/2 if i==1 else (q.x+1)/2),q.z/1.4) if i<3 else ((q.x+1)/2,(q.y+2.35)/4.7)
        me=bpy.data.meshes.new('car'); 
        E=Build(); C=mat(color,.3,coat=.6); DK=mat('#141618',.35)
        def guong(x):                                                 # gương chiếu hậu nhìn gần: vỏ bo tròn, viền đen, mặt kính nghiêng về mắt người lái
            Q=Euler((math.radians(-4),0,math.radians(-x*14))).to_matrix(); o=Vector((x*.99,.80,1.02+(.1 if suv else 0))); se=lambda y,k,h=1:[o+Q@Vector((.115*k*math.copysign(abs(math.cos(a))**.55,math.cos(a)),y,.075*k*h*math.copysign(abs(math.sin(a))**.62,math.sin(a)))) for a in np.linspace(0,2*math.pi,36,endpoint=False)]
            E.rings([se(0,1),se(.03,1.03),se(.07,.98),se(.105,.8),se(.125,.5),se(.13,.08)],C); E.rings([se(-.001,1.0),se(-.007,.97),se(-.007,.90),se(-.002,.88)],DK); E.rings([se(-.004,.89),se(-.0045,.02)],mat('#c3d0da',.03,1)); E.box((x*.86,.86,.965+(.1 if suv else 0)),(.17,.05,.035),DK)
        for x in(-1,1):
            if trong: guong(x); continue
            E.ball((x*.98,.86,1.02+(.1 if suv else 0)),1,C,(.1,.06,.07),14,8); E.box((x*.9,.88,.98+(.1 if suv else 0)),(.12,.03,.03),DK); E.box((x*.98,.8,1.02+(.1 if suv else 0)),(.15,.01,.1),mat('#9fb2c0',.05,1))
        if suv: [E.box((x*.52,-.5,H),(.04,1.3,.04),DK) for x in(-1,1)]
        if roof:
            W,H2=roof[1:] if len(roof)>2 else (.62,.2); im=Image.new('RGB',(620,200),roof[1] if len(roof)==2 else '#f4c400'); d=ImageDraw.Draw(im); d.text((310,98),roof[0],font=FONT(104,'Black'),fill='#c8102e' if len(roof)==2 else '#111',anchor='mm'); d.rectangle([6,6,613,193],outline='#c8102e',width=8); pp=f'{TEX}/roof_{abs(hash(roof))%10**6}.png'; im.save(pp); IM=image_mat(pp,.4)
            y=-.2; z=H+.02; E.box((0,y,z+.115),(.66,.13,.23),mat('#ffffff',.4)); E.quad([(-.31,y-.067,z+.015),(.31,y-.067,z+.015),(.31,y-.067,z+.215),(-.31,y-.067,z+.215)],IM); E.quad([(.31,y+.067,z+.015),(-.31,y+.067,z+.015),(-.31,y+.067,z+.215),(.31,y+.067,z+.215)],IM)
        if tap_lai:                                                  # 2 biển TẬP LÁI theo Phụ lục I NĐ 94/2026: trước 350x150, sau 450x200 mm, xanh lam chữ trắng, viền trắng 5 mm, bo góc 10 mm, lắp bên trái
            u=.1 if suv else 0
            for nm,x,y,z,w,h,ch,q in(('truoc',-.5,2.225,.445+u*.5,.35,.15,80,1),('sau',-.475,-2.215,.485+u*.5,.45,.2,100,-1)):
                W,H2=int(w*2000),int(h*2000); im=Image.new('RGB',(W,H2),'#ffffff'); d=ImageDraw.Draw(im); d.rounded_rectangle([10,10,W-11,H2-11],20,fill='#0b52a8')
                f=FONT(400,'Bold'); l,t_,r_,b_=f.getbbox('TẬP LÁI'); cap=f.getbbox('P'); k=ch*2/(cap[3]-cap[1]); tx=Image.new('L',(r_-l,b_-t_)); ImageDraw.Draw(tx).text((-l,-t_),'TẬP LÁI',font=f,fill=255); tx=tx.resize((int(W*.87),int((b_-t_)*k)),Image.LANCZOS); im.paste('#ffffff',((W-tx.width)//2,(H2-tx.height)//2),tx)
                pp=f'{TEX}/taplai_{nm}.png'; im.save(pp); IM=image_mat(pp,.4)
                E.box((x,y-q*.05,z),(w,.1,h),mat('#d9dde2',.4)); E.quad([(x-q*-w/2,y+q*.003,z-h/2),(x+q*-w/2,y+q*.003,z-h/2),(x+q*-w/2,y+q*.003,z+h/2),(x-q*-w/2,y+q*.003,z+h/2)],IM)
        if sat_hach:                                                 # 2 biển SÁT HẠCH theo Phụ lục XIII NĐ 94/2026 (hạng B: 10x25 cm; trước: thanh cản bên trái; sau: giữa thành xe, không trùng biển số), số xe + đèn 3 màu trên nóc (QCVN 40:2024 mục 2.3.4.2.7)
            u=.1 if suv else 0; pp=f'{TEX}/sathach.png'; im=Image.new('RGB',(750,300),'#0b52a8'); d=ImageDraw.Draw(im); d.text((375,146),'SÁT HẠCH',font=FONT(138,'Bold'),fill='#fff',anchor='mm'); im.save(pp); IM=image_mat(pp,.4)
            for x,y,z,q in((-.47,2.225,.44+u*.5,1),(0,-2.225,.815+u,-1)):
                w,h=.25,.10; E.box((x,y-q*.05,z),(w+.01,.1,h+.01),mat('#d9dde2',.4)); E.quad([(x-q*-w/2,y+q*.003,z-h/2),(x+q*-w/2,y+q*.003,z-h/2),(x+q*-w/2,y+q*.003,z+h/2),(x-q*-w/2,y+q*.003,z+h/2)],IM)
            pp=f'{TEX}/so{sat_hach}.png'; im=Image.new('RGB',(560,200),'#ffffff'); d=ImageDraw.Draw(im); d.text((280,96),f'XE SỐ {sat_hach}',font=FONT(108,'Black'),fill='#0b3f8a',anchor='mm'); im.save(pp); IM=image_mat(pp,.4)
            y=-.25; z=H+.015; E.box((0,y,z+.09),(.62,.14,.18),mat('#ffffff',.4)); [E.quad([(-q*.28,y-q*.072,z+.01),(q*.28,y-q*.072,z+.01),(q*.28,y-q*.072,z+.17),(-q*.28,y-q*.072,z+.17)],IM) for q in(1,-1)]
            pp=f'{TEX}/cua{sat_hach}.png'; im=Image.new('RGB',(300,300),'#ffffff'); d=ImageDraw.Draw(im); d.ellipse([6,6,293,293],fill='#fff',outline='#0b3f8a',width=16); d.text((150,142),sat_hach,font=FONT(150,'Black'),fill='#0b3f8a',anchor='mm'); im.save(pp)
        for m in[ms[k] for k in order]+[K]: me.materials.append(m)
        bm.to_mesh(me); bm.free(); o=obj(me); e=obj(E.mesh('ex')); 
        with bpy.context.temp_override(active_object=o,object=o,selected_objects=[o,e],selected_editable_objects=[o,e]): bpy.ops.object.join()
        me=o.data; me.set_sharp_from_angle(angle=math.radians(50)); bpy.data.objects.remove(o); return me
    def pose(s,c,a,d=0,steer=0,pitch=0,doc=0,**lamps):
        s.root.location=(c[0],c[1],c[2] if len(c)>2 else 0); s.root.rotation_euler=(doc,0,a); s.body.rotation_euler=(pitch,0,0)
        for p,w,f in s.w: p.rotation_euler=(0,0,steer if f else 0); w.rotation_euler=(-d/.32,0,0)
        for k,o in s.lamps.items(): o.hide_render=not lamps.get(k,False)
class Truck:
    def __init__(s,color='#2f6fb5'):
        B=Build(); C=mat(color,.35,coat=.5); K=mat('#17191b',.6); G=mat('#0e1318',.08); W=mat('#eceef0',.5); s.root=empty()
        B.box((0,1.9,1.35),(1.9,1.5,1.7),C); B.box((0,2.66,1.62),(1.7,.03,.7),G); [B.box((x*.955,2.0,1.62),(.02,.9,.6),G) for x in(-1,1)]; B.box((0,2.68,.62),(1.9,.12,.3),K); [B.box((x*.7,2.68,.9),(.32,.06,.18),mat('#f3f6fb',.2)) for x in(-1,1)]; B.box((0,-.75,1.75),(2.05,3.8,2.1),W); B.box((0,-.6,.6),(1.0,4.4,.2),K); [B.box((x*.8,-2.67,.72),(.3,.04,.14),mat('#b81118',.3)) for x in(-1,1)]
        s.body=obj(B.mesh('truck'),parent=s.root,bevel=.05); s.w=[]
        for x in(-1,1):
            for y in(1.9,-1.6): p=empty(); p.parent=s.root; p.location=(x*.85,y,.42); s.w.append((p,obj(_wheel(),parent=p,scale=1.3),y>0))
        s.lamps={}
    pose=Car.pose
# ---------- xe máy, người ----------
SKIN='#c98f6b'
def _limb(L,r,r2,m,extra=None):
    B=Build(); B.capsule((0,0,0),(0,0,-L),r,m,r2)
    if extra: extra(B,L)
    return B.mesh('limb')
class Person:
    """người đi bộ, đầu gối và khuỷu tay gập theo bước chân. kid=True: học sinh đeo cặp, khăn quàng đỏ"""
    def __init__(s,shirt='#3a6ea5',pants='#2b3442',kid=False,hair='#1b1512',hat=None,scale=None):
        S=mat(shirt,.8); P=mat(pants,.85); K=mat(SKIN,.55); s.k=scale or (.76 if kid else 1); s.root=empty(); s.root.scale=(s.k,)*3; B=Build()
        B.rings([[Vector((x*math.cos(a),y*math.sin(a),z)) for a in np.linspace(0,2*math.pi,18,endpoint=False)] for x,y,z in((.05,.04,.86),(.155,.105,.88),(.165,.11,.98),(.15,.1,1.08),(.18,.115,1.25),(.205,.11,1.355),(.15,.09,1.42),(.06,.055,1.46))],S)
        B.cyl((0,0,1.42),(0,.01,1.54),.052,K); B.ball((0,.015,1.63),.108,K,(.92,1.02,1.18)); B.ball((0,-.012,1.665),.115,mat(hair,.7),(.98,1.03,1.08),16,8,-12,90); B.ball((0,-.055,1.62),.1,mat(hair,.7),(1.0,.75,1.15))
        for x in(-1,1): B.ball((x*.04,.112,1.64),.011,mat('#1a1410',.3),(1,1,1.2),8,6)
        B.ball((0,.125,1.612),.016,K,(1,1,1.3),8,6)
        if hat: B.cyl((0,0,1.7),(0,0,1.92),.25,mat('#e2cf9c',.8),24,.005)
        if kid: Q=mat('#1f63c4',.6); B.box((0,-.17,1.2),(.29,.15,.36),Q); B.box((0,-.255,1.13),(.22,.05,.17),mat('#f2b01e',.6)); [B.box((x*.1,.0,1.29),(.045,.245,.24),Q) for x in(-1,1)]; R=mat('#d8202a',.7); B.cyl((0,0,1.4),(0,0,1.45),.082,R,14); B.box((.018,.115,1.33),(.05,.02,.17),R,(.1,0,.1)); B.box((-.02,.118,1.34),(.045,.02,.14),R,(.1,0,-.15))
        s.t=obj(B.mesh('torso'),parent=s.root); sh=mat('#f0f0ee' if not kid else '#24262b',.6); s.l=[]
        foot=lambda B,L:B.box((0,.055,-L-.045),(.09,.24,.075),sh); hand=lambda B,L:B.ball((0,0,-L-.045),.045,K,(.8,1,1.3),10,8)
        for x in(-1,1):
            h=obj(_limb(.42,.082,.06,P),(x*.085,0,.9),parent=s.root); q=obj(_limb(.38,.058,.042,P if not kid or True else K,foot),(0,0,-.42),parent=h,bevel=.015)
            a=obj(_limb(.27,.052,.043,S),(x*.2,0,1.365),parent=s.root); e=obj(_limb(.23,.04,.032,K,hand),(0,0,-.27),parent=a); s.l.append((x,h,q,a,e))
    def pose(s,p,a,d=0,walk=1):
        ph=d/s.k*2*math.pi/1.45; s.root.location=(p[0],p[1],p[2]+abs(math.sin(ph))*.018*walk if len(p)>2 else abs(math.sin(ph))*.018*walk); s.root.rotation_euler=(0,0,a)
        for x,h,q,ar,e in s.l:
            u=ph+(0 if x>0 else math.pi); h.rotation_euler=(.42*math.sin(u)*walk,0,0); q.rotation_euler=(-(.12+.85*max(0,math.cos(u)))*walk,0,0); ar.rotation_euler=(-.42*math.sin(u)*walk,x*.07*-1,0); e.rotation_euler=(.12+.35*walk,0,0)
class Bike:
    """xe tay ga có người lái đội mũ bảo hiểm"""
    def __init__(s,color='#c8202c',shirt='#e9e4d8',helmet='#f4f5f7',pants='#26303f',rider=True):
        s.root=empty(); C=mat(color,.28,coat=.7); K=mat('#1a1b1d',.7); A=mat('#b9bdc2',.3,.9); B=Build()
        B.rings([[Vector((x*math.cos(a),y,z+h*math.sin(a))) for a in np.linspace(0,2*math.pi,16,endpoint=False)] for y,x,z,h in((-.86,.03,.74,.03),(-.78,.1,.7,.1),(-.45,.155,.62,.16),(-.1,.15,.55,.16),(.08,.13,.42,.1))],C)
        B.box((0,.2,.33),(.27,.5,.08),K); B.rings([[Vector((x*math.cos(a),y+.05*math.sin(a),z)) for a in np.linspace(0,2*math.pi,14,endpoint=False)] for z,x,y in((.3,.1,.5),(.5,.19,.5),(.75,.18,.44),(.92,.11,.38),(1.0,.08,.36))],C)
        B.rings([[Vector((x*math.cos(a),y,.8+h*math.sin(a))) for a in np.linspace(0,2*math.pi,14,endpoint=False)] for y,x,h in((-.8,.06,.03),(-.6,.13,.055),(-.15,.12,.05),(.0,.07,.03))],K)
        B.cyl((-.32,.3,1.03),(.32,.3,1.03),.018,K); B.ball((0,.45,.97),.09,C,(1.1,.9,.8)); B.ball((0,.5,.96),.06,mat('#f4f8ff',.1,emit=.6),(1.2,.7,.8)); [B.cyl((x*.25,.3,1.03),(x*.31,.27,1.2),.008,K,6) for x in(-1,1)]; [B.ball((x*.33,.27,1.23),.05,K,(1.2,.3,.8),10,6) for x in(-1,1)]; B.ball((0,-.87,.69),.05,mat('#c4151b',.3,emit=.5),(1.5,.6,.7)); B.cyl((.14,-.1,.3),(.17,-.72,.42),.045,A)
        B.box((0,.62,.52),(.12,.3,.03),C); [B.cyl((x*.07,.63,.25),(x*.06,.42,.8),.018,A,8) for x in(-1,1)]; B.box((0,-.9,.52),(.17,.01,.13),mat('#f5f5f5',.5))
        if rider:
            S=mat(shirt,.85); P=mat(pants,.85); H=mat(SKIN,.55); 
            B.capsule((0,-.32,.92),(0,-.22,1.32),.145,S,.155); B.capsule((-.1,-.21,1.36),(.1,-.21,1.36),.085,S); B.cyl((0,-.2,1.42),(0,-.18,1.54),.05,H); B.ball((0,-.16,1.61),.1,H,(.95,1.02,1.15)); B.ball((0,-.18,1.64),.135,mat(helmet,.2,coat=.6),(1,1.12,1.05),18,9,-15,90); B.cyl((0,-.06,1.63),(0,.02,1.62),.11,mat(helmet,.2,coat=.6),16,.1)
            for x in(-1,1): B.capsule((x*.19,-.21,1.34),(x*.27,-.02,1.12),.055,S,.046); B.capsule((x*.27,-.02,1.12),(x*.29,.27,1.06),.04,S if x<0 else S,.034); B.ball((x*.29,.29,1.055),.042,H); B.capsule((x*.09,-.3,.9),(x*.14,.14,.8),.085,P,.066); B.capsule((x*.14,.14,.8),(x*.12,.17,.46),.062,P,.045); B.box((x*.12,.22,.41),(.09,.25,.08),mat('#3b2c22',.6))
        s.body=obj(B.mesh('bike'),parent=s.root); s.w=[]
        for y in(.68,-.58):
            W=Build(); W.rings([[Vector((x,r*math.cos(a),r*math.sin(a))) for a in np.linspace(0,2*math.pi,28,endpoint=False)] for x,r in((-.04,.17),(-.045,.23),(-.02,.255),(.02,.255),(.045,.23),(.04,.17),(-.04,.17))],K,cap=False); [W.box((0,.085*math.cos(a),.085*math.sin(a)),(.03,.17,.03),A,(a,0,0)) for a in np.arange(5)*2*math.pi/5]; s.w.append(obj(W.mesh('bw'),(0,y,.255),parent=s.root))
    def pose(s,c,a,d=0,lean=0): s.root.location=(c[0],c[1],0); s.root.rotation_euler=(0,lean,a); [setattr(w,'rotation_euler',(-d/.255,0,0)) for w in s.w]
# ---------- biển báo ----------
def _hull(P):
    P=sorted(map(tuple,P)); cr=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    def h(Q):
        r=[]
        for p in Q:
            while len(r)>1 and cr(r[-2],r[-1],p)<=0: r.pop()
            r.append(p)
        return r
    a,b=h(P),h(P[::-1]); return a[:-1]+b[:-1]
def plate(png,w):
    """tấm biển đúng hình từ ảnh (nền trong suốt): mặt trước in hình, lưng kim loại xám. Mặt biển quay về -Y"""
    k=('plate',png,w)
    if k in _M: return _M[k]
    im=Image.open(png).convert('RGBA'); a=np.array(im)[...,3]>128; H,W=a.shape; pts=[]
    for y in range(0,H):
        x=np.flatnonzero(a[y])
        if len(x): pts+=[(x[0],y),(x[-1]+1,y),(x[0],y+1),(x[-1]+1,y+1)]
    h=_hull(pts); s=w/W; F=[((x-W/2)*s,(H/2-y)*s) for x,y in h]; n=len(F); B=Build(); g=mat('#8f959b',.45,.6)
    if (lambda q:sum(q[i][0]*q[(i+1)%n][1]-q[(i+1)%n][0]*q[i][1] for i in range(n)))(F)<0: F=F[::-1]
    uvf=[(x/s/W+.5,y/s/H+.5) for x,y in F]; B.add([(x,-.012,z) for x,z in F],[tuple(range(n))],image_mat(png,.38,emit=.22),[uvf]); B.add([(x,-.012,z) for x,z in F]+[(x,.012,z) for x,z in F],[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)]+[tuple(range(2*n-1,n-1,-1))],g)
    _M[k]=(B.mesh('plate',30),H*s); return _M[k]
def sign(png,loc,face=0,w=.9,z=2.1,sub=None,sub_w=.7,post=True):
    """face: góc quay quanh z; 0 = người đi hướng +Y nhìn thấy. Trả về các tâm biển"""
    r=empty(loc,face); C=[]; zb=z
    if sub: m,h=plate(sub,sub_w); obj(m,(0,-.06,zb+h/2),parent=r); C.append((loc[0],loc[1],loc[2]+zb+h/2)); zb+=h+.05
    m,h=plate(png,w); obj(m,(0,-.06,zb+h/2),parent=r); C.insert(0,(loc[0],loc[1],loc[2]+zb+h/2))
    if post:
        B=Build(); t=zb+h*.93; k=0; zz=0; R,Wh=mat('#d3202a',.4),mat('#f2f3f4',.4)
        while zz<t: e=min(t,zz+.28); B.cyl((0,0,zz),(0,0,e),.042,(R,Wh)[k%2],16); zz=e; k+=1
        B.cyl((0,0,0),(0,0,.05),.11,mat('#9a9c9e',.8)); obj(B.mesh('post'),parent=r)
    return C
# ---------- nhà, cây, cột điện ----------
WALL=['#f0e3c8','#dfe9e4','#f3d9b8','#e9ecef','#cfe0ea','#f2cfc4','#f5efdf','#d9d3c5','#e6d28f','#c9dcc7']; SHOP=[('CÀ PHÊ','#5a3520','#fff4dc'),('PHỞ BÒ','#b3202a','#fff'),('TẠP HÓA','#14559c','#ffe45c'),('NHÀ THUỐC','#0b7d4b','#fff'),('SỬA XE','#23303f','#ffd23c'),('BÁNH MÌ','#d9731a','#fff'),('TIỆM TÓC','#6b2f86','#fff'),('VĂN PHÒNG PHẨM','#0d6b8a','#fff'),('CƠM TẤM','#f2c21a','#a01820'),('RỬA XE','#1b74c9','#fff')]
def _shop(i):
    t,b,f=SHOP[i]; p=f'{TEX}/shop{i}.png'; im=Image.new('RGB',(1000,220),b); d=ImageDraw.Draw(im); s=150
    while d.textlength(t,font=FONT(s,'Black'))>900: s-=6
    d.text((500,106),t,font=FONT(s,'Black'),fill=f,anchor='mm'); d.rectangle([8,8,991,211],outline=f,width=5); im.save(p); return image_mat(p,.5,emit=.05)
def house(seed):
    """nhà phố: mặt tiền quay về -Y, rộng w, sâu 12. Trả về (mesh,w)"""
    k=('house',seed)
    if k in _M: return _M[k]
    R=random.Random(seed); w=R.choice([4,4.4,5,5.4]); n=R.choice([2,3,3,4]); C=mat(R.choice(WALL),.85); T=mat(R.choice(['#ffffff','#f7f4ec','#8d6b4d','#5d6a75']),.7); G=mat('#1a2a36',.08); FR=mat(R.choice(['#f5f5f5','#3a3f45','#6b4a32']),.5); K=mat('#30343a',.5,.5); B=Build(); h0=3.7; h=3.3; H=h0+n*h; D=12
    B.box((0,D/2,H/2),(w,D,H),C); B.box((0,D/2,H+.35),(w+.02,D+.02,.7),T if R.random()<.5 else C); B.box((0,.1,H+.05),(w+.1,.5,.14),T)
    if R.random()<.55: S=mat(R.choice(['#aab0b6','#7f8b96','#9d8a6a']),.45,.5); B.box((0,-.02,1.45),(w-.5,.06,2.9),S); [B.box((0,-.06,z),(w-.5,.02,.025),mat('#5f666d',.6)) for z in np.arange(.15,2.9,.14)]
    else: B.box((0,-.01,1.45),(w-.5,.06,2.9),G); [B.box((x,-.05,1.45),(.07,.06,2.9),FR) for x in np.linspace(-(w-.5)/2,(w-.5)/2,5)]; B.box((0,-.05,.12),(w-.5,.07,.24),FR); B.box((0,-.05,2.3),(w-.5,.06,.07),FR)
    i=seed%len(SHOP); B.box((0,-.16,3.35),(w-.2,.24,.86),mat('#d5d8da',.6)); B.quad([(-w/2+.13,-.285,2.96),(w/2-.13,-.285,2.96),(w/2-.13,-.285,3.75),(-w/2+.13,-.285,3.75)],_shop(i))
    if R.random()<.6:
        a=mat(R.choice(['#c33b2f','#2f7d54','#2b69a8','#e0a52b']),.7); b=mat('#f4f1ea',.7); m=8
        for q in range(m): x0=-w/2+w*q/m; x1=x0+w/m; B.add([(x0,-.3,2.95),(x1,-.3,2.95),(x1,-1.7,2.45),(x0,-1.7,2.45),(x1,-1.7,2.25),(x0,-1.7,2.25)],[(0,3,2,1),(3,5,4,2)],(a,b)[q%2])
    for f in range(n):
        z=h0+f*h; bal=R.random()<.65
        if bal:
            B.box((0,-.5,z+.06),(w-.1,1.1,.16),T); [B.cyl((x,-1.0,z+.14),(x,-1.0,z+1.0),.016,K,6) for x in np.arange(-w/2+.15,w/2-.1,.16)]; B.box((0,-1.0,z+1.02),(w-.15,.06,.05),K); [B.box((x*(w/2-.08),-.5,z+1.02),(.05,1.0,.05),K) for x in(-1,1)]; [B.box((x*(w/2-.08),-1,z+.55),(.05,.05,.9),K) for x in(-1,1)]
            B.box((0,-.02,z+1.25),(w*.55,.08,2.3),G); [B.box((x*w*.275,-.05,z+1.25),(.08,.1,2.4),FR) for x in(-1,0,1)]; B.box((0,-.05,z+2.42),(w*.55+.08,.1,.08),FR)
            if R.random()<.7:
                for _ in range(3): x=R.uniform(-w/2+.5,w/2-.5); B.cyl((x,-.8,z+.14),(x,-.8,z+.42),.12,mat('#a4502c',.8),10,.16); B.ball((x,-.8,z+.68),.27,noisy('bush','#3f7a34','#6aa84a',4,.8,0),(1,1,1.05),9,7)
        else:
            for x in((-.25,.25) if w>4.2 else (0,)): B.box((x*w,-.02,z+1.65),(w*.32,.07,1.5),G); B.box((x*w,-.05,z+.86),(w*.36,.16,.08),T); [B.box((x*w+e*w*.16,-.05,z+1.65),(.06,.09,1.56),FR) for e in(-1,0,1)]; B.box((x*w,-.05,z+2.42),(w*.33,.09,.06),FR)
        if R.random()<.5: x=R.choice([-1,1])*(w/2-.55); B.box((x,-.2,z+2.75),(.8,.32,.55),mat('#e8eaec',.5)); B.cyl((x-.12,-.365,z+2.75),(x-.12,-.37,z+2.75),.21,mat('#5a5f64',.6),18)
        if R.random()<.5: B.box((0,.0,z),(w+.03,.12,.14),T)
    # tường hông: ô cửa sổ, ống nước, chân tường sẫm để góc phố không bị trống
    for e in(-1,1):
        X=e*w/2; B.box((X,D/2,.45),(.05,D,.9),mat('#8f8a80',.9)); B.cyl((X+e*.06,D-1.2,0),(X+e*.06,D-1.2,H),.05,mat('#d9dcdd',.5),8)
        for f in range(n+1):
            z=(h0+(f-1)*h) if f else 0; B.box((X,D/2,z+h0*(f==0)+h*(f>0)),(.06,D,.1),T)
            for y in((2.6,5.6,8.6) if f else (6.5,)): B.box((X,y,z+1.75),(.05,1.05,1.25),G); [B.box((X+e*.02,y+q*.53,z+1.75),(.07,.06,1.3),FR) for q in(-1,0,1)]; B.box((X+e*.08,y,z+1.07),(.2,1.25,.07),T); B.box((X+e*.12,y,z+2.45),(.28,1.3,.06),T)
    if R.random()<.7: x=R.uniform(-.8,.8); B.cyl((x-.75,4,H+1.55),(x+.75,4,H+1.55),.5,mat('#cfd4d8',.22,.95),22); [B.box((x+e*.5,4,H+.9),(.06,.8,.9),K) for e in(-1,1)]
    _M[k]=(B.mesh('house',30),w); return _M[k]
def tree(seed):
    k=('tree',seed)
    if k in _M: return _M[k]
    R=random.Random(seed); g=np.random.default_rng(seed); B=Build(); T=noisy('bark','#6d5b48','#8d7a62',6,.95,.3); H=R.uniform(3.2,4); tip=(R.uniform(-.2,.2),R.uniform(-.2,.2),H); B.cyl((0,0,0),tip,.17,T,12,.11); C=[]
    for i in range(7): a=i*2.4+R.random(); r=R.uniform(.8,1.7); q=(tip[0]+r*math.cos(a),tip[1]+r*math.sin(a),H+R.uniform(.5,2)); B.cyl(tip,q,.075,T,8,.03); C.append((q,R.uniform(.95,1.35)))
    C.append(((tip[0],tip[1],H+2),1.45)); L=[noisy('leafA','#3d7a2c','#5c9a3c',1.2,.65,0),noisy('leafB','#5b9638','#86b84e',1.2,.65,0),noisy('leafC','#2f6426','#477f35',1.2,.65,0)]
    V=[[],[],[]]
    for c,r in C:
        n=int(620*r*r); d=g.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; p=np.array(c)+d*(r*g.uniform(.55,1.05,n))[:,None]*np.array([1,1,.78])
        for q,dd in zip(p,d):
            u=np.cross(dd+g.normal(size=3)*.55,[0,0,1.]); u/=np.linalg.norm(u)+1e-6; w=np.cross(u,dd+g.normal(size=3)*.4); w/=np.linalg.norm(w)+1e-6; s=g.uniform(.1,.17); V[int(g.integers(0,3))].append([q-u*s*.55,q-w*s,q+u*s*.55,q+w*s])
    for m,Q in zip(L,V): B.add([p for q in Q for p in q],[(4*i,4*i+1,4*i+2,4*i+3) for i in range(len(Q))],m)
    _M[k]=B.mesh('tree',0); return _M[k]
def pole():
    if '_pole' in _M: return _M['_pole']
    B=Build(); C=mat('#a9a9a4',.9); K=mat('#2b2d30',.7); B.cyl((0,0,0),(0,0,8.6),.16,C,14,.1); [B.box((0,0,z),(1.7,.09,.1),K) for z in(8.2,7.5)]; [B.cyl((x,0,z),(x,0,z+.18),.045,mat('#7d4a35',.4),8) for z in(8.25,7.55) for x in(-.75,-.4,.4,.75)]; B.box((.0,-.2,5.4),(.45,.25,.6),mat('#b9bdc1',.5)); B.cyl((0,0,6.4),(-1.9,0,7.1),.04,K,8); B.box((-2.1,0,7.13),(.6,.2,.09),mat('#dfe3e6',.4)); _M['_pole']=B.mesh('pole'); return _M['_pole']
def wires(pts,xs=(-.75,-.4,.4,.75),zs=(8.43,7.73)):
    B=Build(); K=mat('#151617',.7)
    for a,b in zip(pts,pts[1:]):
        for z in zs:
            for x in xs:
                P=[Vector((a[0]+(b[0]-a[0])*t+x,a[1]+(b[1]-a[1])*t,z-.5*4*t*(1-t)*(1+.2*x))) for t in np.linspace(0,1,9)]
                for p,q in zip(P,P[1:]): B.cyl(p,q,.014,K,5,cap=False)
    return obj(B.mesh('wires'))
# ---------- khung cảnh, ánh sáng ----------
def setup(W=720,H=1280,spp=8,sun=(52,-130),strength=5.2,sky=2.6):
    bpy.ops.wm.read_factory_settings(use_empty=True); _M.clear(); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=False; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transparent_max_bounces=4; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=3; c.use_fast_gi=True; c.fast_gi_method='REPLACE'; c.ao_bounces_render=1; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_prefilter='FAST'; s.render.use_persistent_data=True; s.render.resolution_x=W; s.render.resolution_y=H; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95
    s.view_settings.view_transform='Khronos PBR Neutral'; s.view_settings.exposure=0
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; t=nt.nodes.new('ShaderNodeTexSky'); t.sky_type='HOSEK_WILKIE'; el,az=map(math.radians,sun); d=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))); t.sun_direction=d; t.turbidity=2.6; t.ground_albedo=.35; nt.links.new(t.outputs[0],nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value=sky
    l=bpy.data.lights.new('sun','SUN'); l.energy=strength; l.angle=math.radians(1.4); l.color=(1,.95,.87); o=bpy.data.objects.new('sun',l); s.collection.objects.link(o); o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    w.light_settings.distance=8; cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); s.collection.objects.link(cam); s.camera=cam; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.clip_end=900; return s,cam
def look(cam,p,t,fov=48): cam.location=p; cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.data.angle=math.radians(fov)
from xehoi import Car,_wheel                                        # xe hơi dựng theo mặt cong thật (thay lớp Car cũ ở trên)
from nguoi import Person                                            # người đúng giải phẫu (thay lớp Person cũ ở trên)
