"""Nhạc vui 126 BPM (kalimba, bass, vỗ tay, huýt sáo) và tiếng động, tổng hợp bằng số. Cắt cảnh trùng phách."""
import numpy as np,wave,subprocess
from scipy.signal import fftconvolve,butter,sosfilt
def make(TL,clips,WD,SR):
    T=TL['total'];N=int((T+3)*SR);rng=np.random.default_rng(5);B=60/126;hz=lambda m:440*2**((m-69)/12);U=lambda d:np.arange(int(d*SR))/SR
    flt=lambda x,f,k='low':sosfilt(butter(2,f,k,fs=SR,output='sos'),x);noise=lambda d:rng.standard_normal(int(d*SR))
    mus,wet,fx=[np.zeros((2,N),np.float32) for _ in range(3)]
    def put(D,x,t,g=1,p=0):
        i=int(t*SR)
        if i<0: x=x[-i:];i=0
        n=min(len(x),N-i)
        if n>0: D[0,i:i+n]+=x[:n]*g*min(1,1-p);D[1,i:i+n]+=x[:n]*g*min(1,1+p)
    C={}
    def kal(m):
        if m not in C: u=U(1.1);f=hz(m);C[m]=(np.sin(2*np.pi*f*u)*np.exp(-u*5)+.35*np.sin(2*np.pi*f*2.01*u)*np.exp(-u*9)+.16*np.sin(2*np.pi*f*5.4*u)*np.exp(-u*32))*np.minimum(1,u/.002)
        return C[m]
    def uke(ch,up=0):
        x=np.zeros(int(.5*SR))
        for k,m in enumerate(ch[::-1] if up else ch):
            u=U(.45);f=hz(m);y=sum(np.sin(2*np.pi*f*h*u)*np.exp(-u*(7+3*h))/h for h in range(1,7));i=int(k*.011*SR);x[i:i+len(y)]+=y[:len(x)-i]*.3
        return x
    def bass(m,d): u=U(d);return np.tanh(1.8*np.sin(2*np.pi*hz(m)*u))*np.exp(-u*3)*np.minimum(1,u/.005)*np.minimum(1,(d-u)/.02)
    def whistle(m,d): u=U(d);f=hz(m)*(1+.006*np.sin(2*np.pi*5.6*u)*np.minimum(1,u*5))*(1-.03*np.exp(-u*40));return (np.sin(2*np.pi*np.cumsum(f)/SR)+flt(noise(d),[hz(m)*.9,hz(m)*1.1],'band')*.35)*np.minimum(1,u/.03)*np.minimum(1,(d-u)/.05)
    u=U(.3);kick=np.sin(2*np.pi*(50*u+8*(1-np.exp(-u*38))))*np.exp(-u*12);clap=flt(noise(.25),[900,5200],'band')*sum(np.where(U(.25)>=o,np.exp(-(U(.25)-o)*(110 if o<.02 else 24)),0) for o in(0,.011,.022));shk=flt(noise(.07),6000,'high')*np.exp(-U(.07)*55)
    # C G Am F: sáng, dễ nhún. "grow" đổi F G Em Am rồi về C
    P=[(48,[60,64,67,72]),(43,[59,62,67,71]),(45,[60,64,69,72]),(41,[60,65,69,72])];S={s['id']:s for s in TL['scenes']}
    beat=int(T/B)+1;hook=[(0,79,.5),(.5,76,.5),(1,79,.5),(1.5,84,1),(3,83,.5),(3.5,81,.5),(4,79,1),(5.5,74,.5),(6,76,1.5),(8,76,.5),(8.5,79,.5),(9,81,1),(10.5,79,.5),(11,76,.5),(12,77,.5),(12.5,81,.5),(13,79,1),(14,74,1.5)]
    at=lambda t:next((s for s in TL['scenes'] if s['start']<=t+.01<s['end']),TL['scenes'][-1])['id']
    for b in range(beat):
        t=b*B;r,c=P[(b//4)%4];i=at(t);soft=i=='grow';last=t>T-B*1.2
        if last: put(mus,uke(P[0][1]),t,.6);put(mus,kick,t,.8);put(wet,kal(84),t,.5);break
        if not soft: put(mus,kick,t,.75 if b%2==0 else .5)
        if b%2 and b>1: put(mus,clap,t,.34 if not soft else .15)
        for k in range(4): put(mus,shk,t+k*B/4+(.018 if k%2 else 0),(.05,.03,.1,.04)[k],.3)
        put(mus,bass(r-12+(12 if b%4==2 else 0),B*.9),t,.36);put(mus,bass(r-5 if b%4==3 else r,B*.4),t+B*.5,.2)
        put(mus,uke(c),t,.2,-.35);put(mus,uke(c,1),t+B/2+.01,.26,-.35)
        for k in range(2): m=c[[0,2,1,3,2,0,3,1][(b*2+k)%8]]+12;put(mus,kal(m),t+k*B/2,.16,.4);put(wet,kal(m),t+k*B/2,.12,-.3)
    ids=[s['id'] for s in TL['scenes']];end=ids[-1]
    for s in dict.fromkeys(('morning','fun',end) if 'morning' in S and 'fun' in S else (ids[len(ids)//4],ids[len(ids)*2//3],end)):
        t0=S[s]['start']
        for q,m,d in hook:
            if t0+q*B<min(T-B,S[s]['end']+(B*4 if s!=end else 0)): put(wet,whistle(m,d*B*.95),t0+q*B,.085 if s!='fun' else .11,.15)
    # tiếng động
    u=U(.16);pop=np.sin(2*np.pi*(380*u+2600*u*u))*np.exp(-u*24);ding=sum(np.sin(2*np.pi*f*U(1.2))*np.exp(-U(1.2)*(4+k*2))/(k+1) for k,f in enumerate((1318,1976,2637)));u=U(.4)
    who=flt(noise(.34),[500,4000],'band')*np.sin(np.pi*U(.34)/.34)**2;snap=flt(noise(.09),2500,'high')*np.exp(-U(.09)*45);coin=sum(np.sin(2*np.pi*f*U(.7))*np.exp(-U(.7)*(8+k*2)) for k,f in enumerate((1976,2637)))
    boing=np.sin(2*np.pi*(190*u+26*np.sin(2*np.pi*9*u)/(2*np.pi)*3))*np.exp(-u*7);tick=np.sin(2*np.pi*1900*U(.03))*np.exp(-U(.03)*170);sha=flt(noise(.2),4000,'high')*np.exp(-U(.2)*20)
    def gen(s):
        out=[]
        for j,g in enumerate(s['segs']):
            q=(s.get('shots') or [])[j:j+1];q=q[0] if q else {}
            w=lambda key,d:next((y[1] for y in g['words'] if key and y[0].lower().startswith(str(key).lower())),g['start']+d)
            if j or not s['ask']: out.append((boing if q.get('pose') in('worry','oops') else pop,g['start'],.35))
            if q.get('big'): out.append((snap,w(q.get('key'),.1),.4))
            if q.get('num'): a=w(q['num'].get('key'),.2);out+=[(tick,a-.1+n*.035,.2) for n in range(16)]+[(coin if '¥' in str(q['num']) or 'yên' in str(q['num']) else ding,a+.5,.16)]
            for n,i in enumerate(q.get('items',[])): out.append((ding,w(i.get('key') if isinstance(i,dict) else None,.15+n*.35),.1))
            if q.get('pose') in('joy','up'): out.append((ding,g['start']+.3,.12))
        return out
    for k,s in enumerate(TL['scenes']):
        g=s['segs'];o=s['start']
        if k: put(fx,who,o-.2,.42,-.4 if k%2 else .4);put(fx,snap,o,.3)
        if s['ask']: put(fx,pop,g[0]['start']-.05,.4,-.3)
        w=lambda j,x:next(y[1] for y in g[j]['words'] if y[0].lower().startswith(x))
        L={'hook':lambda:[(boing,g[0]['start']+.3,.3),(ding,g[1]['start']+.5,.12),(pop,g[2]['start'],.35)],
           'morning':lambda:[(pop,w(0,'22'),.4),(sum(np.pad(ding*x,(int(d*SR),int((.9-d)*SR))) for d,x in((0,1),(.22,.8),(.44,.6)))*.7,w(1,'tàu')-.1,.12),(boing,w(1,'trễ'),.3)],
           'work':lambda:[(boing,w(1,'sai'),.45),(ding,w(2,'chỉ'),.16),(coin,w(3,'thêm'),.12),(coin,w(3,'tiền'),.16)],
           'pay':lambda:[x for j,q in((1,'190'),(2,'220')) for x in [(tick,w(j,q)-.1+n*.035,.2) for n in range(16)]+[(coin,w(j,q)+.5,.2)]]+[(snap,w(3,x),.4) for x in('thuế','bảo','tiền')],
           'home':lambda:[(snap,w(1,'giảm'),.6),(pop,w(2,'phòng'),.35),(sha,w(2,'nấu'),.3),(ding,w(2,'phở'),.12)],
           'lang':lambda:[(boing,w(1,'gật'),.35)]+[(pop,w(2,'học')+n*.075,.22) for n in range(10)]+[(ding,w(2,'gọi'),.1),(ding,w(2,'khám'),.12)],
           'fun':lambda:[(ding,w(2,'hoa'),.12),(flt(noise(.8),1500)*np.exp(-U(.8)*6),w(2,'pháo'),.9),(sha,w(2,'lá'),.4),(flt(noise(.3),900)*np.exp(-U(.3)*18),w(2,'nghịch'),1.2)]+[(snap,w(2,x)-.05,.35) for x in('xuân','hè','thu','đông')],
           'grow':lambda:[(ding,w(1,x),.13) for x in('tiếng','tay','tự')],
           'start':lambda:[(snap,g[j]['start'],.5) for j in(1,2,3)]+[(ding,g[j]['end']-.1,.12) for j in(1,2,3)],
           'end':lambda:[(tick,w(0,'28')-.1+n*.035,.2) for n in range(18)]+[(ding,w(0,'28')+.6,.14),(pop,g[1]['start'],.4)],
           'contact':lambda:[(pop,g[0]['start']+.1,.4),(pop,g[1]['start'],.4)]+[(ding,g[1]['start']-.35+n*.13,.09) for n in range(3)]+[(snap,w(1,k),.4) for k in TL['contact']['phone'].split()]+[(ding,x['start'],.16) for x in g[2:]]}
        L=gen(s) if s.get('shots') or s['id'] not in L else L[s['id']]()
        for x,t,a in L: put(fx,x,t,a,rng.uniform(-.3,.3))
    u=U(1.1);ir=np.stack([flt(noise(1.1),6000)*np.exp(-u*6) for _ in(0,1)]);ir/=np.sqrt((ir**2).sum(1,keepdims=True));mus=mus+np.stack([fftconvolve(wet[c],ir[c])[:N] for c in(0,1)])+wet*.5
    vo=np.zeros(N)
    for t,a,v in clips: a=flt(a,90,'high');a=a/np.sqrt((a[np.abs(a)>.02]**2).mean())*(.14 if v=='mai' else .13);i=int(t*SR);vo[i:i+len(a)]+=a
    k=int(.2*SR);h=np.hanning(k);d=fftconvolve((np.abs(vo)>.012).astype(float),h/h.sum(),'same');mus*=.075/np.sqrt((mus**2).mean())
    x=(mus*(1-.6*np.clip(d*2.2,0,1))+fx*.3*(1-.25*np.clip(d*2,0,1))+vo)[:,:int(T*SR)];f=int(.35*SR);x[:,-f:]*=np.linspace(1,0,f);x=np.tanh(x*1.15);x/=np.abs(x).max()*1.05
    w=wave.open(WD+'/raw.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x.T*32000).astype(np.int16).tobytes());w.close()
    subprocess.run(['ffmpeg','-v','error','-y','-i',WD+'/raw.wav','-af','loudnorm=I=-14:TP=-1.3:LRA=8','-ar','48000',WD+'/audio.wav'],check=True)
