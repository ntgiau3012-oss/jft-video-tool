"""Lop anh ve tinh + vien TP.HCM moi (TP.HCM cu + Binh Duong + Ba Ria - Vung Tau, khong ve Con Dao).
Chay trong cache: python3 ../geo/hcm.py -> tex/hcm.jpg + tex/hcm.json. Ranh gioi: github.com/daohoangson/dvhcvn"""
import sys,os,json,urllib.request,ssl,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import fetch,bake
from shapely.geometry import Polygon
from shapely.ops import unary_union
def rings(c):
    if isinstance(c[0][0],(int,float)): yield c
    else:
        for x in c: yield from rings(x)
G=[]
for k in (79,74,77):
    f=f"geo/vn{k}.json"
    if not os.path.exists(f): open(f,"wb").write(urllib.request.urlopen(f"https://raw.githubusercontent.com/daohoangson/dvhcvn/master/data/gis/{k}.json",context=fetch.ctx,timeout=40).read())
    for d in json.load(open(f))["level2s"]:
        for r in rings(d["coordinates"]):
            if len(r)>3:
                p=Polygon(r).buffer(0)
                if p.centroid.y>10: G.append(p.buffer(.0015))
u=unary_union(G).buffer(-.0015); P=[p for p in (u.geoms if u.geom_type=="MultiPolygon" else [u]) if p.area>.002]
R=[[[round(x,4),round(y,4)] for x,y in p.simplify(.002).exterior.coords] for p in P]
km2=sum(p.area for p in P)*111.32*110.6*np.cos(np.radians(10.9))
box=(106.0,10.0,108.0,11.8); n="hcm"
if not os.path.exists("tex/hcm.jpg"):
    fetch.L[n]=(*box,1500,9); fetch.run(n); bake.L[n]=(*box,1500); bake.color(n); os.remove("geo/hcm.npz"); os.remove("tex/hcm_h.png")
json.dump(dict(ten=n,box=box,vien=R),open("tex/hcm.json","w")); print(len(R),"vong",sum(map(len,R)),"diem",round(km2),"km2",u.bounds)
