"""Mặt bằng sân bay từ dữ liệu mở Overture: python3 prep_airport.py INFRA.parquet BUILDING.parquet OUT.json
Hệ trục cục bộ (mét): gốc giữa mặt trước nhà ga, x dọc nhà ga, z+ ra phía đường vào, z- ra phía đường băng.
Đang đặt mốc cho sân bay Long Thành (O, U); sân bay khác thì đổi gốc C, O và hướng trục U."""
import sys,json,math,numpy as np,pyarrow.parquet as pq,shapely
from shapely import from_wkb
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union,nearest_points
C=(107.04,10.7741);O=(89,-115);U=(-.593,.805);V=(.805,.593);K=111320*math.cos(math.radians(C[1]))
def f(p):
    x=(p[0]-C[0])*K-O[0];y=(p[1]-C[1])*110600-O[1];return(x*V[0]+y*V[1],-(x*U[0]+y*U[1]))
tr=lambda g:shapely.transform(g,lambda a:np.array([f(p) for p in a]))
I=[(x['class'],tr(from_wkb(x['geometry']))) for x in pq.read_table(sys.argv[1]).to_pylist() if x['subtype']=='airport']
tw=[g for c,g in I if c=='taxiway' and g.geom_type=='LineString'];rw=[g for c,g in I if c=='runway'];ap=unary_union([g for c,g in I if c=='apron']);bd=next(g for c,g in I if c=='international_airport')
gates=[g.coords[0] for c,g in I if c=='airport_gate'];B=[((x['names'] or {}).get('primary'),tr(from_wkb(x['geometry']))) for x in pq.read_table(sys.argv[2]).to_pylist()]
t1=next(g for n,g in B if n=='Nhà ga T1');near=box(-1500,-1700,2900,900)
T=unary_union(tw).intersection(near);R=unary_union([LineString([g.coords[0],g.coords[-1]]).buffer(34,cap_style=2) for g in rw])
apron=unary_union([ap.buffer(75,join_style=1),t1.buffer(95)]).intersection(box(-900,-760,900,-8))
sh=unary_union([T.buffer(24),R.buffer(4),apron.buffer(12)]);con=unary_union([T.buffer(12.5),apron])
def rings(g):
    out=[]
    for p in getattr(g,'geoms',[g]):
        if p.geom_type!='Polygon' or p.area<60: continue
        p=p.simplify(.6);out.append([np.round(p.exterior.coords,1).tolist()]+[np.round(h.coords,1).tolist() for h in p.interiors if Polygon(h).area>400])
    return out
hall=t1.buffer(-9);G=[]
for g in gates:
    p=Point(g);q=nearest_points(hall,p)[0];d=np.array([g[0]-q.x,g[1]-q.y]);n=np.hypot(*d)
    G.append([round(g[0],1),round(g[1],1),round(float(d[0]/n),3),round(float(d[1]/n),3)])
other=[np.round(g.simplify(1).exterior.coords,1).tolist() for n,g in B if g.geom_type=='Polygon' and bd.contains(g) and g.area>150 and g.distance(t1)>60 and not g.intersects(sh)]
json.dump(dict(origin=C,o=O,u=U,shoulder=rings(sh),concrete=rings(con.difference(R)),t1=np.round(t1.simplify(1).exterior.coords,1).tolist(),gates=G,runways=[[*map(float,np.round(g.coords[0],1)),*map(float,np.round(g.coords[-1],1))] for g in rw],lines=[np.round(g.simplify(.5).coords,1).tolist() for g in tw if g.intersects(near)],border=np.round(bd.exterior.coords,1).tolist(),blds=other),open(sys.argv[3],'w'))
print('gates',len(G),'nhà phụ',len(other),'ha',round(bd.area/1e4))
