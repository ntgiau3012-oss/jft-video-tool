"""Dữ liệu cảnh cầu 3D: python3 prep_bridge.py GEO_DIR OUT.json
GEO_DIR/{allroads,water,infra,bldx,lu}.parquet (Overture). Trục cục bộ (mét): x dọc nhịp chính (− bờ Sài Gòn, + bờ Thủ Thiêm), z ngang (+ phía hạ lưu), gốc giữa nhịp chính."""
import sys,json,math,numpy as np,shapely,pyarrow.parquet as pq
from shapely.geometry import box,LineString,Point
G,O=sys.argv[1:3];A,B=(106.7075463,10.7741011),(106.7090679,10.7740039);o=[(A[i]+B[i])/2 for i in(0,1)]
mx=111320*math.cos(math.radians(o[1]));my=110600;d=np.array([(B[0]-A[0])*mx,(B[1]-A[1])*my]);d/=np.linalg.norm(d)
def f(c):
    c=np.asarray(c)[:,:2];e=(c[:,0]-o[0])*mx;n=(c[:,1]-o[1])*my;return np.stack([e*d[0]+n*d[1],e*d[1]-n*d[0]],1)
def rd(n):
    t=pq.read_table(f'{G}/{n}.parquet').to_pylist()
    for x in t: x['g']=shapely.transform(shapely.from_wkb(x['geometry']),f);x['n']=(x['names'] or {}).get('primary') or '' if 'names' in x else ''
    return t
r=lambda c:np.round(np.asarray(c),1).tolist();view=box(-2100,-2300,2100,1900);near=box(-900,-1100,900,900);J={'o':o,'d':d.tolist()}
W=[x['g'] for x in rd('water') if x['g'].geom_type in('Polygon','MultiPolygon') and x['g'].area>4000];w=shapely.make_valid(shapely.union_all([shapely.make_valid(g) for g in W])).intersection(view)
polys=lambda g:[p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon'];ring=lambda p:[r(p.exterior.coords)]+[r(i.coords) for i in p.interiors]
J['water']=[ring(p.simplify(1)) for p in polys(w) if p.area>3000];J['land']=[ring(p.simplify(1)) for p in polys(view.difference(w))]
b=[]
for x in rd('bldx'):
    g=x['g']
    if g.geom_type!='Polygon' or g.area<50 or not view.contains(g.centroid):continue
    D=g.centroid.distance(Point(0,-300));h=x['height'] or (x['num_floors'] or 0)*3.5 or (9+(g.area%7)*1.8 if g.area<900 else 16)
    if h<30 and D>1100:continue
    p=g.simplify(1.2);
    if p.geom_type!='Polygon' or len(p.exterior.coords)<4:continue
    b.append([r(shapely.geometry.polygon.orient(p).exterior.coords)[:-1],round(h,1),x['n']])
J['b']=b;print('nhà',len(b),[(n,h) for _,h,n in b if h>150])
RW=dict(motorway=15,trunk=14,primary=13,secondary=11,tertiary=9,residential=6.5,unclassified=6,living_street=5);J['roads']=[];J['foot']=[]
for x in rd('allroads'):
    g=x['g']
    if g.geom_type!='LineString':continue
    if x['n']=='Cầu đi bộ':J['foot'].append(r(g.coords));continue
    if x['class'] in RW and g.intersects(near):
        q=g.intersection(near)
        if 'Hầm' in x['n'] or 'Cầu Ba Son' in x['n']:continue
        for l in getattr(q,'geoms',[q]):
            l=l.difference(w.buffer(-12)) if x['n'].startswith('Hầm') else l
            for m in getattr(l,'geoms',[l]):
                if m.geom_type=='LineString' and m.length>5:J['roads'].append([RW[x['class']],r(m.simplify(.4).coords)])
J['green']=[ring(p.simplify(1)) for x in rd('lu') if x['class'] in('park','garden','grass','golf_course','recreation_ground','village_green') for p in polys(shapely.make_valid(x['g']).intersection(near).difference(w)) if p.area>200]
J['pier']=[ring(p) for x in rd('infra') if x['class']=='pier' for p in polys(x['g']) if near.contains(p)]
J['bason']=[r(x['g'].coords) for x in rd('allroads') if x['n']=='Cầu Ba Son' and x['g'].geom_type=='LineString']
json.dump(J,open(O,'w'));print({k:len(v) for k,v in J.items()});print(json.dumps(J['foot']));print('dài',[round(LineString(l).length) for l in J['foot']])
rv=max(w.geoms,key=lambda p:p.area) if hasattr(w,'geoms') else w;print('sông cắt trục',LineString([(-300,0),(300,0)]).intersection(rv).bounds)
