"""Tải dữ liệu mở cho 1 tuyến: python3 fetch_geo.py CONFIG.json GEO_DIR OUT_DIR
CONFIG: {"bbox":[tây,nam,đông,bắc],"start":[lon,lat],"end":[lon,lat],"roads":["Phan Văn Khải",...],
         "sat":["48/P/XS/2026/3/S2B_48PXS_20260317_0_L2A", ...], "light":true nếu tập chỉ dùng cảnh bản đồ + ảnh/clip thật}   (cảnh Sentinel-2 ít mây; cảnh sau đè cảnh trước)
Sinh GEO_DIR/*.parquet, route.json, sat.png và OUT_DIR/sat_w.jpg. Sau đó chạy prep_geo.py."""
import sys,os,json,math,heapq,collections,numpy as np
from concurrent.futures import ThreadPoolExecutor
C=json.load(open(sys.argv[1]));G,O=sys.argv[2:4];os.makedirs(G,exist_ok=True);os.makedirs(O,exist_ok=True)
import pyarrow.dataset as ds,pyarrow.fs as fs,pyarrow.compute as pc,pyarrow.parquet as pq,rasterio
from rasterio.warp import reproject,transform_bounds,Resampling
from rasterio.transform import from_bounds
from shapely import from_wkb
from shapely.geometry import LineString
from PIL import Image
CA=os.environ.get('SSL_CERT_FILE');B=C['bbox'];F=pc.field
s3=fs.S3FileSystem(anonymous=True,region='us-west-2',**({'proxy_options':os.environ['HTTPS_PROXY']} if os.environ.get('HTTPS_PROXY') else {}),**({'tls_ca_file_path':CA} if CA else {}))
REL=C.get('overture') or sorted(x.base_name for x in s3.get_file_info(fs.FileSelector('overturemaps-us-west-2/release')))[-1]
def q(n,th,ty,cols,w=None):
    f=(F('bbox','xmin')<B[2])&(F('bbox','xmax')>B[0])&(F('bbox','ymin')<B[3])&(F('bbox','ymax')>B[1])
    if w is not None: f=f&w
    t=ds.dataset(f'overturemaps-us-west-2/release/{REL}/theme={th}/type={ty}/',filesystem=s3,format='parquet').to_table(columns=cols,filter=f);pq.write_table(t,f'{G}/{n}.parquet');print(n,len(t),flush=True)
J=[('allroads','transportation','segment',['class','names','geometry'],F('subtype')=='road'),('landuse','base','land_use',['class','names','geometry'],F('class').isin(['industrial','residential','commercial'])),
('div','divisions','division_area',['subtype','class','names','geometry']),('bld','buildings','building',['height','num_floors','class','geometry']),('water','base','water',['class','subtype','names','geometry'])]
if C.get('light'): J=[J[0],J[2]]  # chỉ cần bản đồ, không dựng nhà 3D
J=[a for a in J if not os.path.exists(f'{G}/{a[0]}.parquet')]
with ThreadPoolExecutor(4) as ex: list(ex.map(lambda a:q(*a),J))
# --- dò tim tuyến theo trục đường ---
my=110.6;mx=111.32*math.cos(math.radians((B[1]+B[3])/2));d=lambda a,b:math.hypot((a[0]-b[0])*mx,(a[1]-b[1])*my);k=lambda p:(round(p[0],6),round(p[1],6));N=collections.defaultdict(list)
for x in pq.read_table(G+'/allroads.parquet').to_pylist():
    if x['class'] not in('motorway','trunk','primary','secondary'): continue
    n=(x['names'] or {}).get('primary') or '';w=1 if any(s in n for s in C['roads']) else 6;g=from_wkb(x['geometry'])
    if g.geom_type!='LineString': continue
    c=[k(p) for p in g.coords]
    for a,b in zip(c,c[1:]): N[a].append((b,d(a,b)*w));N[b].append((a,d(a,b)*w))
