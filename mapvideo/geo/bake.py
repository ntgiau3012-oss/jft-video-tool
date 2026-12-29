"""geo/*.npz -> tex/*.jpg (mau dat/bien), *_h.png (do cao), mat na vinh + vien tinh. Them vinh/tinh moi: sua B va P."""
import numpy as np,cv2,json,sys
from concurrent.futures import ThreadPoolExecutor as TP
L={"hiro":(131.9,33.9,133.5,35.1,2000),"asia":(97,5,146,46,60),"L1":(128.5,30.5,146.0,45.6,220),"L2":(134.3,33.4,141.1,36.4,1200),"tokyo":(139.5,35.1,140.3,35.9,4000),"osaka":(134.9,34.25,135.7,34.95,4000),"ise":(136.4,34.5,137.4,35.4,4000)}
def color(n):
    x0,y0,x1,y1,p=L[n]; d=np.load(f"geo/{n}.npz"); a=d["rgb"].astype(np.float32); wc=d["wc"]; el=d["el"]
    valid=a[...,0]>0
    c=np.clip((a-np.array([180,230,150]))/2600,0,1)**(1/1.75)
    g=c.mean(2,keepdims=True); c=np.clip(g+(c-g)*1.45,0,1)*np.array([1.03,1.0,.88])
    c=np.clip(c*1.02-.03,0,1)
    water=((wc==80)|(wc==0)|~valid); water=cv2.medianBlur(water.astype(np.uint8),3)>0
    km=111/p
    dl=cv2.distanceTransform(water.astype(np.uint8),cv2.DIST_L2,5)*km
    dep=np.clip(-cv2.GaussianBlur(el,(0,0),2),0,None)
    sh=np.exp(-dl/2.2)[...,None]; dd=np.clip(dep/3500,0,1)[...,None]**.6
    sea=(1-dd)*np.array([.03,.27,.46])+dd*np.array([.012,.10,.30])
    sea=sea+sh*np.array([.0,.13,.10])
    gy=cv2.Sobel(cv2.GaussianBlur(el,(0,0),1.5),cv2.CV_32F,1,1,ksize=3); sea=np.clip(sea+np.clip(gy/9000,-.03,.03)[...,None],0,1)
    m=cv2.GaussianBlur(water.astype(np.float32),(0,0),.7)[...,None]
    o=c*(1-m)+sea*m
    cv2.imwrite(f"tex/{n}.jpg",(o[...,::-1]*255).astype(np.uint8),[1,91])
    # height
    hp=min(p,{"L1":150,"L2":450}.get(n,900)); hw,hh=round((x1-x0)*hp),round((y1-y0)*hp)
    h=cv2.resize(np.where(water,0,np.clip(el,0,3800)).astype(np.float32),(hw,hh),interpolation=cv2.INTER_AREA)
    v=(h/3800*65535).astype(np.uint16); cv2.imwrite(f"tex/{n}_h.png",np.dstack([np.zeros_like(v,np.uint8),(v&255).astype(np.uint8),(v>>8).astype(np.uint8)]))
    return n,water
if __name__=="__main__":
    W=dict(TP(4).map(color,L))
    J=json.load(open("geo/jp.geojson"))
    def poly(nm,n,s,minlat=0):
        x0,y0,x1,y1,p=L[n];p*=s;H,Wd=round((y1-y0)*p),round((x1-x0)*p);im=np.zeros((H,Wd),np.uint8);ln=im.copy()
        for f in J["features"]:
            if f["properties"]["nam_ja"]!=nm: continue
            g=f["geometry"];ps=g["coordinates"] if g["type"]=="MultiPolygon" else [g["coordinates"]]
            for P in ps:
                r=np.array(P[0]); 
                if r[:,1].mean()<minlat or np.ptp(r[:,0])*np.ptp(r[:,1])<.0004: continue
                q=np.round(np.c_[(r[:,0]-x0)*p,(y1-r[:,1])*p]).astype(np.int32)
                cv2.fillPoly(im,[q],255);cv2.polylines(ln,[q],True,255,2,cv2.LINE_AA)
        return im,ln
    print({f["properties"]["nam_ja"] for f in J["features"]} & {"東京都","大阪府","愛知県","宮崎県"})
    s=.5
    P=[poly("東京都","L2",s,35.4),poly("大阪府","L2",s),poly("愛知県","L2",s)]
    glow=lambda l,w:np.clip(np.maximum(l,cv2.GaussianBlur(l.astype(np.float32),(0,0),w)*3.0),0,255).astype(np.uint8)
    cv2.imwrite("tex/pfill.png",np.dstack([P[2][0],P[1][0],P[0][0]])); cv2.imwrite("tex/pline.png",np.dstack([glow(P[i][1],5) for i in(2,1,0)]))
    A=[poly("宮崎県","L1",1.5),poly("広島県","L1",1.5),poly("東京都","L1",1.5,35.4)]
    cv2.imwrite("tex/p1fill.png",np.dstack([a[0] for a in A[::-1]]));cv2.imwrite("tex/p1line.png",np.dstack([glow(a[1],2.5) for a in A[::-1]]))
    x0,y0,x1,y1,p=L["L2"]; w=W["L2"].astype(np.uint8)
    w=cv2.morphologyEx(w,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
    px=lambda lo,la:(round((lo-x0)*p),round((y1-la)*p))
    B={"tokyo":([[(139.66,35.137),(139.755,34.972)]],(139.88,35.5)),"osaka":([[(134.985,34.65),(135.03,34.58)],[(134.99,34.29),(135.09,34.265)],[(134.93,34.30),(135.0,34.285)]],(135.25,34.5)),"ise":([[(137.02,34.585),(136.86,34.44)]],(136.75,34.8))}
    F=[];G=[]
    for k,(ls,sd) in B.items():
        m=w.copy()
        for a,b in ls: cv2.line(m,px(*a),px(*b),0,5)
        f=np.zeros((m.shape[0]+2,m.shape[1]+2),np.uint8); cv2.floodFill(m,f,px(*sd),2); r=(m==2).astype(np.uint8)
        print(k,"km2",round(r.sum()*(111/p)**2*np.cos(np.radians(sd[1]))),"bbox",cv2.boundingRect(r))
        d=cv2.distanceTransform(1-r,cv2.DIST_L2,5)+cv2.distanceTransform(r,cv2.DIST_L2,5)
        g=np.clip(np.exp(-(d/4.)**2)+.55*np.exp(-d/16),0,1)
        F.append(cv2.resize(r*255,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA));G.append(cv2.resize((g*255).astype(np.uint8),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    cv2.imwrite("tex/bfill.png",np.dstack(F[::-1]));cv2.imwrite("tex/bglow.png",np.dstack(G[::-1]))
