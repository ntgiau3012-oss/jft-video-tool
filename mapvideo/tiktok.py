"""Gia lap man hinh TikTok (do tu anh chup iPhone that) de soat chu co bi cat/che khong.
Usage: python3 tiktok.py <thu muc WORK co pv_*.jpg | video.mp4> [anh ra.jpg]"""
import sys,os,glob,cv2,numpy as np
p=sys.argv[1]; o=sys.argv[2] if len(sys.argv)>2 else (p if os.path.isdir(p) else os.path.dirname(p) or ".")+"/tiktok.jpg"
if os.path.isdir(p): F=[cv2.imread(f) for f in sorted(glob.glob(p+"/pv_*.jpg"))]
else:
    c=cv2.VideoCapture(p);n=int(c.get(7));F=[]
    for i in np.linspace(5,n-10,24).astype(int): c.set(1,int(i));F.append(c.read()[1])
def giao_dien(a):
    a=a.copy(); w=a.copy(); G=(255,255,255)
    cv2.rectangle(w,(120,142),(975,223),G,-1)                                   # o tim kiem
    for y in(990,1145,1300,1450,1590): cv2.circle(w,(957,y),45,G,-1)            # cot nut
    cv2.rectangle(w,(80,1540),(860,1790),G,-1); cv2.rectangle(w,(54,1802),(1026,1920),G,-1) # ten, mo ta, thanh duoi
    return cv2.resize(cv2.addWeighted(w,.55,a,.45,0)[:,54:1026],(324,640),interpolation=cv2.INTER_AREA)
I=[giao_dien(a) for a in F]
while len(I)%6: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[i:i+6]) for i in range(0,len(I),6)])); print(o)
