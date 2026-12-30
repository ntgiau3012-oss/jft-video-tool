"""Đường xe chạy trong hình hẹp, tính bằng mô hình xe đạp (bánh sau lăn theo hướng thân, bánh trước bẻ góc): dùng cho bài 4, 6, 7, 8.
cua(dmax,ram) -> đường bánh sau của một góc 90 độ; dat(...) tìm chỗ bắt đầu đánh lái để 4 bánh cách vạch xa nhất; LoXe gom cả lộ trình, tra vị trí, hướng, góc bánh theo quãng đường."""
import numpy as np, math
from shapely.geometry import Point,LineString,MultiPoint
L=2.68; TR=.875; SAU=1.32                                             # trục cơ sở, mép ngoài lốp tới tim xe, tim xe tới cầu sau
def cua(dmax=.62,ram=1.5,ds=.02):
    """rẽ trái từ hướng +x: trả về (x,y,góc,góc bánh) dọc đường, ram = quãng xe bò trong lúc đánh/trả lái"""
    f=lambda hold:[np.interp(s,[0,ram,ram+hold,2*ram+hold],[0,dmax,dmax,0]) for s in np.arange(0,2*ram+hold,ds)]
    a,b=0,8
    for _ in range(40): m=(a+b)/2; q=sum(math.tan(d)/L*ds for d in f(m)); a,b=(m,b) if q<math.pi/2 else (a,m)
    x=y=h=0; o=[]
    for d in f(a): o.append((x,y,h,d)); x+=math.cos(h)*ds; y+=math.sin(h)*ds; h+=math.tan(d)/L*ds
    return np.array(o)
def banh(x,y,h):
    """mép ngoài 4 bánh"""
    c,s=math.cos(h),math.sin(h); return [(x+u*c-v*s,y+u*s+v*c) for u in(0,L) for v in(-TR,TR)]
def ho(P,vung):
    """khoảng hở nhỏ nhất từ 4 bánh tới mép vùng cho phép (âm = đè vạch)"""
    B=vung.boundary; m=9
    for x,y,h in P:
        for p in banh(x,y,h): q=Point(p); d=B.distance(q); m=min(m,d if vung.contains(q) else -d)
    return m
class LoXe:
    def __init__(s,P):
        """P: các điểm bánh sau (x,y) dày; hướng là tiếp tuyến"""
        P=np.array(P,float); a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; k=np.r_[True,np.diff(a)>1e-6]; P,a=P[k],a[k]; s.s=np.arange(0,a[-1],.02); q=np.stack([np.interp(s.s,a,P[:,i]) for i in(0,1)],1); g=np.exp(-.5*(np.arange(-40,41)/6)**2); g/=g.sum(); e=lambda v:np.convolve(np.r_[2*v[0]-v[40:0:-1],v,2*v[-1]-v[-2:-42:-1]],g,'valid'); q=np.stack([e(q[:,0]),e(q[:,1])],1); s.p=q
        T=np.gradient(q,axis=0); s.h=np.unwrap(np.arctan2(T[:,1],T[:,0])); k=np.gradient(s.h)/np.linalg.norm(T,axis=1); s.d=np.convolve(np.r_[[k[0]]*12,k,[k[-1]]*12],np.ones(25)/25,'valid'); s.d=np.arctan(L*s.d); s.len=s.s[-1]
    def sau(s,d): return np.array([np.interp(d,s.s,s.p[:,0]),np.interp(d,s.s,s.p[:,1])]),float(np.interp(d,s.s,s.h))
    def pose(s,d): p,h=s.sau(d); return p+SAU*np.array([math.cos(h),math.sin(h)]),h-math.pi/2,float(np.interp(d,s.s,s.d))      # tâm xe, góc (0 = hướng +y), góc bánh (dương = trái)
    def tai(s,x=None,y=None,tu=0):
        """quãng đường mà bánh sau tới x hoặc y"""
        i=s.s>=tu; v=s.p[i,0]-x if x is not None else s.p[i,1]-y; k=np.flatnonzero(np.diff(np.sign(v))); return float(s.s[i][k[0]]) if len(k) else None
def chuyen(a,b,n=60):
    """lượn ngang êm từ điểm a sang b (đi dọc trục dài hơn)"""
    a,b=np.array(a,float),np.array(b,float); t=np.linspace(0,1,n); e=t**3*(10-15*t+6*t*t); i=0 if abs(b[0]-a[0])>abs(b[1]-a[1]) else 1; o=np.zeros((n,2)); o[:,i]=a[i]+(b[i]-a[i])*t; o[:,1-i]=a[1-i]+(b[1-i]-a[1-i])*e; return o
def tich(K,p,h,S,ds=.02):
    """lăn bánh theo bảng đánh lái K=[(quãng đường, góc bánh)] từ bánh sau p, hướng h, đi S mét -> các điểm bánh sau"""
    s=np.arange(0,S,ds); d=np.interp(s,*np.array(K,float).T); a=h+np.r_[0,np.cumsum(np.tan(d)/L*ds)[:-1]]; return np.stack([p[0]+np.r_[0,np.cumsum(np.cos(a)*ds)[:-1]],p[1]+np.r_[0,np.cumsum(np.sin(a)*ds)[:-1]]],1)
def cung(c,r,a0,a1,n=80): a=np.linspace(a0,a1,n); return np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a)],1)
def bai4(m=.97,S=26):
    """hai góc vuông của bài 4 (rẽ phải rồi rẽ trái), từ lúc bánh sau rời vệt ở (-13,84.6). Bảng đánh lái tìm bằng tối ưu: cả 4 bánh cách mép vạch >= 0,187 m. m nhỏ hơn = cua sớm"""
    e,a,h1,r1,h2,r2=.236,3.198,4.576,1.201,4.039,1.995; s=.8+2*a+m; u=s+2*r1+h1; w=u+2*r2+h2
    return tich([(0,0),(.8,0),(.8+a/2,e),(.8+1.5*a,-e),(.8+2*a,0),(s,0),(s+r1,-.66),(s+r1+h1,-.66),(u,.1),(u+r2,.624),(u+r2+h2,.624),(w,0),(w+1.5,0),(w+30,0)],(-13,84.6),-math.pi/2,S),(s,s+r1,s+r1+h1,u,u+r2,u+r2+h2,w)
def lo4():
    """cả lộ trình bài 4 trên sân: đường B -> rẽ trái vào làn hẹp -> vệt -> hai góc vuông -> đường E. Trả về LoXe, các mốc đánh lái (bắt đầu, hết lái, trả lái, thẳng) x 2"""
    G,mk=bai4(); pi=math.pi; R=LoXe(np.vstack([[(x,101.75) for x in np.linspace(2.5,-8,60)],cung((-8,96.75),5,pi/2,pi),[(-13,y) for y in np.linspace(96.7,84.65,60)],G,chuyen((G[-1][0],G[-1][1]-.02),(-21.2,46)),cung((-25.1,45.65),3.9,0,-pi/2),[(x,41.75) for x in np.linspace(-25.2,-38,60)]])); return R,[30.5+q for q in mk]
