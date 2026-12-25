"""Nhạc (piano, dây, đàn gảy ngũ cung) và mọi hiệu ứng đều tổng hợp bằng số nên không vướng bản quyền."""
import numpy as np,wave,subprocess
from scipy.signal import fftconvolve,butter,sosfilt
def make(TL,clips,WD,SR):
    T=TL['total'];N=int((T+4)*SR);rng=np.random.default_rng(7);S={s['id']:s for s in TL['scenes']};hz=lambda m:440*2**((m-69)/12);U=lambda d:np.arange(int(d*SR))/SR
    def flt(x,f,k='low'): return sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
    noise=lambda d:rng.standard_normal(int(d*SR))
    dry=np.zeros((2,N),np.float32);wet=np.zeros((2,N),np.float32);fx=np.zeros((2,N),np.float32);fxw=np.zeros((2,N),np.float32);amb=np.zeros((2,N),np.float32)
    def put(B,x,t,g=1,p=0):
        i=int(t*SR)
        if i<0: x=x[-i:];i=0
        n=min(len(x),N-i)
        if n>0: B[0,i:i+n]+=x[:n]*g*min(1,1-p);B[1,i:i+n]+=x[:n]*g*min(1,1+p)
    env=lambda u,d,a,r:np.minimum(1,u/a)*np.minimum(1,np.maximum(0,(d-u)/r))
    PC={}
    def piano(m,d=3.2):
        if m not in PC:
            u=U(d);f=hz(m);x=0
            for k in range(1,9): x=x+np.sin(2*np.pi*f*k*(1+.0004*k*k)*u+k)*np.exp(-u*(.9+.55*k)*(f/260)**.4)/k**1.75
            x+=flt(noise(d),1200)*np.exp(-u*90)*.25; PC[m]=x*np.minimum(1,u/.004)*np.minimum(1,(d-u)/.3)*.5
        return PC[m]
    def strings(ch,d,br=1600):
        u=U(d+1.4);x=0
        for m in ch:
            for k,dt in enumerate((-.0035,.0,.0041)):
                f=hz(m)*(1+dt);v=1+.0025*np.sin(2*np.pi*(4.6+k*.3)*u+k);ph=np.cumsum(f*v)/SR;x=x+(2*(ph%1)-1)
        return flt(flt(x,br),br*1.6)*env(u,d+1.4,1.1,1.3)/len(ch)/2.2
    def pluck(m,d=2.2,bend=0):
        u=U(d);f=hz(m)*(1+bend*.0595*np.clip((u-.16)/.12,0,1)+.004*np.sin(2*np.pi*5.5*u)*np.clip((u-.3)*2,0,1));ph=2*np.pi*np.cumsum(f)/SR
        return sum(np.sin(k*ph)*np.exp(-u*(1.6+k*.9))*abs(np.sin(k*.42))/k**.8 for k in range(1,11))*np.minimum(1,u/.002)*.45
    B=60/72;bar=4*B
    # hòa âm theo mạch truyện: Am F C G (kìm) -> Dm.. (nợ, giao thừa) -> F G Em Am -> C trưởng (bình minh)
    CH={'Am':[45,57,60,64],'F':[41,57,60,65],'C':[48,55,60,64],'G':[43,55,59,62],'Dm':[38,57,62,65],'Em':[40,55,59,64],'Fm':[41,56,60,65]}
    P={'hook':('Am','F'),'dorm':('Am','F','C'),'bike':('F','G','Am','C'),'factory':('Am','Am','F','F'),'pay':('Dm','Am','F','Em'),'tet':('F','C','Dm','Em'),'me':('Am','F','C','G'),'two':('F','G','Am','F'),'dawn':('C','G','Am','F'),'end':('C','F','C','C')}
    lev={'hook':(.5,.18),'dorm':(.45,.25),'bike':(.6,.35),'factory':(.4,.3),'pay':(.55,.3),'tet':(.5,.3),'me':(.55,.5),'two':(.8,.9),'dawn':(.75,.75),'end':(.6,.5)}
    for sc in TL['scenes']:
        i=sc['id'];D=sc['end']-sc['start'];n=max(1,round(D/bar));L=D/n;b=L/4;pg,sg=lev[i]
        for k in range(n):
            c=CH[P[i][k%len(P[i])]];t0=sc['start']+k*L;put(wet,strings(c[1:],L,2300 if sg>.7 else 1100),t0,.34*sg);put(dry,strings([c[0]],L,420),t0,.4*sg)
            put(dry,piano(c[0]),t0,.42*pg,-.15);put(wet,piano(c[0]),t0,.3*pg)
            pat=[(0,c[1]+12),(1,c[2]+12),(1.5,c[3]+12),(2.5,c[2]+12),(3,c[1]+12)] if sg<.7 else [(q/2,c[1+[0,1,2,1][q%4]]+12+(12 if q in(3,6) else 0)) for q in range(8)]
            for q,m in pat: h=rng.uniform(-.012,.012);put(dry,piano(m),t0+q*b+h,.24*pg,.2);put(wet,piano(m),t0+q*b+h,.28*pg,-.2)
        # chủ đề của mẹ: đàn gảy ngũ cung, chỉ vang khi quê nhà hiện ra
        mel={'dorm':[(3.6,69,0),(4.5,72,0),(5.3,76,1)],'tet':[(1.2,76,0),(1.9,79,1),(2.9,76,0),(3.7,74,0)],'me':[(4.6,69,0),(5.2,72,0),(5.8,76,1),(7.2,74,0),(7.9,72,0),(8.8,69,0),(10.6,76,0),(11.2,79,1),(12.4,81,0),(13.2,79,0)],'two':[(.8,76,0),(1.5,79,0),(2.2,81,1),(3.2,84,0),(4,83,0),(4.7,79,0),(5.5,76,0),(6.3,81,1)],'dawn':[(6.4,79,0),(7,84,0),(7.8,88,1),(9,86,0),(9.8,84,0),(10.8,79,0),(12,84,0)],'end':[(1,76,0),(1.8,79,0),(2.6,84,0),(6,88,0)]}.get(i,[])
        for q,m,be in mel: put(dry,pluck(m,bend=be),sc['start']+q,.15,.3);put(wet,pluck(m,bend=be),sc['start']+q,.3,.1)
    # xưởng: nhịp máy dồn dần
    f=S['factory'];u=U(.35);kick=np.sin(2*np.pi*(52*u+9*(1-np.exp(-u*30))))*np.exp(-u*11);clank=sum(np.sin(2*np.pi*q*u) for q in(523,1187,1931,2790))*np.exp(-u*26)/4;hiss=flt(noise(.3),3500,'high')*np.exp(-U(.3)*16)
    t=f['start']+.2;q=0
    while t<f['end']-.1: put(fx,kick,t,.55);put(fxw,clank,t+B/2,.12,.4 if q%2 else -.4);put(fx,hiss,t+B*.75,.08,-.3);t+=B/2 if t>f['segs'][1]['start'] else B;q+=1
    # nền âm thanh từng nơi
    def bed(x,a,b,g,fi=.6):
        n=int((b-a)*SR);x=np.resize(x,n)*env(np.arange(n)/SR,b-a,fi,fi);put(amb,x,a,g)
    LNG=noise(16);u=U(16);wind=flt(flt(LNG,520),160,'high')*(1+.6*np.sin(2*np.pi*.17*u)+.3*np.sin(2*np.pi*.41*u));mach=flt(LNG,190)*(1+.5*np.sin(2*np.pi*2.4*u));sea=flt(LNG,900)*(.5+.5*np.sin(2*np.pi*.16*u))**2;cr=np.sin(2*np.pi*4350*u)*(np.sin(2*np.pi*17*u)>.2)*(np.sin(2*np.pi*.9*u)>.1)
    for i,g in(('hook',.08),('dorm',.35),('bike',.62)): bed(wind,S[i]['start'],S[i]['end']+.5,g)
    bed(mach,f['start'],f['end'],1.1);bed(sea,S['me']['start']-.3,S['me']['start']+4.6,.8);bed(cr,S['me']['start']+4,S['me']['end'],.012);bed(wind,S['tet']['start'],S['tet']['end'],.12);bed(sea,S['two']['start'],S['two']['end'],.3)
    # gõ phím, xóa, gửi
    u=U(.05);key=(flt(noise(.05),2600)*np.exp(-u*130)*1.2+np.sin(2*np.pi*310*u)*np.exp(-u*110)*.5);dele=(np.sin(2*np.pi*(900*u-5200*u*u))*np.exp(-u*85)*.55+flt(noise(.05),5000)*np.exp(-u*170)*.6)
    u=U(.5);send=np.sin(2*np.pi*(420*u+760*u*u))*np.exp(-u*9)*np.minimum(1,u/.01);ding=sum(np.sin(2*np.pi*r*U(1.8))*np.exp(-U(1.8)*(3+k*2))/(k+1) for k,r in enumerate((1046,1568,2093)))
    u=U(1.6);ash=np.sin(2*np.pi*(1400*u+500*u*u))*np.exp(-u*3)*(.5+.5*np.sin(2*np.pi*19*u))
    for sc in TL['scenes']:
        for m in sc['msg']:
            nd,ns=len(m['del']),len(m['send'])
            for k in range(nd): put(fx,key,m['a']+(m['b']-m['a'])*k/nd,.34*rng.uniform(.7,1.1),rng.uniform(-.3,.3));put(fx,dele,m['c']+(m['d']-m['c'])*k/nd,.42*(1-.3*k/nd),.3-.6*k/nd)
            if nd: put(fxw,ash,m['c'],.07)
            for k in range(ns): put(fx,key,m['e']+(m['f']-m['e'])*k/ns,.32*rng.uniform(.7,1.1),rng.uniform(-.3,.3))
            put(fx,send,m['g'],.32);put(fxw,ding,m['g']+.12,.06 if nd else .2)
    # chuyển cảnh
    def woosh(d,a=250,b=3500,rev=0):
        x=noise(d);u=U(d);X=0
        for k,fc in enumerate(np.geomspace(a,b,6)): c=(k+.5)/6;X=X+flt(x,[fc*.7,fc*1.4],'band')*np.exp(-((u/d-(1-c if rev else c))/.2)**2)
        return X/np.abs(X).max()
    u=U(2.4);boom=np.sin(2*np.pi*(36*u+6*(1-np.exp(-u*10))))*np.exp(-u*2.4)*np.minimum(1,u/.004)
    def rise(d): u=U(d);return woosh(d,300,6000)*.4+flt(noise(d),4200)*(u/d)**3*.35
    st=lambda i:S[i]['start']
    put(fx,boom,.02,.5);put(fx,np.sin(2*np.pi*(1800*U(.35)-2400*U(.35)**2))*np.exp(-U(.35)*9),st('dorm')-.1,.13)
    a=U(.09);bp=np.sign(np.sin(2*np.pi*1980*a))*.5*env(a,.09,.004,.02)
    for r in range(2):
        for k in range(4): put(fx,flt(bp,5000),st('dorm')+.55+r*.85+k*.13,.10)
    for i in('bike',): put(fx,woosh(.55),st(i)-.05,.34,-.3);put(fx,woosh(.5),st(i)+.3,.34,.3)
    u=U(.03);ck=flt(noise(.03),4500,'high')*np.exp(-u*220)
    t=st('bike')
    while t<S['bike']['end']: put(fx,ck,t,.09,.2);t+=.115
    put(fx,woosh(.9),st('factory')-.35,.5);put(fx,boom,st('factory')+.35,.7)
    y=f['segs'][1]['end']-.62;put(fx,boom,y,.9);put(fxw,flt(noise(.5),900)*np.exp(-U(.5)*9),y,.7)
    for k in range(34): d=.12+rng.random()*.3;v=U(d);put(fxw,np.sin(2*np.pi*rng.uniform(2200,7800)*v)*np.exp(-v*rng.uniform(16,40)),st('pay')+rng.random()**2*.8,.10,rng.uniform(-.8,.8))
    put(fx,flt(noise(.4),2500,'high')*np.exp(-U(.4)*14),st('pay'),.4)
    for k in range(9): put(fx,flt(noise(.05),3000)*np.exp(-U(.05)*70),st('pay')+.55+k*.075,.3)
    g=S['pay']['segs'];rip=flt(noise(.32),1800,'high')*(rng.random(int(.32*SR))>.55)*env(U(.32),.32,.02,.2)
    for x in PAYT(g): put(fx,rip,x,.34,-.2);put(fx,kick,x+.03,.35)
    v=U(1.6);coin=sum(np.sin(2*np.pi*q*v)*np.exp(-v*(4+k*2))/(k+1) for k,q in enumerate((2637,3951,5588)));put(fxw,coin,g[3]['start']+.1,.26);put(fxw,coin,S['pay']['end']-.25,.2);put(fx,woosh(.9),S['pay']['end']-.2,.4)
    v=U(1.5);fwk=flt(noise(1.5),420)*np.exp(-v*5)*2.4+flt(noise(1.5),2600,'high')*(rng.random(len(v))>.985)*np.exp(-v*2.2)*3
    e=S['tet']['segs'][2]['end']+.5
    for k in range(3):
        for h in(0,.5,1.05,1.6,2.0,2.5):
            x=st('tet')+k*3+h+.3
            if x<e: put(fxw,flt(fwk,1900),x,.17,rng.uniform(-.6,.6))
    put(fx,send[::-1],e,.2)
    put(fx,rise(1.3),st('me')-1.0,.55);put(fx,boom,st('me')+.35,.75);put(fx,woosh(1.2,2500,200),st('me')+.3,.35)
    put(fx,woosh(.8,300,2500),st('two')-.3,.4);put(fx,rise(2.2),S['two']['segs'][1]['end']-.3,.4);put(fxw,ash,S['two']['segs'][1]['end']+.3,.12);put(fx,boom,S['two']['segs'][1]['end']+1.9,.6)
    put(fx,rise(1.5),st('dawn')-1.35,.5);put(fx,boom,st('dawn')+.2,.6)
    hb=np.sin(2*np.pi*48*U(.22))*np.exp(-U(.22)*16);m=S['dawn']['msg'][0]
    for k in range(4): put(fx,hb,m['a']+k*.8,.8);put(fx,hb,m['a']+k*.8+.22,.5)
    put(fx,woosh(1.6),st('end')-.6,.3)
    # vang phòng
    u=U(2.6);ir=np.stack([flt(noise(2.6),5200)*np.exp(-u*2.5) for _ in(0,1)]);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
    rv=lambda b:np.stack([fftconvolve(b[c],ir[c])[:N] for c in(0,1)])
    mus=dry+rv(wet)*.95;sfx=fx+rv(fxw)*1.1
    vo=np.zeros(N);vd=np.zeros(N)
    for t,a,v in clips:
        a=flt(a,75,'high');a=a/np.sqrt((a[np.abs(a)>.02]**2).mean())*.13;i=int(t*SR);vo[i:i+len(a)]+=a;vd[i:i+len(a)]+=a*(.3 if v=='me' else .16)
    room=rv(np.stack([vd,vd]))*.5
    k=int(.35*SR);p=np.abs(vo)>.012;d=fftconvolve(p.astype(float),np.hanning(k)/np.hanning(k).sum(),'same');duck=1-.64*np.clip(d*2.2,0,1)
    # khoảng lặng trước khi Nam trả lời "Sang năm"
    q=S['tet']['segs'];tt=np.arange(N)/SR;hush=1-.8*np.clip((tt-q[1]['end']+.2)/.4,0,1)*np.clip((q[2]['end']+.5-tt)/.8,0,1)
    mus*=.17/np.sqrt((mus**2).mean())*.42;x=mus*duck*hush+sfx*.42*(1-.25*np.clip(d*2,0,1))+amb*.16*duck+vo+room
    x=x[:,:int(T*SR)];fo=int(1.6*SR);x[:,-fo:]*=np.linspace(1,0,fo);x=np.tanh(x*1.1);x/=np.abs(x).max()*1.05
    for n,y in(('raw',x),):
        w=wave.open(f'{WD}/{n}.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y.T*32000).astype(np.int16).tobytes());w.close()
    subprocess.run(['ffmpeg','-v','error','-y','-i',WD+'/raw.wav','-af','loudnorm=I=-14.5:TP=-1.3:LRA=9','-ar','48000',WD+'/audio.wav'],check=True)
def PAYT(g):
    """mốc 5 khoản trừ: thuế, bảo hiểm, nhà (câu 2), nợ, gửi về (câu 3). main JS dùng cùng công thức."""
    a,b=g[1],g[2];w=lambda s,k:[x[1] for x in s['words'] if x[0].lower().startswith(k)]
    return [w(a,'thuế')[0],w(a,'bảo')[0],w(a,'tiền')[0],w(b,'nợ')[0],w(b,'gửi')[0]]
