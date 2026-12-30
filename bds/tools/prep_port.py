"""Mặt bằng cảng 3D: python3 prep_port.py PORT_DIR OUT_DIR
PORT_DIR: water/infra/land.parquet của Overture (theme base). Sinh OUT_DIR/port.json + port_mask.png (trắng = mặt nước).
Hệ trục cục bộ (mét): gốc ở đầu bắc mép bến, x+ ra luồng Cái Mép (đông), x- vào bãi (tây), z+ dọc bến về phía nam.
Vị trí cảng nắn theo sơ đồ kết nối của Portcoast (đối chiếu xã đảo Thạnh An, cù lao Phú Lợi), sai số cỡ 100–200 m."""
import sys,json,math,numpy as np,pyarrow.parquet as pq,shapely
from shapely.geometry import box,Polygon,Point
from shapely.ops import unary_union
from PIL import Image,ImageDraw,ImageFilter
G,O=sys.argv[1:3];OR=(106.99396,10.5091);TILT=math.radians(1.3);R=6378137;K=math.cos(math.radians(OR[1]))
Y=lambda a:np.log(np.tan(np.pi/4+np.radians(a)/2))*R
def tr(c):
    c=np.asarray(c,float).reshape(-1,2);e=np.radians(c[:,0]-OR[0])*R*K;s=-(Y(c[:,1])-Y(OR[1]))*K;a,b=math.cos(TILT),math.sin(TILT)
    return np.stack([e*a+s*b,-e*b+s*a],1)
def rd(n):
    t=pq.read_table(f'{G}/{n}.parquet').to_pylist();return[(x,shapely.transform(shapely.make_valid(shapely.from_wkb(x['geometry'])),tr)) for x in t]
W=[g for x,g in rd('water') if x['subtype'] in('river','ocean') and 'Polygon' in g.geom_type]
sea=unary_union([g.buffer(1) for g in W]);B=(-7000,-6500,6500,11500);sea=sea.intersection(box(*B))
isl=[g for x,g in rd('land') if x['class']=='island' and 'Polygon' in g.geom_type];isl=unary_union(isl).intersection(box(*B));sea=sea.difference(isl)
N=2048;sx,sy=N/(B[2]-B[0]),N/(B[3]-B[1]);im=Image.new('L',(N,N),0);d=ImageDraw.Draw(im)
f=lambda r:[((x-B[0])*sx,(y-B[1])*sy) for x,y in r.coords]
for p in getattr(sea,'geoms',[sea]):
    if p.geom_type!='Polygon':continue
    d.polygon(f(p.exterior),fill=255)
    for h in p.interiors:d.polygon(f(h),fill=0)
im.filter(ImageFilter.GaussianBlur(1.6)).save(O+'/port_mask.png')
rng=np.random.default_rng(5);PORT=box(-760,-170,70,7300);land=box(*B).difference(sea.buffer(4));shapely.prepare(land)
# cây: cù lao Phú Lợi (dày), bờ rừng ngập mặn phía tây và các cù lao gần
def scat(a,n,cond):
    P=np.column_stack([rng.uniform(a[0],a[2],n),rng.uniform(a[1],a[3],n)]);return P[cond(P)&~shapely.contains_xy(PORT,P[:,0],P[:,1])]
near=isl.intersection(box(-3500,-500,600,8500));shapely.prepare(near)
T1=scat(near.bounds,int((near.bounds[2]-near.bounds[0])*(near.bounds[3]-near.bounds[1])/110),lambda P:shapely.contains_xy(near,P[:,0],P[:,1]))
im2=Image.open(G+'/ndvi.png') if False else None
T2=scat((-4300,-2600,1200,5600),34000,lambda P:shapely.contains_xy(land,P[:,0],P[:,1]))
def line(g):
    r=g.minimum_rotated_rectangle;c=np.array(r.exterior.coords);a=c[1]-c[0];b=c[2]-c[1]
    if np.hypot(*a)<np.hypot(*b):a,b,c=b,a,np.roll(c[:-1],-1,0)
    m=(c[0]+b/2);return[*np.round(m,1).tolist(),*np.round(m+a,1).tolist(),round(float(np.hypot(*b)),1)]
P=[line(g) for x,g in rd('infra') if x['class']=='pier' and 'Polygon' in g.geom_type and g.area>4000 and box(400,-6000,6000,5200).contains(g.centroid)]
json.dump({'origin':OR,'tilt':TILT,'B':B,'trees':np.round(T1).astype(int).tolist(),'far':np.round(T2).astype(int).tolist(),'piers':P,'isl':[np.round(p.exterior.coords,0).tolist() for p in getattr(isl,'geoms',[isl]) if p.geom_type=='Polygon' and p.area>20000]},open(O+'/port.json','w'))
print('cây',len(T1),len(T2),'bến Cái Mép',len(P));[print(p) for p in P];print([[round(v) for v in p.bounds] for p in getattr(isl,'geoms',[isl])])
