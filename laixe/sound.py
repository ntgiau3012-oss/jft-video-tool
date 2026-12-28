"""python3 sound.py WORKDIR : nhạc nền + tiếng động (tự tạo, không vướng bản quyền) + giọng đọc -> audio.wav (-14 LUFS)"""
import json,sys,wave,subprocess,numpy as np
WD=sys.argv[1]; D=json.load(open(WD+'/track.json')); SR=48000; vo=np.load(WD+'/vo.npy').astype(float); N=int(D['total']*SR); vo=np.pad(vo,(0,max(0,N-len(vo))))[:N]; rng=np.random.default_rng(5)
tt=lambda d:np.arange(int(d*SR))/SR; hz=lambda m:440*2**((m-69)/12)
def band(x,lo,hi): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/np.sqrt(1+(f/hi)**6)*(1-1/np.sqrt(1+(f/max(lo,1))**6)) ,len(x))
nz=lambda d:rng.standard_normal(int(d*SR)); nm=lambda x:x/np.abs(x).max(); env=lambda u,a,r:np.minimum(u/a,1)*np.exp(-u*r)
def sweep(d,f0,f1,pk=.55):
    """tiếng gió lướt: lọc nhiễu theo tần số trượt"""
    x=nz(d); n=len(x); out=np.zeros(n); W=2048; h=np.hanning(W)
    for i in range(0,n-W,W//2): p=i/n; out[i:i+W]+=band(x[i:i+W]*h,f0*(f1/f0)**p*.6,f0*(f1/f0)**p*1.6)
    u=np.linspace(0,1,n); return nm(out*np.where(u<pk,(u/pk)**2,((1-u)/(1-pk))**1.6))
def engine(d=1.7): u=tt(d); f=38+34*np.minimum(u/1.1,1); ph=np.cumsum(f)/SR*2*np.pi; return nm((sum(np.sin(ph*k+k)/k for k in(1,2,3,4,6))+band(nz(d),60,420)*.8)*np.minimum(u/.25,1)*np.minimum((d-u)/.6,1))
u=tt(1.3); S={'boom':nm(np.sin(2*np.pi*(42*u+9*(1-np.exp(-u*14))))*np.exp(-u*3.6)+band(nz(1.3),30,300)*np.exp(-u*8)*.7),'whoosh':sweep(.75,350,2600),'engine':engine(),'pass':sweep(1.6,900,260,.4)}
u=tt(.42); S['buzz']=nm(np.tanh(3*np.sin(2*np.pi*146*u))*(((u%.21)<.15)*1.)*.6+np.sin(2*np.pi*110*u)*((u%.21)<.15)); S['buzz']=nm(band(S['buzz'],80,1800))
u=tt(.7); S['brake']=nm(band(nz(.7),900,2600)*np.minimum(u/.05,1)*np.maximum(0,1-u/.7)**1.5+.35*np.sin(2*np.pi*(1250*u-260*u*u))*np.maximum(0,1-u/.7)**2)
u=tt(.05); S['blink']=nm(np.sin(2*np.pi*1500*u)*np.exp(-u*150)+nz(.05)*np.exp(-u*300)*.4); S['tick']=nm(np.sin(2*np.pi*2300*u)*np.exp(-u*120))
u=tt(.13); S['pop']=nm(np.sin(2*np.pi*(430*u+2600*u*u))*np.exp(-u*30)); u=tt(.4); S['thud']=nm(np.sin(2*np.pi*(62*u+5*(1-np.exp(-u*40))))*np.exp(-u*13)); S['card']=nm(np.pad(sweep(.28,700,2600),(0,1))+0)
u=tt(1.1); bl=lambda f,r:sum(np.sin(2*np.pi*f*k*u)*np.exp(-u*r*k)/k for k in(1,2.76,5.4)); S['bell']=nm(bl(2050,7)+np.roll(bl(2050,7),int(.13*SR))*(u>.13)); S['quiz']=nm(sum(np.where(u>=d,np.sin(2*np.pi*hz(m)*(u-d))*np.exp(-np.maximum(0,u-d)*5),0) for d,m in((0,76),(.13,81),(.26,88)))); S['ding']=nm(np.sin(2*np.pi*hz(88)*u)*np.exp(-u*6)+.4*np.sin(2*np.pi*hz(95)*u)*np.exp(-u*9))
# sa hình: chuông thiết bị chấm điểm, dây an toàn, cần xi nhan, cần số, phanh tay
u=tt(1.9); dl=lambda f,t0,r:np.where(u>=t0,sum(np.sin(2*np.pi*f*k*(u-t0))*np.exp(-np.maximum(0,u-t0)*r*(1+.5*k))/k**1.4 for k in(1,2,3.01)),0); S['bingbong']=nm(np.tanh(1.6*band(dl(659.3,0,2.2)+dl(523.3,.52,1.9),380,3600)))
u=tt(.16); S['tach']=nm(band(nz(.16),1400,7000)*(np.exp(-u*170)+.8*np.where(u>.045,np.exp(-np.maximum(0,u-.045)*150),0))+.5*np.sin(2*np.pi*2900*u)*np.exp(-u*90)); S['keoday']=nm(band(nz(1.2),900,4200)*np.sin(np.pi*tt(1.2)/1.2)**.7*(1+.4*np.sin(2*np.pi*31*tt(1.2)))); S['gat']=nm(band(nz(.16),300,2600)*np.exp(-u*75)+np.sin(2*np.pi*210*u)*np.exp(-u*60)); u=tt(.3); S['vaoso']=nm(band(nz(.3),180,1900)*(np.exp(-u*55)+1.2*np.where(u>.13,np.exp(-np.maximum(0,u-.13)*60),0))+.8*np.sin(2*np.pi*120*u)*np.where(u>.13,np.exp(-np.maximum(0,u-.13)*35),0))
u=tt(.6); S['phanhtay']=nm(sum(np.where(u>=d,band(nz(.6),700,4500)*np.exp(-np.maximum(0,u-d)*190),0)*g for d,g in((0,1),(.22,.6),(.40,1.2)))); S['role']=nm(band(nz(.05),900,5200)*np.exp(-tt(.05)*230)+.6*np.sin(2*np.pi*1150*tt(.05))*np.exp(-tt(.05)*170))
fx=np.zeros(N+SR*3)
def put(k,t,g): i=max(0,int(t*SR)); x=S[k]; n=min(len(x),len(fx)-i); fx[i:i+n]+=x[:n]*g if n>0 else 0
for t,k,g in D['sfx']: put(k,t,g)
for o in D['over']:
    k=o['t']
    if k=='label': put('pop',o['a'],.28)
    if k=='card': put('card',o['a'],.22); put('tick',o['a']+.2,.12)
    if k=='grid': [put('pop',o['a']+.04*i,.13) for i in range(15)]; put('ding',o['m'],.2)
    if k=='table': put('card',o['a'],.25); [put('ding',r[2],.13) for r in o['rows']]
    if k=='quiz': [put('pop',o['a']+d,.28) for d in(.9,1.5)]
    if k=='cta': put('ding',o['a'],.25)
    if k=='hook': put('thud',o['a']+.24,.4)
# nhạc: 100 BPM, vòng hợp âm sáng, gảy nhẹ, để giọng đọc nổi lên trên
L=np.zeros(N+SR*6); R=L.copy(); bt=.6
def add(x,t,g,p=0): i=int(t*SR); n=min(len(x),len(L)-i); (L.__setitem__(slice(i,i+n),L[i:i+n]+x[:n]*g*(1-max(0,p))),R.__setitem__(slice(i,i+n),R[i:i+n]+x[:n]*g*(1+min(0,p)))) if i<N else 0
CH=[(48,60,64,67,71),(45,60,64,67,69),(41,57,60,64,69),(43,59,62,65,69)]; P={}
def pad(c): u=tt(4*bt+1); x=sum(((hz(m)*(1+d)*u)%1)*2-1 for m in c[1:] for d in(-.003,.002)); return nm(band(x,120,850)*np.minimum(u/.5,1)*np.minimum((4*bt+1-u)/1,1))
def mar(m): u=tt(.6); return (np.sin(2*np.pi*hz(m)*u)*np.exp(-u*8)+.25*np.sin(2*np.pi*hz(m)*3.93*u)*np.exp(-u*22))*np.minimum(u/.002,1)
u=tt(.3); kick=np.sin(2*np.pi*(48*u+4*(1-np.exp(-u*40))))*np.exp(-u*12); sh=band(nz(.07),5000,14000)*np.exp(-tt(.07)*60); sh=nm(sh); snap=nm(band(nz(.14),1200,6000)*np.exp(-tt(.14)*32))
for b in range(int(D['total']/(4*bt))+1):
    c=CH[b%4]; T=b*4*bt; P.setdefault(b%4,pad(c)); add(P[b%4],T,.2)
    u=tt(bt*1.8); bs=np.sin(2*np.pi*hz(c[0]-12)*u)+.4*np.sin(2*np.pi*hz(c[0])*u); bs*=np.minimum(u/.01,1)*np.exp(-u*1.9)
    for k in(0,1.5,2.5): add(bs,T+k*bt,.24)
    for k,i in enumerate((1,3,2,4,3,2,4,3)): add(mar(c[i]+12),T+k*bt/2,.17 if k%2==0 else .11,(-.4,.4)[k%2])
    for k in range(4): add(kick,T+k*bt,.3 if k%2==0 else .0); add(snap,T+k*bt,.1 if k%2 else 0); add(sh,T+k*bt+bt/2,.05,.3)
# nền phố xá rất nhỏ + vài tiếng còi xa
amb=band(nz(N/SR),70,650)[:N]; amb=nm(np.pad(amb,(0,N-len(amb))))*.05
for t in (np.arange(5,D['total']-8,11.3) if not D.get('eng') else []): u=tt(.35); h=(np.sin(2*np.pi*420*u)+np.sin(2*np.pi*525*u))*np.minimum(u/.02,1)*np.minimum((.35-u)/.05,1); i=int(t*SR); amb[i:i+len(h)]+=band(h,200,1500)[:len(h)]*.012
if D.get('eng'):                                                    # tiếng máy nổ liên tục theo vòng tua + độ to
    e=np.array(D['eng'],float); ti=np.arange(N)/SR; rp=np.interp(ti,e[:,0],e[:,1]); vo_=np.interp(ti,e[:,0],e[:,2]); ph=2*np.pi*np.cumsum(rp/30)/SR; q=sum(np.sin(ph*k_+k_*1.7)/k_**.9 for k_ in(.5,1,1.5,2,3,4,6))+.5*band(rng.standard_normal(N),50,500)*(1+.6*np.sin(ph)); amb+=nm(band(q,45,900))*vo_
k=int(.16*SR); duck=1-.55*np.clip(np.convolve((np.abs(vo)>.012).astype(float),np.ones(k)/k,'same')*2.2,0,1); f=np.ones(N); f[-int(1.3*SR):]=np.linspace(1,0,int(1.3*SR)); vo=vo/np.abs(vo).max()
X=np.stack([(q[:N]*.55*D.get('nhac',1)*duck+amb*duck+fx[:N]*.62)*f+vo*.95 for q in(L,R)],1); X=np.tanh(X/np.abs(X).max()*1.5)
w=wave.open(WD+'/raw.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((X*30000).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg','-v','error','-y','-i',WD+'/raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=7','-ar',str(SR),WD+'/audio.wav'],check=True)
sp=np.convolve((np.abs(vo)>.02).astype(float),np.ones(2400)/2400,'same')>.2; bed=(L[:N]*.55*D.get('nhac',1)*duck+amb*duck+fx[:N]*.62)[sp]; print('giọng to hơn nền khi đang đọc:',round(20*np.log10(np.sqrt(np.mean((vo[sp]*.95)**2))/np.sqrt(np.mean(bed**2))),1),'dB (nên 9-14)')
