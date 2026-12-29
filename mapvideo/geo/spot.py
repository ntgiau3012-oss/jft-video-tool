"""Lop anh ve tinh can canh cho 1 noi lam viec bat ky o Nhat + vien tinh.
Chay trong cache: python3 ../geo/spot.py <kinh do> <vi do> <ten tinh tieng Nhat, vd 広島県>  -> tex/spot_*.jpg + tex/spot_*.json
Them chu "gan" o cuoi: lop that gan (10 m/diem anh, khung ~15 km) quanh nha may -> tex/gan_*.jpg + tex/gan_*.json"""
import sys,os,json,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import fetch,bake
lon,lat,tinh=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]
if len(sys.argv)>4:
    n=f"gan_{round(lon*1000)}_{round(lat*1000)}"; box=(round(lon-.08,4),round(lat-.08,4),round(lon+.08,4),round(lat+.08,4))
    if not os.path.exists(f"tex/{n}.jpg"):
        fetch.L[n]=(*box,11000,13); fetch.run(n); bake.L[n]=(*box,11000); bake.color(n); os.remove(f"geo/{n}.npz"); os.remove(f"tex/{n}_h.png")
    json.dump(dict(ten=n,box=box),open(f"tex/{n}.json","w")); sys.exit()
n=f"spot_{round(lon*100)}_{round(lat*100)}"
J=[f for f in json.load(open("geo/jp.geojson"))["features"] if f["properties"]["nam_ja"]==tinh]
if not J: sys.exit(f"Khong co tinh {tinh}. Viet du ten tieng Nhat, vd 広島県, 大阪府, 東京都, 北海道")
g=J[0]["geometry"];P=g["coordinates"] if g["type"]=="MultiPolygon" else [g["coordinates"]]
R=[]
for q in P:
    r=np.array(q[0],np.float32)
    if np.ptp(r[:,0])*np.ptp(r[:,1])<.0006 or abs(r[:,1].mean()-lat)>2.5 or abs(r[:,0].mean()-lon)>4: continue   # bo dao nho/dao xa
    R.append(cv2.approxPolyDP(r[:,None],.003,True)[:,0].round(4).tolist())
box=(round(lon-.85,3),round(lat-.6,3),round(lon+.85,3),round(lat+.65,3))
if not os.path.exists(f"tex/{n}.jpg"):
    fetch.L[n]=(*box,1900,10); fetch.run(n); bake.L[n]=(*box,1900); bake.color(n); os.remove(f"geo/{n}.npz"); os.remove(f"tex/{n}_h.png")
json.dump(dict(ten=n,box=box,vien=R),open(f"tex/{n}.json","w")); print(n,"vien:",len(R),"vong",sum(map(len,R)),"diem")
