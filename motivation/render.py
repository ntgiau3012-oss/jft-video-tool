"""python render.py WORKDIR OUT.mp4            render cả video (4 tiến trình)
   python render.py WORKDIR --preview 1,5,20   chỉ xuất ảnh xem trước"""
import sys,os,json,subprocess,math,itertools,re
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
H0=os.path.dirname(os.path.abspath(__file__));WD=sys.argv[1]
TL=json.load(open(WD+'/timeline.json',encoding='utf-8'));SEG=TL['segs']
W,H,FPS=1080,1920,30;B=900;BX,BY=90,374;S=1200
TOTAL=TL['voice_end']+4.4
INK=np.array([24,22,20],np.float32)
YEL,GRN,PNK=(255,205,64),(170,210,92),(255,166,160)
font=lambda n,s:ImageFont.truetype(f'{H0}/assets/fonts/{n}.ttf',s)
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(min(1,max(0,(x-a)/(b-a))))
# ---------- giấy & bút dạ ----------
def paper(w,h,base,seed,amp=5):
    r=np.random.default_rng(seed);n=cv2.GaussianBlur(r.standard_normal((h,w)).astype(np.float32),(0,0),1.6)
    e=n-np.roll(n,(2,2),(0,1));e/=e.std();l=cv2.GaussianBlur(r.standard_normal((h//8+1,w//8+1)).astype(np.float32),(0,0),12);l=cv2.resize(l/l.std(),(w,h))
    return np.clip(np.array(base,np.float32)[None,None]+(e*amp*.55+l*1.6)[...,None],0,255)
_br={}
def brush(w,h,seed):
    k=(w,h,seed)
    if k not in _br:
        r=np.random.default_rng(seed);x=np.arange(w);R=h*.42
        j=lambda s,a:np.interp(x,np.linspace(0,w,max(4,w//s)),r.uniform(-a,a,max(4,w//s)))
        ed=np.minimum(x,w-1-x);c=np.where(ed<R,R-np.sqrt(np.clip(R*R-(R-ed)**2,0,None)),0)
        top=4+c+j(9,2.5)+j(60,3);bot=h-4-c+j(9,2.5)+j(60,3);y=np.arange(h)[:,None]
        m=np.clip(y-top+.5,0,1)*np.clip(bot-y+.5,0,1)
        st=cv2.GaussianBlur(r.standard_normal((h,w)).astype(np.float32),(0,0),sigmaX=26,sigmaY=1.3);st/=st.std()+1e-6
        _br[k]=(m*(.9+.05*st)).astype(np.float32).clip(0,1)
    return _br[k]
def hl(img,x,y,w,h,col,p,seed):
    if p<=0:return
    m=brush(w,h,seed);e=min(w,int(w*p)+1);x0=max(0,x);sl=img[y:y+h,x0:x+e];m=m[:,x0-x:e][:,:sl.shape[1],None]
    if p<1:
        f=np.ones(m.shape[1],np.float32);k=min(14,len(f));f[-k:]=np.linspace(1,0,k);m=m*f[None,:,None]
    sl[:]=sl*(1-m*(1-np.array(col,np.float32)/255*1.0))
_tm={}
def tmask(s,f,sz):
    k=(s,f,sz)
    if k not in _tm:
        F=font(f,sz);w=int(F.getlength(s))+12;h=int(sz*1.75);im=Image.new('L',(w,h),0)
        ImageDraw.Draw(im).text((4,sz*1.25),s,font=F,fill=255,anchor='ls');_tm[k]=np.asarray(im,np.float32)[...,None]/255
    return _tm[k]
def put(img,s,f,sz,x,base,a=1,col=INK):
    m=tmask(s,f,sz);x=int(round(x))-4;y=int(round(base-int(sz*1.25)));h,w=m.shape[:2]
    if x<0:m=m[:,-x:];x=0
    sl=img[y:y+h,x:x+w];m=m[:sl.shape[0],:sl.shape[1]]*a;sl[:]=sl*(1-m)+np.asarray(col,np.float32)*m
wid=lambda s,f,sz:font(f,sz).getlength(s)
_w={}
def ww(s,f,sz):
    k=(s,f,sz)
    if k not in _w:_w[k]=wid(s,f,sz)
    return _w[k]
# ---------- phụ đề ----------
CF,CS,CW='PlaypenSans',60,850
GREEN={'hy vọng','bắt đầu','đứng dậy','đi xa hơn','làm được','trưởng thành hơn','can đảm','đáng giữ','thật lòng','đáng trân trọng','mong muốn,'}
PINK={'hiếm khi','gác lại','không thể đi tiếp','vụt mất','chấp nhận','nên buông','bài học','học được','bao nhiêu'}
SEG[0]['hl']=['mong muốn'];SEG[1]['hl']=['học được']
norm=lambda s:s.strip(',.:?').lower()
def lines_of(ws,tg=None):
    sp=ww(' ',CF,CS);L=lambda a:sum(ww(w,CF,CS) for w in a)+sp*(len(a)-1)
    if L(ws)<=CW*.8 and len(ws)<=5:return [ws],0
    best=None
    for i in range(1,len(ws)):
        a,b=L(ws[:i]),L(ws[i:])
        if max(a,b)<=CW:
            c=abs(a-b)-(90 if ws[i-1][-1] in ',:' else 0)+(5000 if tg and tg[i-1] and tg[i-1]==tg[i] else 0)
            if best is None or c<best[0]:best=(c,[ws[:i],ws[i:]])
    return (best[1],0) if best else (None,1e9)
CAP=[]
for si,s in enumerate(SEG):
    if s['s']=='quote':continue
    ws=[w[2] for w in s['words']];n=len(ws);tag=[None]*n
    for h in s.get('hl',[]):
        q=[norm(x) for x in h.split()]
        for i in range(n-len(q)+1):
            if [norm(x) for x in ws[i:i+len(q)]]==q:
                for j in range(len(q)):tag[i+j]=(h.lower(),i)
                break
        else:raise SystemExit(f'không thấy từ khóa {h} trong câu {si}')
    done=None
    for k in range(1,5):
        best=None
        for cut in itertools.combinations(range(3,n-2),k-1):
            c=[0,*cut,n];cost=0
            for a,b in zip(c,c[1:]):
                l,e=lines_of(ws[a:b],tag[a:b]);cost+=e+(b-a-n/k)**2
                if b<n:cost+=(0 if ws[b-1][-1] in ',:' else 7)+(200 if tag[b-1] and tag[b-1]==tag[b] else 0)
            if cost<1e8 and (best is None or cost<best[0]):best=(cost,c)
        if best:done=best[1];break
    for a,b in zip(done,done[1:]):
        ls,_=lines_of(ws[a:b],tag[a:b]);i=a;rows=[]
        sp=ww(' ',CF,CS)
        for l in ls:
            x=W/2-(sum(ww(w,CF,CS) for w in l)+sp*(len(l)-1))/2;row=[]
            for w in l:
                row.append(dict(w=w,x=x,wd=ww(w,CF,CS),t0=s['words'][i][0],t1=s['words'][i][1],tag=tag[i]));x+=ww(w,CF,CS)+sp;i+=1
            rows.append(row)
        CAP.append(dict(t0=s['words'][a][0]-.1,rows=rows,end=s['words'][b-1][1]))
for a,b in zip(CAP,CAP[1:]):a['t1']=min(b['t0'],a['end']+1.3)
CAP[0]['t0']=-1;CAP[-1]['t1']=SEG[-1]['start']-.15
CY=1462
def caption(img,t):
    for ci,c in enumerate(CAP):
        if c['t0']<=t<c['t1']:break
    else:return
    vis=min(ss(0,.12,t-c['t0']),1);dy=(1-vis)*14;lh=88;y0=CY-(len(c['rows'])-1)*lh/2+20+dy
    for ri,row in enumerate(c['rows']):
        y=y0+ri*lh
        for tg,g in itertools.groupby(row,key=lambda w:w['tag']):
            g=list(g)
            if not tg:continue
            p=ss(g[0]['t0']-.05,g[-1]['t1']+.05,t);last=g[-1]
            x0=int(g[0]['x']-14);x1=int(last['x']+ww(last['w'].rstrip(',.:?'),CF,CS)+14)
            col=GRN if tg[0] in GREEN or tg[0]=='mong muốn' else PNK if tg[0] in PINK else YEL
            hl(img,x0,int(y0+ri*lh)-60,x1-x0,82,col,p,ci*7+ri)
        for w in row:
            a=.3+.7*ss(w['t0']-.06,w['t0']+.08,t);put(img,w['w'],CF,CS,w['x'],y,a*vis)
# ---------- cảnh 2.5D ----------
_sc={};_pl={};PL={'fork':.25,'summit':.2,'arms':.2}
g=np.linspace(0,1,B,dtype=np.float32);GX,GY=np.meshgrid(g,g)
def load(n):
    if n not in _sc:
        im=cv2.imread(f'{H0}/assets/img/{n}.jpg')[:,:,::-1].astype(np.float32)
        d=cv2.imread(f'{H0}/assets/img/{n}_d.jpg',0).astype(np.float32)/255
        d=cv2.GaussianBlur(cv2.dilate(d,np.ones((7,7))),(0,0),2.2)
        lum=im.mean(2);loc=lum-cv2.GaussianBlur(lum,(0,0),9);tw=np.clip((loc-25)/60,0,1);tw=cv2.GaussianBlur(tw,(0,0),2)
        if n in FLOW:
            q=cv2.resize(im,(400,400),interpolation=cv2.INTER_AREA).astype(np.uint8);h=(cv2.resize(d,(400,400))>PL.get(n,.06)).astype(np.uint8);h=cv2.dilate(h,np.ones((17,17)))
            yy=np.where(h.mean(1)<.75)[0];cutoff=min(399,(yy.max() if len(yy) else 399)+12);h[cutoff:]=0
            fill=cv2.GaussianBlur(cv2.inpaint(q,h,5,cv2.INPAINT_TELEA),(0,0),1.5).astype(np.float32);hh=cv2.GaussianBlur(cv2.resize(h.astype(np.float32),(S,S)),(0,0),5)[...,None]
            _pl[n]=im*(1-hh)+cv2.resize(fill,(S,S))*hh
        if len(_sc)>5:_sc.pop(next(iter(_sc)))
        _sc[n]=(im,d,tw,MASKS.get(n,lambda x,y,d:x*0)(*np.meshgrid(np.linspace(0,1,600,dtype=np.float32),np.linspace(0,1,600,dtype=np.float32)),d).astype(np.float32))
        if _sc[n][3].max()>0:_sc[n]=(*_sc[n][:3],cv2.GaussianBlur(_sc[n][3],(0,0),7))
    return _sc[n]
band=lambda y,a,b,f=.05:np.clip((y-a)/f,0,1)*np.clip((b-y)/f,0,1)
far=lambda d,t=.13:(d<t).astype(np.float32)
MASKS={ # vùng chuyển động (mây, nước, sương, tàu)
 'summit':lambda x,y,d:band(y,.02,.85)*far(d,.1)*(1-((x>.68)&(y>.38)&(y<.68))*1.)*(1-((x<.2)&(y>.4)&(y<.55))*1.)*(.35+.65*(y>.38)),'arms':lambda x,y,d:band(y,.02,.8)*far(d,.1)*(1-((x>.58)&(y>.29)&(y<.46))*1.)*(.35+.65*(y>.33)),
 'lake':lambda x,y,d:band(y,.4,1.2)*far(d,.2),'hourglass':lambda x,y,d:band(y,.43,.8)*far(d,.2),
'fork':lambda x,y,d:band(y,-1,.55)*far(d,.3)*.8,
 'train':lambda x,y,d:((x>.36)&(y>.47-(x-.36)*.55)&(y<.52+(x-.36)*.38)&~((x<.42)&(d>.3))).astype(np.float32),
 'rain':lambda x,y,d:band(y,.5,1.2)*(d<.55),'lantern':lambda x,y,d:far(d,.12)*(y>.55),
 'road':lambda x,y,d:band(y,-1,.42)*far(d,.08)*.6,'stars':lambda x,y,d:band(y,-1,.8)*far(d,.05)*.5,
 'fireworks':lambda x,y,d:0*x,'tunnel':lambda x,y,d:0*x,'runner':lambda x,y,d:band(y,.75,1.2)*.6}
FLOW={'summit':(.022,0),'arms':(-.024,0),'fork':(.02,.006),'road':(.012,0),'stars':(.012,.005)}
RIP={'lake':(.0035,34),'hourglass':(.004,30),'rain':(.003,40),'lantern':(.003,36),'runner':(.003,40)}
CAM={ # z0,z1, k chiều sâu, lệch x, lệch y
 'default':(1.07,1.13,.10,.0,.0),'fireworks':(1.05,1.10,.10,.018,0),'notebook':(1.10,1.06,.05,-.02,.0),'friends':(1.06,1.12,.05,.022,0),
 'mirror':(1.08,1.12,.03,-.02,0),'crumpled':(1.07,1.12,.07,.022,0),'rain':(1.06,1.10,-.06,0,0),'train':(1.07,1.11,.05,.018,0),'steps':(1.05,1.15,.05,0,0),
 'hourglass':(1.06,1.14,.06,.02,0),'runner':(1.05,1.12,.09,0,-.012),'lake':(1.05,1.13,.13,0,0),'tunnel':(1.05,1.14,.16,0,0),'family':(1.06,1.13,.05,-.018,0),
 'window':(1.06,1.12,.07,.02,0),'lantern':(1.08,1.12,.05,0,.022),'fork':(1.05,1.13,.10,.012,0),'seedling':(1.05,1.14,.06,.01,0),'stars':(1.04,1.12,.06,0,-.01),'road':(1.05,1.17,.12,0,0),'arms':(1.14,1.05,.10,0,0)}
DUST={'notebook','seedling','friends','fork','tunnel','road','family','mirror','hourglass'}
def rnd(n,seed):return np.random.default_rng(seed).random((n,8)).tolist()
def particles(ov,tau,n,seed,col,vy,r,al):
    P=rnd(n,seed);h=ov.shape[0]
    for q in P:
        x=(q[0]+.03*math.sin(tau*(.4+q[2])+q[3]*6)+.012*tau*(q[4]-.5))%1;y=(q[1]+vy*tau*(.5+q[5]))%1
        a=al*(.3+.7*(.5+.5*math.sin(tau*(1+2*q[6])+q[7]*6)))*(.3+q[2])
        cv2.circle(ov,(int(x*h*8),int(y*h*8)),int((r*(.5+q[4]))*8),tuple(float(c*a) for c in col),-1,cv2.LINE_AA,3)
def rainfx(ov,tau,n,al):
    P=rnd(n,5);h=ov.shape[0]
    for q in P:
        y=(q[1]+tau*(1.6+q[2]))%1.2-.1;x=(q[0]-.06*y)%1;l=.03+.04*q[3];a=al*(.3+.7*q[4])
        cv2.line(ov,(int(x*h),int(y*h)),(int((x-.06*l)*h),int((y+l)*h)),(150*a,170*a,195*a),1,cv2.LINE_AA)
def burst(ov,tau,cx,cy,t0,seed,col,R):
    u=tau-t0
    if not 0<u<1.9:return
    h=ov.shape[0];fade=(1-u/1.9)**1.3;P=rnd(90,seed);e=1-math.exp(-3*u)
    for q in P:
        an=q[0]*6.283;r=R*(.55+.45*q[1])*e;r0=max(0,r-.045*fade-.01)
        p=lambda r:(int((cx+math.cos(an)*r)*h*8),int((cy+math.sin(an)*r+.05*u*u)*h*8))
        cv2.line(ov,p(r0),p(r),tuple(float(c*fade*(.5+.5*q[2])) for c in col),1,cv2.LINE_AA,3)
def steam(ov,tau,cx,cy,seed):
    h=ov.shape[0]
    for i,q in enumerate(rnd(9,seed)):
        u=(tau*.22+q[0])%1;a=26*math.sin(u*math.pi)*(.5+.5*q[1])
        l=np.zeros(ov.shape[:2],np.float32) if False else None
        cv2.circle(ov,(int((cx+.02*math.sin(u*5+q[2]*6)+(q[3]-.5)*.05)*h),int((cy-u*.19)*h)),int((.012+.03*u)*h),(a*.95,a*.9,a*.82),-1,cv2.LINE_AA)
_ms=None
def mist(ov,tau,cy,sg,a):
    global _ms
    if _ms is None:
        r=np.random.default_rng(4);m=sum(cv2.resize(r.random((k,2*k)).astype(np.float32),(1024,512),interpolation=cv2.INTER_CUBIC)/k**.6 for k in(4,8,16,32));m=(m-m.min())/(m.max()-m.min());_ms=np.clip(m*2-.75,0,1)
    h=ov.shape[0];y=(np.arange(h)/h)[:,None]
    q=lambda v,o:cv2.remap(_ms,np.float32(np.tile((np.arange(h)*.9+o+tau*v),(h,1))),np.float32(np.tile(np.arange(h)[:,None]*1.05,(1,h))),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    ov+=((q(16,0)+q(-11,350))*.5*np.exp(-((y-cy)/sg)**2)*a)[...,None]*np.array([.9,.96,1.05],np.float32)
def scene(n,tau,dur,seed=0):
    im,d0,tw,mk=load(n);z0,z1,k,lx,ly=CAM.get(n,CAM['default']);p=tau/max(dur,.1);e=p*.75+.25*ss(0,1,p)
    z=z0+(z1-z0)*e+.05*math.exp(-tau*7);cx,cy=.5,.5
    bx,by=cx+(GX-cx)/z,cy+(GY-cy)/z
    d=cv2.remap(d0,bx*600,by*600,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    zz=1/(1+k*(d-.35)*(e if k>0 else -e));q=(e-.5)
    sx=cx+(bx-cx)*zz-lx*2*q*(d-.35);sy=cy+(by-cy)*zz-ly*2*q*(d-.35)
    if n in RIP:
        a,f=RIP[n];m=cv2.remap(mk,sx.astype(np.float32)*600,sy.astype(np.float32)*600,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        sx=sx+m*a*np.sin(sy*f*6.28+tau*3.1+3*np.sin(sx*9+tau*.7));sy=sy+m*a*.7*np.sin(sy*f*5+tau*2.3+sx*14)
    sx,sy=sx.astype(np.float32),sy.astype(np.float32);R=lambda a,b:cv2.remap(im,a*S,b*S,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if n in FLOW or n=='train':
        m=cv2.remap(mk,sx*600,sy*600,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        if n=='train':vx,vy=(.30-sx)*.75*m,(.485-sy)*.75*m;T=.55
        else:vx,vy=FLOW[n][0]*m,FLOW[n][1]*m;T=2.6
        u=(tau/T)%1;v=(u+.5)%1;w=abs(2*u-1)
        src=_pl.get(n,im);Q=lambda a,b:cv2.remap(src,a*S,b*S,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        o=Q(sx-vx*T*(u-.5),sy-vy*T*(u-.5))*(1-w)+Q(sx-vx*T*(v-.5),sy-vy*T*(v-.5))*w
        if n in FLOW:k_=np.clip(m*3,0,1)[...,None];o=o*k_+R(sx,sy)*(1-k_)
    else:o=R(sx,sy)
    if n in('fireworks','window','crumpled','stars','lantern','rain','train'):
        m=cv2.remap(tw,sx*S,sy*S,cv2.INTER_LINEAR);ph=np.sin(np.floor(sx*42)*12.9+np.floor(sy*42)*78.2)*43758.5;ph=cv2.GaussianBlur((ph-np.floor(ph)).astype(np.float32),(0,0),6)
        o*=(1+.42*m*np.sin(tau*3.2+ph*40))[...,None]
    h=B//2;ov=np.zeros((h,h,3),np.float32)
    if n in DUST:particles(ov,tau+seed,46,3,(255,214,140),-.018,1.5,.75)
    if n in('arms','summit'):particles(ov,tau,22,8,(255,205,130),-.02,1.3,.6)
    if n=='seedling' or n=='runner':particles(ov,tau,26,9,(255,196,96),-.05,2.0,.8)
    if n=='lantern':particles(ov,tau,40,4,(255,170,70),-.06,1.6,1)
    if n=='rain':rainfx(ov,tau,170,.75)
    if n in('train','steps'):rainfx(ov,tau,80,.42)
    if n in('steps','lake','rain'):
        mist(ov,tau,*{'steps':(.5,.16,46),'lake':(.47,.07,34),'rain':(.62,.2,20)}[n])
    if n=='notebook':steam(ov,tau,.33,.36,2)
    if n=='crumpled':steam(ov,tau,.83,.60,2)
    if n=='family':steam(ov,tau,.42,.62,3);steam(ov,tau,.76,.62,4)
    if n=='window':steam(ov,tau,.12,.78,6)
    if n=='hourglass':
        for i,q in enumerate(rnd(60,6)):
            u=(tau*1.5+q[0])%1;cv2.circle(ov,(int((.478+(q[1]-.5)*(.004+.05*max(0,u-.8)))*h*8),int((.475+u*.165)*h*8)),6,(255,200,90),-1,cv2.LINE_AA,3)
    if n=='fireworks':
        for i,(x,y,t0,c,r) in enumerate([(.3,.24,.25,(255,190,90),.2),(.86,.18,.75,(255,120,90),.17),(.55,.12,1.3,(255,225,150),.22),(.18,.14,1.95,(120,200,255),.17),(.75,.3,2.4,(255,190,90),.2),(.4,.2,3.0,(255,150,120),.2)]):burst(ov,tau,x,y,t0,i,c,r)
        ov*=(cv2.resize(d,(h,h))<.12)[...,None]
    if n=='stars':
        u=(tau-1.6)/.7
        if 0<u<1:
            for j in range(26):
                s=u-j*.012;
                if s>0:cv2.circle(ov,(int((.85-.5*s)*h),int((.1+.22*s)*h)),1,tuple([255*(1-j/26)*math.sin(u*3.14)]*3),-1,cv2.LINE_AA)
        particles(ov,tau,20,3,(190,205,255),0,1.0,.8);ov*=(cv2.resize(d,(h,h))<.05)[...,None]
    if ov.any():
        if n not in('rain','steps','train','fireworks','lake'):ov=cv2.GaussianBlur(ov,(0,0),.9)*2
        ov=ov+cv2.GaussianBlur(ov,(0,0),4)*(1.6 if n not in('steps','lake','rain') else .3);o+=cv2.resize(ov,(B,B),interpolation=cv2.INTER_LINEAR)
    if n in('runner','road','tunnel','fork','seedling','notebook','friends','summit','arms','steps'):
        c={'runner':(.30,.27),'road':(.5,.28),'tunnel':(.5,.3),'fork':(.6,.1),'seedling':(.2,.0),'notebook':(.2,.2),'friends':(.8,.1),'summit':(.13,.28),'arms':(.67,.3),'steps':(.42,.03)}[n]
        fl=(.16 if n!='steps' else .1)*(1+.35*math.sin(tau*1.7)+.15*math.sin(tau*4.1))
        o+=255*fl*np.exp(-((GX-c[0])**2+(GY-c[1])**2)*9)[...,None]*np.array([1,.72,.38],np.float32)
    # tông màu điện ảnh + tối góc
    o=np.clip(o/255,0,1);o=o+(o*o*(3-2*o)-o)*.35;o*=(1-.42*np.clip(((GX-.5)**2+(GY-.5)**2)*1.9-.25,0,1))[...,None]
    return o*255
# ---------- khung quote cuối ----------
QP=None
def quote(t):
    global QP
    if QP is None:QP=paper(B,B,(243,239,233),9,7)
    o=QP.copy();ws=SEG[-1]['words'];L=[(0,3),(3,9),(9,14),(14,20)];sz=88;i=0;f='PatrickHand';sp=ww(' ',f,sz)
    ink={1:(YEL,3),2:(YEL,3),7:(GRN,2),8:(GRN,2),11:(YEL,3),12:(YEL,3),13:(YEL,3),18:(PNK,2),19:(PNK,2)}
    for r,(a,b) in enumerate(L):
        w=[x[2] for x in ws[a:b]];x=B/2-(sum(ww(q,f,sz) for q in w)+sp*(len(w)-1))/2;y=285+r*138;pos=[]
        for q in w:pos.append(x);x+=ww(q,f,sz)+sp
        hi=[j for j in range(a,b) if j in ink]
        if hi:
            x0=int(pos[hi[0]-a]-20);x1=int(pos[hi[-1]-a]+ww(ws[hi[-1]][2].rstrip(',.'),f,sz)+18)
            hl(o,x0,y-88,x1-x0,116,ink[hi[0]][0],ss(ws[hi[0]][0]-.05,ws[hi[-1]][1]+.05,t),50+r)
        for j,q in enumerate(w):put(o,q,f,sz,pos[j],y,ss(ws[a+j][0]-.1,ws[a+j][0]+.1,t))
    put(o,'“',f,170,52,225,ss(0,.3,t-SEG[-1]['start']));put(o,'”',f,150,B-74,790,ss(0,.3,t-ws[-1][1]))
    u=t-SEG[-1]['start'];z=1.0+.055*u/(TOTAL-SEG[-1]['start']) # đẩy máy chậm + vệt nắng lướt qua trang giấy
    o=cv2.warpAffine(o,np.float32([[z,0,(1-z)*B/2],[0,z,(1-z)*B/2]]),(B,B),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    q=GX+GY*.45-(-.3+u*.19);return o*(.93+.10*np.exp(-(q/.22)**2))[...,None]*np.array([1,.99,.965],np.float32)
# ---------- nền tĩnh ----------
def rrect(w,h,r):
    m=Image.new('L',(w*2,h*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),r*2,fill=255);return np.asarray(m.resize((w,h),Image.LANCZOS),np.float32)[...,None]/255
RM=rrect(B,B,34)
def base():
    b=paper(W,H,(240,236,230),3)
    sh=np.zeros((H,W),np.float32);sh[BY+16:BY+B+20,BX+2:BX+B-2]=1;b*=1-.34*cv2.GaussianBlur(sh,(0,0),20)[...,None]
    fr=rrect(B+20,B+20,42);sl=b[BY-10:BY+B+10,BX-10:BX+B+10];sl[:]=sl*(1-fr)+255*fr
    lg=Image.open(H0+'/../template/logo.png').convert('RGBA');w=330;lg=np.asarray(lg.resize((w,lg.height*w//lg.width),Image.LANCZOS),np.float32);h=lg.shape[0];a=lg[...,3:]/255
    x,y=W-50-w,120;b[y:y+h,x:x+w]=b[y:y+h,x:x+w]*(1-a)+lg[...,:3]*a
    return b
BASE=None
def heading(img,t):
    a=1-ss(5.3,5.6,t);b=ss(5.5,5.9,t)
    if a>0:
        z=img[235:360].copy();hl(img,62,250,548,92,YEL,1,77);put(img,'Nhìn lại một năm…','PatrickHand',78,86,322);img[235:360]=z*(1-a)+img[235:360]*a
    if b>0:
        for r,(pre,key,post,col) in enumerate([('MỘT NĂM BẮT ĐẦU BẰNG NHỮNG ĐIỀU TA ','MONG MUỐN',',',GRN),('NHƯNG KẾT THÚC BẰNG NHỮNG ĐIỀU TA ','ĐÃ HỌC ĐƯỢC','.',PNK)]):
            f,sz='BeVietnamPro',33;p,k,q=ww(pre,f,sz),ww(key,f,sz),ww(post,f,sz);x=W/2-(p+k+q)/2;y=284+r*53
            hl(img,int(x+p-8),y-37,int(k+16),50,col,ss(5.7+r*.35,6.2+r*.35,t),80+r);put(img,pre,f,sz,x,y,b);put(img,key,f,sz,x+p,y,b);put(img,post,f,sz,x+p+k,y,b)
def months(img,t):
    p=np.interp(t,[5.9,SEG[16]['start'],SEG[-1]['start']],[0,11,11.6]);v=ss(5.5,6,t)
    if v==0:return
    y=BY+B+42;x0,x1=BX+30,BX+B-30;st=(x1-x0)/11;xe=x0+st*min(p,11)
    cv2.line(img,(x0,y),(x1,y),(206,200,192),3,cv2.LINE_AA)
    if xe>x0+1:cv2.line(img,(x0,y),(int(xe),y),(246,178,40),5,cv2.LINE_AA)
    for i in range(12):
        on=p>=i-.02;x=int(x0+st*i);cv2.circle(img,(x,y),7,(246,178,40) if on else (206,200,192),-1,cv2.LINE_AA)
        s=f'T{i+1}';cur=int(min(p,11)+.02)==i;put(img,s,'BeVietnamPro',21,x-ww(s,'BeVietnamPro',21)/2,y+36,1 if cur else .55 if on else .28)
    cv2.circle(img,(int(xe),y),12,(42,93,168),-1,cv2.LINE_AA);cv2.circle(img,(int(xe),y),5,(255,255,255),-1,cv2.LINE_AA)
def cta(img,t):
    s=SEG[-1]['start'];a=ss(s+.2,s+.6,t)
    if a==0:return
    l='Năm nay, bạn học được điều gì?';x=W/2-ww(l,CF,52)/2
    hl(img,int(x+ww('Năm nay, ',CF,52)-10),1396,int(ww('bạn học được điều gì?',CF,52)+20),74,YEL,ss(s+.7,s+1.5,t),91);put(img,l,CF,52,x,1450,a)
    l='Để lại bình luận và chia sẻ cho người bạn thương';put(img,l,CF,33,W/2-ww(l,CF,33)/2,1522,ss(s+1.4,s+1.9,t)*.8)
# ---------- ghép ----------
ST=[0]+[max(0,(a['end']+b['start'])/2-.04) for a,b in zip(SEG,SEG[1:])]+[TOTAL]
ST[2]=SEG[2]['start']-.45
FLASH={2,11,23} # nhịp sáng khi chuyển đoạn
def one(i,t):
    if SEG[i]['s']=='quote':return quote(t)
    return scene(SEG[i]['s'],max(0,t-ST[i]),ST[i+1]-ST[i]+.3,i)
def hook(t):
    a=scene('road',t,6.2);b=scene('window',t,6.2);mid=np.interp(t,[0,SEG[1]['start']-.15,SEG[1]['start']+.25,9],[.5,.5,.5,.5])
    f=ss(0,.5,t-SEG[1]['start']+.2)*ss(0,.1,t+1);sh=int(B*(.62-.24*f)) # nửa đang được đọc sẽ rộng hơn
    L=np.roll(a,int(sh/2-B/2),1);Rr=np.roll(b,int(sh+(B-sh)/2-B*.44),1)
    X=GX*B;edge=sh+(GY-.5)*-70;m=np.clip(X-edge,0,1)[...,None]
    L=L*(1-.45*f);Rr=Rr*(.55+.45*f);o=L*(1-m)+Rr*m;ln=np.clip(5-np.abs(X-edge),0,1)[...,None];o=o*(1-ln)+255*ln
    f_='PatrickHand'
    for s,x,c in(('Tháng Một',34,GRN),('Tháng Mười Hai',B-34-ww('Tháng Mười Hai',f_,58),PNK)):
        w=int(ww(s,f_,58)+36);y=B-120;m=brush(w,84,int(x))[...,None];x_=int(x-18);sl=o[y:y+84,x_:x_+w];sl[:]=sl*(1-m)+np.array(c,np.float32)*m;put(o,s,f_,58,x,y+60)
    return o
def box(t):
    i=max(k for k in range(len(SEG)) if ST[k]<=t)
    if i<2:return hook(t)
    o=one(i,t);u=t-ST[i];X=.3
    if u<X:
        pv=hook(t) if i==2 else one(i-1,t);w=ss(0,X,u);o=pv*(1-w)+o*w
    if i in FLASH:o=o+(255-o)*.85*math.exp(-u*7)*np.array([1,.95,.84],np.float32)
    return o
def frame(t):
    global BASE
    if BASE is None:BASE=base()
    f=BASE.copy();o=np.clip(box(t),0,255);sl=f[BY:BY+B,BX:BX+B];sl[:]=sl*(1-RM)+o*RM
    heading(f,t);months(f,t);caption(f,t);cta(f,t)
    k=1-ss(TOTAL-.5,TOTAL-.05,t)*.0
    return np.clip(f*k,0,255).astype(np.uint8)
def part(a):
    k,f0,f1=a;p=f'{WD}/part{k}.mkv'
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',p],stdin=subprocess.PIPE)
    for i in range(f0,f1):
        ff.stdin.write(frame(i/FPS).tobytes())
        if (i-f0)%100==0:print(k,i-f0,'/',f1-f0,flush=True)
    ff.stdin.close();assert ff.wait()==0;return p
if __name__=='__main__':
    from multiprocessing import Pool
    if sys.argv[2]=='--preview':
        import time
        def pv(t):
            z=time.time();Image.fromarray(frame(float(t))).save(f'{WD}/pv_{t}.png');return t,round(time.time()-z,2)
        with Pool(4) as p:print(p.map(pv,sys.argv[3].split(','),1))
    else:
        n=int(TOTAL*FPS);K=16;c=[n*i//K for i in range(K+1)]
        only=set(map(int,os.environ['PARTS'].split(','))) if os.environ.get('PARTS') else set(range(K)) # PARTS=14,15: chỉ dựng lại các đoạn này
        with Pool(4) as p:p.map(part,[(i,c[i],c[i+1]) for i in range(K) if i in only],1)
        ps=[f'{WD}/part{i}.mkv' for i in range(K)]
        open(WD+'/l.txt','w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in ps))
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',WD+'/l.txt','-i',WD+'/audio.wav','-c:v','libx264','-preset','medium','-crf','18','-maxrate','14M','-bufsize','28M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',f'{n/FPS}',sys.argv[2]],check=True);print('OK',sys.argv[2])