def trace(a,b,N):
    a,b=[min(N,key=lambda p:d(p,z)) for z in(a,b)];D={a:0};P={};Q=[(0,a)]
    while Q:
        c,u=heapq.heappop(Q)
        if u==b: break
        if c>D[u]: continue
        for v,w in N[u]:
            if c+w<D.get(v,9e9): D[v]=c+w;P[v]=u;heapq.heappush(Q,(c+w,v))
    o=[b]
    while o[-1]!=a:o.append(P[o[-1]])
    return o[::-1]
def sm(R,K):
    for _ in range(2): R=np.stack([np.convolve(np.pad(R[:,i],K//2,'reflect',reflect_type='odd'),np.ones(K)/K,'valid') for i in(0,1)],1)
    return R
if C.get('path'):
    # tuyến không bám đường: "path" gồm điểm [lon,lat] hoặc {"from","to"} (dò theo đường trong "roads"); "smooth": [[km, cửa sổ làm trơn (m)],...]
    o=[]
    for p in C['path']: o+=[tuple(p)] if isinstance(p,list) else trace(p['from'],p['to'],N)
    L=LineString([(p[0]*mx,p[1]*my) for p in o]);R=np.array([L.interpolate(i*.04).coords[0] for i in range(int(L.length/.04)+1)]);km=np.arange(len(R))*.04
    Z=C['smooth'];S=[sm(R,int(w/40)|1) for _,w in Z];W=np.array([np.interp(km,[z[0] for z in Z],np.eye(len(Z))[i]) for i in range(len(Z))]);R=sum(W[i][:,None]*S[i] for i in range(len(Z)));L=LineString(R)
else:
    L=LineString([(p[0]*mx,p[1]*my) for p in trace(C['start'],C['end'],N)]).simplify(.012);R=sm(np.array([L.interpolate(i*.04).coords[0] for i in range(int(L.length/.04)+1)]),9)
R/=[mx,my];json.dump(R.tolist(),open(G+'/route.json','w'));print('tuyến km',round(L.length,2))
# --- ảnh vệ tinh Sentinel-2 ---
def mosaic(bb,W,res,ov):
    b=transform_bounds(4326,3857,*bb);H=round(W*(b[3]-b[1])/(b[2]-b[0]));T=from_bounds(*b,W,H);o=np.zeros((3,H,W),np.uint8)
    for s in C['sat']:
        a=np.zeros_like(o)
        with rasterio.open(f'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/{s}/TCI.tif',**({'overview_level':ov} if ov is not None else {})) as r:
            for i in range(3): reproject(rasterio.band(r,i+1),a[i],dst_transform=T,dst_crs=3857,resampling=res)
        v=a.max(0)>3;o[:,v]=a[:,v]
    z=o.max(0)<8;o[:,z]=np.array([[52],[62],[44]]);return np.moveaxis(o,0,2)
if CA: os.environ['CURL_CA_BUNDLE']=CA
if not os.path.exists(G+'/sat.png'): Image.fromarray(mosaic(B,5000,Resampling.cubic,None)).save(G+'/sat.png')  # đã có thì dùng lại; đổi danh sách sat thì xóa tệp
cx,cy=(B[0]+B[2])/2,(B[1]+B[3])/2;wb=C.get('wide') or [cx-.47,cy-.5,cx+.47,cy+.5]
if not os.path.exists(O+'/sat_w.jpg'): Image.fromarray(mosaic(wb,4096,Resampling.average,0)).save(O+'/sat_w.jpg',quality=90)
la,lo=R[len(R)//2][1],R[len(R)//2][0];Re=6378137;kk=math.cos(math.radians(la));Y=lambda t:math.log(math.tan(math.pi/4+math.radians(t)/2))*Re
json.dump([v for p in((wb[0],wb[1]),(wb[2],wb[3])) for v in((math.radians(p[0])-math.radians(lo))*Re*kk,(Y(p[1])-Y(la))*kk)],open(O+'/sat_w.json','w'))
