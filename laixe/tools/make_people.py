"""python3 -I tools/make_people.py THƯ_MỤC_ara3d-data/assets : dựng dữ liệu người từ gói npm ara3d-data (MakeHuman, CC0) -> laixe/nguoi/*.npz + ảnh vân. Chỉ đọc dữ liệu, không chạy mã của gói. Chạy một lần, kết quả đã nằm trong kho."""
import sys,os,gzip,json,struct,numpy as np
from PIL import Image
A=sys.argv[1]; OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'nguoi'); TY={'Uint32Array':'<u4','Float32Array':'<f4','Uint8Array':'u1','Uint16Array':'<u2'}
def rd(f):
    b=gzip.decompress(open(f'{A}/{f}','rb').read()); n=struct.unpack('<I',b[4:8])[0]; h=json.loads(b[8:8+n]); o=8+n; return h['meta'],{a['name']:np.frombuffer(b,TY[a['type']],a['length'],o+a['offset']) for a in h['arrays']}
BM,BA=rd('base.pack'); TM,TA=rd('targets.pack'); P0=BA['positions'].reshape(-1,3).astype(float); NV=len(P0)
i16=lambda n:(TA[n+'lo'].astype(np.uint16)|(TA[n+'hi'].astype(np.uint16)<<8))
def target(n):
    o,c,k=TM['targets'][n][:3]; ix=TA['idx'][o:o+c].astype(int); D=np.zeros((NV,3)); v=np.stack([i16(a)[o:o+c].astype(np.int16) for a in'xyz'],1).astype(float)*k; D[ix]=v; return D
def than(gt,tuoi='young',can=None,cao=0,them={}):
    """gt male|female; can: minweight|averageweight|maxweight với hệ số; cao -1..1"""
    m='macrodetails/'; P=P0+target(f'{m}asian-{gt}-{tuoi}'); w=can or {'averageweight':1}
    for k,q in w.items(): P+=q*target(f'{m}universal-{gt}-{tuoi}-averagemuscle-{k}'); P+=.55*q*target(f'{m}proportions/{gt}-{tuoi}-averagemuscle-{k}-idealproportions'); P+=abs(cao)*q*target(f'{m}height/{gt}-{tuoi}-averagemuscle-{k}-{"max" if cao>0 else "min"}height')
    for k,q in them.items(): P+=q*target(k)
    return P
# ---- xương rút gọn: gộp xương mặt vào đầu, ngón chân vào bàn chân, xương bàn tay vào cổ tay
par={b['name']:b['parent'] for b in BM['bones']}; names=[b['name'] for b in BM['bones']]
KEEP=['root','spine05','spine04','spine03','spine02','spine01','neck01','head']+[f'{n}.{s}' for s in'LR' for n in(['clavicle','shoulder01','upperarm01','upperarm02','lowerarm01','lowerarm02','wrist','upperleg01','upperleg02','lowerleg01','lowerleg02','foot']+[f'finger{i}-{j}' for i in range(1,6) for j in(1,2,3)])]
def gop(n):
    while n not in KEEP: n={'neck02':'neck01','neck03':'neck01'}.get(n) or par[n] or 'root'
    return n
GI=np.array([KEEP.index(gop(n)) for n in names]); W=np.zeros((NV,len(KEEP)),'f'); r=np.repeat(np.arange(NV),np.diff(BA['wOff'].astype(int))); np.add.at(W,(r,GI[BA['wBone']]),BA['wVal']); W/=W.sum(1,keepdims=True)+1e-9
CHA=[-1 if k=='root' else KEEP.index(gop(par[k])) for k in KEEP]; DOI=np.array([[-1,0,0],[0,0,1],[0,1,0]],float)*.1                # đề-xi-mét, y lên, mặt về z -> mét, z lên, mặt về y
def lap(fs,fv): e=np.cumsum(fs); return [fv[a:b] for a,b in zip(np.r_[0,e[:-1]],e)]
def proxy(f,P):
    m,a=rd('proxies/'+f+'.pack'); R=a['refs'].reshape(-1,3).astype(int); w=a['weights'].reshape(-1,3).astype(float); o=a['offsets'].reshape(-1,3).astype(float); sc=np.array([abs(P[i,k]-P[j,k])/d for k,(i,j,d) in enumerate(m['scale'])]) if m.get('scale') else np.ones(3)
    q=(P[R]*w[...,None]).sum(1)+o*sc; ww=(W[R]*np.abs(w)[...,None]).sum(1); ww/=ww.sum(1,keepdims=True)+1e-9; return m,q,ww,lap(a['faceSizes'],a['faceVerts'].astype(int)),lap(a['faceSizes'],a['faceUVs'].astype(int)),a['uvs'].reshape(-1,2),a['deleteVerts'].astype(int)
