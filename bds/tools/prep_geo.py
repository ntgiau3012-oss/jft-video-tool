"""Dựng dữ liệu 3D cho 1 tuyến: python3 prep_geo.py GEO_DIR OUT_DIR
GEO_DIR: route.json + *.parquet (Overture) + sat.png (Sentinel-2). OUT_DIR: bin/json/jpg cho engine.js"""
import os, sys, json, math, collections, numpy as np, pyarrow.parquet as pq, shapely, mapbox_earcut as ec
from shapely.geometry import LineString, Point, box, mapping
from PIL import Image, ImageEnhance
G,O=sys.argv[1:3]; EPJ=json.load(open(sys.argv[3])) if len(sys.argv)>3 else {}; rng=np.random.default_rng(7)
SB=tuple(json.load(open(sys.argv[4]))["bbox"]) if len(sys.argv)>4 else (106.28,10.74,106.72,11.12)
R=6378137; m=lambda lon,lat:(math.radians(lon)*R, math.log(math.tan(math.pi/4+math.radians(lat)/2))*R)
rt=json.load(open(G+'/route.json')); lon0,lat0=rt[len(rt)//2]; K=math.cos(math.radians(lat0)); X0,Y0=m(lon0,lat0)
def tr(c):
    c=np.asarray(c,float).reshape(-1,2); x=np.radians(c[:,0])*R; y=np.log(np.tan(np.pi/4+np.radians(c[:,1])/2))*R
    return np.stack([(x-X0)*K,(y-Y0)*K],1)
loc=lambda g:shapely.transform(g,tr)
route=LineString(tr(rt)); route=LineString([route.interpolate(d) for d in np.arange(0,route.length,20)])
json.dump({'lon0':lon0,'lat0':lat0,'K':K,'X0':X0,'Y0':Y0,'route':np.round(route.coords,1).tolist(),
  'sat':[*tr([SB[0],SB[1]])[0],*tr([SB[2],SB[3]])[0]]},open(O+'/geo.json','w'))
corr=route.buffer(950); L=route.length; NC=int(L//1000)+1
def rd(n): 
    t=pq.read_table(f'{G}/{n}.parquet'); g=shapely.from_wkb(np.array(t['geometry'].to_pylist(),object)); return t,g
def prop(p):
    if p['type']=='lots':
        w=max(p.get('w') or 0,sum(l['w'] for l in p['lots'])+90);D=max(l['d'] for l in p['lots'])+p.get('back',34)+p.get('road',8)+40
        if p.get('geo'):
            c=tr([p['geo']])[0];a=math.radians(p.get('az',0));f=np.array([math.sin(a),math.cos(a)]);n=np.array([f[1],-f[0]]);W2,D2=w/2+4,D/2+4
            return shapely.Polygon([c+n*W2+f*D2,c-n*W2+f*D2,c-n*W2-f*D2,c+n*W2-f*D2])
        p={**p,'w':D,'d':w}
    a=np.array(route.interpolate(p['km']*1000-25).coords[0]);b=np.array(route.interpolate(p['km']*1000+25).coords[0]);d=(b-a)/np.linalg.norm(b-a);n=np.array([d[1],-d[0]]);c=(a+b)/2+n*p['off'];w,h=p['w']/2+8,p['d']/2+8
    return shapely.Polygon([c+n*w+d*h,c-n*w+d*h,c-n*w-d*h,c+n*w-d*h])
clear=shapely.union_all([prop(p) for p in EPJ.get('props',[])]) if EPJ.get('props') else shapely.Point(1e9,1e9)
LIGHT=len(sys.argv)>4 and json.load(open(sys.argv[4])).get('light')
if LIGHT:  # tập chỉ dùng bản đồ: bỏ nhà, đường, cây 3D
    for n in [f'b{i}' for i in range(NC)]+['roads','trees']: open(f'{O}/{n}.bin','wb').write(np.uint32([0]).tobytes())
im=Image.open(G+'/sat.png').convert('RGB'); Ww,Hh=im.size; sb=json.load(open(O+'/geo.json'))['sat']
# --- nhà ---
if not LIGHT:
    t,g=rd('bld'); b=shapely.bounds(g); q=shapely.bounds(shapely.from_wkt(json.dumps(0)) if 0 else LineString(rt).buffer(.01))
    s=np.where((b[:,0]>q[0])&(b[:,2]<q[2])&(b[:,1]>q[1])&(b[:,3]<q[3]))[0]; g=shapely.transform(g[s],tr)
    H=t['height'].to_numpy(zero_copy_only=False)[s]; shapely.prepare(corr); c=shapely.centroid(g); k=shapely.contains(corr,c)&(shapely.area(g)>14); g=g[k];H=H[k];c=c[k]
    D=shapely.line_locate_point(route,c); off=shapely.distance(route,g); print('nhà',len(g))
    k=(off>21)&~shapely.intersects(clear,g); g,H,c,D=g[k],H[k],c[k],D[k]
    SM=np.array([[146,96,80],[128,84,70],[160,118,98],[128,122,116],[158,152,144],[196,192,184],[112,104,98],[92,118,146],[176,150,120],[98,128,112]]);WS=np.array([.17,.12,.1,.16,.14,.1,.1,.05,.04,.02]);WS/=WS.sum()
    BG=np.array([[214,220,224],[186,196,204],[92,132,176],[120,156,190],[150,160,168],[204,196,184]])
    def extr(P,h,col,wall,V,C):
        """P: Nx2 CCW ring"""
        n=len(P); tri=ec.triangulate_float64(P,np.array([n],np.uint32)); r=P[tri]; V.append(np.column_stack([r,np.full(len(r),h)])); C.append(np.tile(col,(len(r),1)))
        a=P;bb=np.roll(P,-1,0);z0=np.zeros(n);z1=np.full(n,h)
        q=np.stack([np.column_stack(v) for v in((a,z0),(bb,z0),(bb,z1),(a,z0),(bb,z1),(a,z1))],1).reshape(-1,3); V.append(q); C.append(np.tile(wall,(len(q),1)))
    def gable(g,h,col,wall,V,C):
        r=g.minimum_rotated_rectangle; P=np.array(r.exterior.coords)[:4]
        if np.linalg.norm(P[0]-P[1])<np.linalg.norm(P[1]-P[2]): P=np.roll(P,-1,0)
        if shapely.LinearRing(P).is_ccw is False: P=P[::-1]; 
        if np.linalg.norm(P[0]-P[1])<np.linalg.norm(P[1]-P[2]): P=np.roll(P,-1,0)
        w=np.linalg.norm(P[1]-P[2]); e=h+min(w*.16,5); m1=(P[1]+P[2])/2; m2=(P[3]+P[0])/2
        A,B,Cc,Dd=[np.append(p,h) for p in P]; M1=np.append(m1,e);M2=np.append(m2,e)
        V.append(np.array([A,B,M1,A,M1,M2, Cc,Dd,M2,Cc,M2,M1])); C.append(np.vstack([np.tile(col,(6,1)),np.tile(np.array(col)*.9,(6,1))]))
        V.append(np.array([B,Cc,M1,Dd,A,M2])); C.append(np.tile(wall,(6,1)))
        for a,b2 in((A,B),(B,Cc),(Cc,Dd),(Dd,A)):
            a0=a*[1,1,0];b0=b2*[1,1,0]; V.append(np.array([a0,b0,b2,a0,b2,a])); C.append(np.tile(wall,(6,1)))
    idx=collections.defaultdict(list)
    for i,d in enumerate(D): idx[int(d//1000)].append(i)
    tot=0
    for ch in range(NC):
        V,C=[],[]
        for i in idx[ch]:
            p=g[i]; 
            if p.geom_type!='Polygon': continue
            A=p.area; p=shapely.simplify(p,.8); big=A>1200; h=H[i]
            if not h or h!=h: h=rng.uniform(8,13) if big else rng.choice([4,4.5,5,7.5,8,11,14],p=[.22,.2,.18,.18,.12,.07,.03])
            col=(BG[rng.integers(6)] if big else SM[rng.choice(10,p=WS)])*rng.uniform(.88,1.08); wall=np.array([186,180,170])*rng.uniform(.72,1) if not big else np.array([176,184,190])*rng.uniform(.8,1)
            rect=A/max(1,p.minimum_rotated_rectangle.area)>.86
            P=np.array(p.exterior.coords)[:-1]
            if not p.exterior.is_ccw: P=P[::-1]
            if len(P)<3: continue
            try: gable(p,h,col,wall,V,C) if rect and (big or h<6) else extr(P,h,col,wall,V,C)
            except Exception: pass
        if not V: open(f'{O}/b{ch}.bin','wb').write(np.uint32([0]).tobytes()); continue
        V=np.concatenate(V).astype(np.float32); C=np.clip(np.concatenate(C),0,255).astype(np.uint8); tot+=len(V)
        V=V[:,[0,2,1]]*[1,1,-1]; open(f'{O}/b{ch}.bin','wb').write(np.uint32([len(V)]).tobytes()+V.astype(np.float32).tobytes()+C.tobytes())
    print('đỉnh',tot)
    # --- đường (dải nhựa) ---
    t,g=rd('allroads'); cl=np.array([x or '' for x in t['class'].to_pylist()]); b=shapely.bounds(g); k=shapely.intersects(box(*q),g); g=shapely.transform(g[k],tr);cl=cl[k]
    k=shapely.intersects(corr,g); g=shapely.intersection(g[k],corr);cl=cl[k]
    W=dict(motorway=15,trunk=13,primary=11,secondary=9,tertiary=8,residential=5.5,unclassified=5.5,living_street=4.5,service=4)
    RV,RC=[],[]; big=[]
    for p,c0 in zip(g,cl):
        if c0 not in W: continue
        for ln in getattr(p,'geoms',[p]):
            if ln.geom_type!='LineString' or ln.length<4: continue
            P=np.array(ln.simplify(.5).coords); dv=np.gradient(P,axis=0); n=np.stack([-dv[:,1],dv[:,0]],1)/np.maximum(np.linalg.norm(dv,axis=1),1e-6)[:,None]; w=W[c0]/2
            a,b_=P+n*w,P-n*w; z=.25 if w<4 else .45 if w<6 else .6
            q_=np.stack([a[:-1],b_[:-1],b_[1:],a[:-1],b_[1:],a[1:]],1).reshape(-1,2); RV.append(np.column_stack([q_[:,0],np.full(len(q_),z),-q_[:,1]])); RC.append(np.tile([84,86,90] if w>4 else [118,114,108],(len(q_),1)))
    V=np.concatenate(RV);C=np.concatenate(RC); open(O+'/roads.bin','wb').write(np.uint32([len(V)]).tobytes()+V.astype(np.float32).tobytes()+C.astype(np.uint8).tobytes()); print('đường',len(V))
    # --- cây: rải theo điểm xanh trên ảnh vệ tinh ---
    a=np.asarray(im).astype(float); Hh,Ww=a.shape[:2]; sb=json.load(open(O+'/geo.json'))['sat']
    TC=json.load(open(sys.argv[4])).get('trees',{}) if len(sys.argv)>4 else {}; N=TC.get('n',620000); s_=rng.uniform(0,L,N); o=rng.uniform(-900,900,N)
    if TC.get('near'): o=np.where(rng.uniform(0,1,N)<TC.get('share',.6),rng.uniform(-TC['near'],TC['near'],N),o)  # rừng dày sát tuyến
    rc=np.array(route.coords); i=np.clip((s_/20).astype(int),0,len(rc)-2); d=rc[i+1]-rc[i]; d/=np.linalg.norm(d,axis=1)[:,None]
    P=rc[i]+d*(s_%20)[:,None]+np.stack([-d[:,1],d[:,0]],1)*o[:,None]
    u=((P[:,0]-sb[0])/(sb[2]-sb[0])*Ww).astype(int); v=((sb[3]-P[:,1])/(sb[3]-sb[1])*Hh).astype(int); ok=(u>0)&(u<Ww)&(v>0)&(v<Hh); px=a[np.clip(v,0,Hh-1),np.clip(u,0,Ww-1)]
    ex=px[:,1]-(px[:,0]+px[:,2])/2; k=ok&(np.abs(o)>28)&(rng.uniform(0,1,N)<np.clip((ex-1)/14,0.05,1)*.8)&~shapely.contains_xy(clear,P[:,0],P[:,1]); P=P[k];s_=s_[k]
    if TC.get('near') and os.path.exists(G+'/water.parquet'):  # không trồng cây trên mặt nước, mặt đường
        t_,gw=rd('water'); gw=np.array([p for p in shapely.make_valid(shapely.transform(gw,tr)) if p.area>200],object); hit=np.unique(shapely.STRtree(gw).query(shapely.points(P),'intersects')[0]); hr=np.unique(shapely.STRtree(shapely.buffer(g,9)).query(shapely.points(P),'intersects')[0]); kk=np.ones(len(P),bool);kk[hit]=0;kk[hr]=0;P=P[kk];s_=s_[kk]
    tb=shapely.STRtree(shapely.buffer(c,6)); hit=np.unique(tb.query(shapely.points(P),'intersects')[0]); kk=np.ones(len(P),bool);kk[hit]=0;P=P[kk];s_=s_[kk]; oo=np.argsort(s_);P=np.column_stack([P[oo],s_[oo]]); print('cây',len(P))
    open(O+'/trees.bin','wb').write(np.uint32([len(P)]).tobytes()+P.astype(np.float32).tobytes())
    # --- mặt nước (Overture base/water), cắt theo hành lang ---
    if os.path.exists(G+'/water.parquet'):
        t,g=rd('water'); g=[p for p in shapely.transform(g,tr) if p.geom_type in('Polygon','MultiPolygon')]; big=route.buffer(3200); V=[]
        for p in g:
            if not p.is_valid: p=shapely.make_valid(p)
            if not p.intersects(big): continue
            p=shapely.intersection(p,big).simplify(1.5)
            for q in getattr(p,'geoms',[p]):
                if q.geom_type!='Polygon' or q.area<300: continue
                R_=[np.array(r.coords)[:-1] for r in [q.exterior,*q.interiors]]; P=np.concatenate(R_); k=ec.triangulate_float64(P,np.cumsum([len(r) for r in R_]).astype(np.uint32)); a=P[k]; V.append(np.column_stack([a[:,0],np.full(len(a),.12),-a[:,1]]))
        V=np.concatenate(V).astype(np.float32); open(O+'/water.bin','wb').write(np.uint32([len(V)]).tobytes()+V.tobytes()); print('nước',len(V))
# --- ranh giới, KCN ---
t,g=rd('div'); D={}
for x,p in zip(t.to_pylist(),g):
    n=x['names']['primary']
    if x['class']=='land' and (x['subtype']=='locality' or n=='Tỉnh Tây Ninh'):
        if n=='Tỉnh Tây Ninh': p=shapely.intersection(p,box(SB[0]-.3,SB[1]-.3,SB[2]+.3,SB[3]+.3))
        p=loc(p).simplify(15); p=max(getattr(p,'geoms',[p]),key=lambda z:z.area); D[n]=np.round(p.exterior.coords,0).tolist()
t,g=rd('landuse') if not LIGHT else (None,[])
for x,p in zip(t.to_pylist() if t else [],g):
    n=(x['names'] or {}).get('primary')
    if n and x['class']=='industrial': p=loc(p).simplify(5); p=max(getattr(p,'geoms',[p]),key=lambda z:z.area); D[n]=np.round(p.exterior.coords,0).tolist()
json.dump(D,open(O+'/areas.json','w'),ensure_ascii=False)
# --- ảnh vệ tinh ---
im=ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.12)).enhance(1.05); im.resize((4096,4096),Image.LANCZOS).save(O+'/sat.jpg',quality=93)
# ảnh nét hơn cho hành lang tuyến
bx=route.buffer(3500).bounds; bx=[max(bx[0],sb[0]),max(bx[1],sb[1]),min(bx[2],sb[2]),min(bx[3],sb[3])]; cr=im.crop((int((bx[0]-sb[0])/(sb[2]-sb[0])*Ww),int((sb[3]-bx[3])/(sb[3]-sb[1])*Hh),int((bx[2]-sb[0])/(sb[2]-sb[0])*Ww),int((sb[3]-bx[1])/(sb[3]-sb[1])*Hh)))
cr.resize((8192,8192),Image.BICUBIC).save(O+'/sat_hi.jpg',quality=90); j=json.load(open(O+'/geo.json')); j['sat_hi']=bx; json.dump(j,open(O+'/geo.json','w'))
