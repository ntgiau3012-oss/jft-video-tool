"""Đặt khu TOD GIẢ ĐỊNH quanh ga lên quỹ đất trống có thật: python3 tools/prep_tod.py GEO_DIR OUT_DIR EPISODE.json GEO.json
Tệp tập có "tod":[{"st":"S11","core":[26,34],"mid":[12,18],"low":[4,6]}] (số tầng minh họa cho lõi 300 m / 600 m / 1.000 m).
Ô đất chỉ được chọn khi không đè nhà hiện hữu, đường và sông rạch (Overture). Sinh OUT_DIR/tod.json. Đây là mô phỏng, không phải đồ án."""
import sys,json,os,math,numpy as np,pyarrow.parquet as pq,shapely
from shapely.geometry import LineString,Polygon
G,O,EPF,GF=sys.argv[1:5];EP=json.load(open(EPF));C=json.load(open(GF));rng=np.random.default_rng(11);W=f'{G}/water.parquet'
if not os.path.exists(W):
    import pyarrow.dataset as ds,pyarrow.fs as fs,pyarrow.compute as pc
    CA=os.environ.get('SSL_CERT_FILE');s3=fs.S3FileSystem(anonymous=True,region='us-west-2',**({'proxy_options':os.environ['HTTPS_PROXY']} if os.environ.get('HTTPS_PROXY') else {}),**({'tls_ca_file_path':CA} if CA else {}));F=pc.field;B=C['bbox']
    pq.write_table(ds.dataset(f"overturemaps-us-west-2/release/{C['overture']}/theme=base/type=water/",filesystem=s3,format='parquet').to_table(columns=['class','geometry'],filter=(F('bbox','xmin')<B[2])&(F('bbox','xmax')>B[0])&(F('bbox','ymin')<B[3])&(F('bbox','ymax')>B[1])),W)
g=json.load(open(O+'/geo.json'));R=6378137
def tr(c):
    c=np.asarray(c,float).reshape(-1,2);return np.stack([(np.radians(c[:,0])*R-g['X0'])*g['K'],(np.log(np.tan(np.pi/4+np.radians(c[:,1])/2))*R-g['Y0'])*g['K']],1)
rt=LineString(g['route']);ST={s['id']:s['km'] for s in EP['stations']};ctr={t['st']:rt.interpolate(ST[t['st']]*1000) for t in EP['tod']}
inv=lambda x,y:(math.degrees((x/g['K']+g['X0'])/R),math.degrees(2*math.atan(math.exp((y/g['K']+g['Y0'])/R))-math.pi/2))
near=[]
for p in ctr.values():
    a,b=inv(p.x-1300,p.y-1300),inv(p.x+1300,p.y+1300);near.append(shapely.box(*a,*b))
zone=shapely.union_all(near);shapely.prepare(zone)
def load(n,cl=None):
    t=pq.read_table(f'{G}/{n}.parquet');q=shapely.from_wkb(np.array(t['geometry'].to_pylist(),object));k=shapely.intersects(zone,q);c=np.array([x or '' for x in t['class'].to_pylist()])[k];return shapely.transform(q[k],tr),c
bld,_=load('bld');rd,rc=load('allroads');wt,wc=load('water')
hw=dict(motorway=22,trunk=30,primary=16,secondary=12,tertiary=8,residential=5,unclassified=5,living_street=4)
k=np.array([c in hw for c in rc]);rd=shapely.buffer(rd[k],np.array([hw[c] for c in rc[k]]));wt=shapely.buffer(wt,np.where(shapely.get_dimensions(wt)==2,3,9))
bld=shapely.make_valid(bld);tb=shapely.STRtree(bld);tr_=shapely.STRtree(rd);tw=shapely.STRtree(wt)
PX,PZ=88,74;out={}
for t in EP['tod']:
    p=ctr[t['st']];km=ST[t['st']]*1000;a,b=np.array(rt.interpolate(km-120).coords[0]),np.array(rt.interpolate(km+120).coords[0]);d=(b-a)/np.linalg.norm(b-a);n=np.array([d[1],-d[0]]);c0=np.array([p.x,p.y]);L=[]
    def side(s,u0,v0):
        o=[]
        for i in range(-12,13):
            for j in range(13):
                u=u0+i*PX;v=s*(v0+PZ/2+j*PZ);r=math.hypot(u,v)
                if r>1000: continue
                c=c0+d*u+n*v;q=Polygon([c+d*x*PX/2+n*y*PZ/2 for x,y in((-1,-1),(1,-1),(1,1),(-1,1))])
                if rt.distance(q)<30 or len(tr_.query(q.buffer(-6),'intersects')) or len(tw.query(q,'intersects')): continue
                if sum(shapely.intersection(bld[z],q).area for z in tb.query(q,'intersects'))/q.area>.012: continue
                o.append([r,c,u,v])
        return o
    # dịch lưới ô để tận dụng quỹ đất trống sát ga
    for s in(-1,1): L+=max((side(s,u0,v0) for u0 in range(0,PX,22) for v0 in(34,50,66)),key=lambda o:sum(4 if z[0]<330 else 1.5 if z[0]<620 else 1 for z in o))
    L.sort(key=lambda z:z[0]);cells=[]
    for m,(r,c,u,v) in enumerate(L):
        z='core' if r<=330 else 'mid' if r<=620 else 'low';k='park' if m%6==3 else 'school' if m%17==9 else z
        lo,hi=t.get(z,{'core':[24,32],'mid':[12,18],'low':[4,6]}[z]);cells.append([round(c[0],1),round(-c[1],1),k,int(rng.integers(lo,hi+1)),int(rng.integers(lo,hi+1)),round(r),int(m)])
    out[t['st']]={'ry':math.atan2(d[0],-d[1]),'c':[round(p.x,1),round(-p.y,1)],'cells':cells};print(t['st'],len(cells),{k:sum(c[2]==k for c in cells) for k in('core','mid','low','park','school')})
json.dump(out,open(O+'/tod.json','w'))