def xuat(ten,P,ao,giay,toc,may='eyebrow006',mi='eyelashes01',khop=None):
    """khop: hệ số thu phóng cả người để đúng chiều cao (mét)"""
    D={}; xoa=set(); parts=[]
    for loai,f in(('ao','outfit_'+ao),('giay','shoes_'+giay),('toc','hair_'+toc),('may','eyebrows_'+may),('mi','eyelashes_'+mi),('mat','eyes_high-poly')):
        m,q,ww,F,U,uv,xo=proxy(f,P); parts.append((loai,q,ww,F,U,uv)); xoa|=set(xo.tolist()) if loai in('ao','giay') else set()
    fv=BA['faceVerts'].astype(int).reshape(-1,4); fu=BA['faceUVs'].astype(int).reshape(-1,4); ok=np.array([not any(v in xoa for v in f) for f in fv]); parts.insert(0,('da',P,W,[f for f,k in zip(fv,ok) if k],[f for f,k in zip(fu,ok) if k],BA['uvs'].reshape(-1,2)))
    allq=np.concatenate([p[1][np.unique(np.concatenate(p[3]))] for p in parts]); z0,z1=allq[:,1].min(),allq[:,1].max(); k=(khop/((z1-z0)*.1)) if khop else 1; cv=lambda q:(q-[0,z0,0])@DOI.T*k
    J=np.array([cv(P[BM['joints'][n+'____head']].mean(0)) for n in KEEP]); JT=np.array([cv(P[BM['joints'][n+'____tail']].mean(0)) for n in KEEP]); D['J'],D['JT']=J.astype('f'),JT.astype('f')
    for n,q,ww,F,U,uv in parts:
        ix=np.unique(np.concatenate(F)); mp=np.zeros(len(q),int); mp[ix]=np.arange(len(ix)); sz=np.array([len(f) if f[-1]!=f[0] else len(f)-1 for f in F]); F=[mp[f[:s]] for f,s in zip(F,sz)]; U=[u[:s] for u,s in zip(U,sz)]
        D[n+'_v']=cv(q[ix]).astype('f'); D[n+'_w']=(ww[ix]*255+.5).astype('u1'); D[n+'_s']=sz.astype('u1'); D[n+'_f']=np.concatenate(F).astype('u2'); D[n+'_u']=uv[np.concatenate(U)].astype('f2')
    np.savez_compressed(f'{OUT}/{ten}.npz',**D); h=(D['da_v'][:,2].max()); print(ten,'cao',round(float((z1-z0)*.1*k),3),'hệ số',round(k,3),{p[0]:len(D[p[0]+'_v']) for p in parts},os.path.getsize(f'{OUT}/{ten}.npz')//1024,'KB')
def anh(src,dst,n=1024,fn=None,q=88):
    i=Image.open(f'{A}/textures/{src}'); i=i.convert('RGBA' if dst.endswith('png') else 'RGB').resize((n,n),Image.LANCZOS); i=fn(i) if fn else i; i.save(f'{OUT}/{dst}',quality=q)
def den(k):                                                          # nhuộm tóc đen tự nhiên
    def f(i): a=np.array(i).astype(float); l=a[...,:3].mean(-1,keepdims=True); l=l/max(1,np.percentile(l[a[...,3]>60],90)); a[...,:3]=np.clip(l,0,1.3)*np.array([46,38,34])*k; return Image.fromarray(a.clip(0,255).astype('u1'))
    return f
os.makedirs(OUT,exist_ok=True); open(OUT+'/_xuong.json','w').write(json.dumps({'ten':KEEP,'cha':CHA}))
xuat('nam',than('male',can={'averageweight':1}),'male_casualsuit06','shoes06','short02',khop=1.70)
xuat('nam2',than('male',can={'averageweight':.5,'maxweight':.5}),'male_casualsuit02','shoes04','short04','eyebrow006',khop=1.68)
xuat('nu',than('female',can={'averageweight':1}),'female_casualsuit01','shoes05','ponytail01','eyebrow001','eyelashes03',khop=1.58)
xuat('embe',than('male',can={'averageweight':.6,'minweight':.4},cao=-.6),'male_casualsuit04','shoes05','short02',khop=1.34)
for g in('male','female'): anh(f'skin_young_asian_{g}.jpg',f'da_{g}.jpg',2048)
anh('hair_short02.png','toc_nam.png',1024,den(1)); anh('hair_short04.png','toc_nam2.png',1024,den(1)); anh('hair_ponytail01.png','toc_nu.png',1024,den(1))
for a,b in(('male_casualsuit06','nam'),('male_casualsuit02','nam2'),('female_casualsuit01','nu'),('male_casualsuit04','embe')): anh(f'outfit_{a}_solid.jpg',f'ao_{b}.jpg'); anh(f'outfit_{a}_normal.jpg',f'ao_{b}_n.jpg')
for a in('04','05'): anh(f'outfit_shoes{a}.jpg',f'giay{a}.jpg',512)
anh('eyebrows_eyebrow006.png','may_nam.png',256,den(.7)); anh('eyebrows_eyebrow006.png','may_nam2.png',256,den(.7)); anh('eyebrows_eyebrow001.png','may_nu.png',256,den(.7)); anh('eyelashes_eyelashes01.png','mi.png',256,den(.4)); anh('eyes_darkbrown.png','mat.png',512)
