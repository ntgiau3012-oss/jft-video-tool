"""Nhac nen tu tao + hieu ung + tron giong. Usage: python3 audio.py WORK  (can timeline.json, sfx.json, vo/)"""
import sys,json,wave,numpy as np,subprocess
W=sys.argv[1];SR=48000;TL=json.load(open(W+"/timeline.json"));FX=json.load(open(W+"/sfx.json"));T=TL["total"];N=int(T*SR)
rng=np.random.default_rng(3);mid=lambda m:440*2**((m-69)/12)
mu=np.zeros((N,2));fx=np.zeros((N,2));vo=np.zeros(N)
def add(b,s,t,g=1,pan=0):
    i=int(max(0,t)*SR);n=min(len(s),N-i)
    if n>0:
        if b.ndim==1:b[i:i+n]+=g*s[:n]
        else:b[i:i+n,0]+=g*s[:n]*(1-max(0,pan));b[i:i+n,1]+=g*s[:n]*(1+min(0,pan))
def lp(x,f):  # loc thong thap FFT
    X=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X/(1+(q/f)**4),len(x))
for l in TL["lines"]:
    w=wave.open(f"{W}/vo/{l['wav']}");a=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768;a=a[int(l["cut"][0]*SR):int(l["cut"][1]*SR)].copy();k=240;a[:k]*=np.linspace(0,1,k);a[-k:]*=np.linspace(1,0,k);add(vo,a,l["start"])
BP=96;bt=60/BP;prog=[(45,[57,60,64,71]),(41,[57,60,65,69]),(48,[55,60,64,67]),(43,[55,59,62,69])];t=0;b=0
def pad(f,d,det):
    n=int(d*SR);x=np.arange(n)/SR;e=np.minimum(x/.8,1)*np.minimum((d-x)/.9,1);return lp(sum(((f*(1+c)*x)%1-.5) for c in(-det,0,det)),900)*np.clip(e,0,1)
P={};pl=lambda m:np.sin(2*np.pi*mid(m)*(x:=np.arange(int(.5*SR))/SR))*np.exp(-x*9)*np.minimum(x/.003,1)+.3*np.sin(4*np.pi*mid(m)*x)*np.exp(-x*14)
x=np.arange(int(.45*SR))/SR;kick=np.sin(2*np.pi*(45*x+70/28*(1-np.exp(-28*x))))*np.exp(-x*9);hat=rng.standard_normal(int(.05*SR))*np.exp(-np.arange(int(.05*SR))/SR*90)
while t<T:
    root,ch=prog[b%4];d=8*bt
    if b%4 not in P:P[b%4]=[(pad(mid(m),d+.8,.004),pan) for m,pan in zip(ch,(-.5,.4,-.2,.6))]+[(lp(np.sin(2*np.pi*mid(root-12)*(y:=np.arange(int(d*SR))/SR))*np.clip(np.minimum(y/.1,(d-y)/.3),0,1),300),0)]
    for k,(p,pan) in enumerate(P[b%4]):add(mu,p,t,.045 if k<4 else .16,pan)
    for k in range(16):
        add(mu,pl(ch[[0,2,1,3][k%4]]+12*(1+(k%8>5))),t+k*bt/2,.05,(-.5,.5)[k%2])
        if b>0:
            if k%4==0:add(mu,kick,t+k*bt/2,.30)
            if k%2:add(mu,hat,t+k*bt/2,.035,.3)
    t+=d;b+=1
mu[-int(1.5*SR):]*=np.linspace(1,0,int(1.5*SR))[:,None]
n=int(.8*SR);z=np.linspace(0,1,n);wh=lp(rng.standard_normal(n),1400)*np.sin(np.pi*z**.7)**2
n=int(1.4*SR);x=np.arange(n)/SR;im=np.sin(2*np.pi*(38*x+90/12*(1-np.exp(-12*x))))*np.exp(-x*3.5)+.25*lp(rng.standard_normal(n),2500)*np.exp(-x*9)
x=np.arange(int(.12*SR))/SR;po=np.sin(2*np.pi*(500*x+2600*x*x))*np.exp(-x*38)
x=np.arange(int(1.1*SR))/SR;di=sum(a*np.sin(2*np.pi*f*x) for f,a in((1318.5,.6),(1975.5,.4),(2637,.2)))*np.exp(-x*5)*np.minimum(x/.002,1)
for k,s,g,o in(("whoosh",wh,.8,-.35),("impact",im,.55,0),("pop",po,.3,0),("ding",di,.17,0)):
    for q in FX[k]:add(fx,s,q+o,g)
act=np.convolve((np.abs(vo)>.015).astype(float)[::48],np.ones(300)/300,"same");duck=np.interp(np.arange(N),np.arange(len(act))*48,np.clip(act*2.5,0,1))
m=mu*(1-.5*duck)[:,None]*.85+fx*.75+(vo/np.abs(vo).max()*.8)[:,None]
m=np.tanh(m*1.05);wv=wave.open(W+"/mix.wav","wb");wv.setnchannels(2);wv.setsampwidth(2);wv.setframerate(SR);wv.writeframes((m*32000).astype(np.int16).tobytes());wv.close()
subprocess.run(["ffmpeg","-v","error","-y","-i",W+"/mix.wav","-af","loudnorm=I=-15:TP=-1.5:LRA=7","-ar","48000",W+"/audio.wav"],check=True)
