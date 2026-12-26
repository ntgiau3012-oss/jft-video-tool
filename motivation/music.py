"""Nhạc nền tự sáng tác (piano, dây, hợp xướng) khớp mạch kịch bản + trộn với giọng. python music.py WORKDIR"""
import sys,json,subprocess,wave,os,numpy as np,mido
wd=sys.argv[1];T=json.load(open(wd+'/timeline.json'));G=T['segs'];SR=48000;TOTAL=T['voice_end']+4.4;s=lambda i:G[i]['start']
ev=[] # (t,ch,note,vel,dur)
def n(t,ch,p,v,d):ev.append((max(0,t),ch,p,int(max(1,min(120,v))),d))
C={'C':(48,[60,64,67]),'G':(43,[59,62,67]),'Am':(45,[60,64,69]),'F':(41,[60,65,69]),'Dm':(50,[62,65,69]),'Em':(40,[59,64,67]),'G4':(43,[60,62,67]),'Am9':(45,[59,60,64]),'Fm':(41,[60,65,68])}
rng=np.random.default_rng(2)
def section(t0,t1,ch,mode,lv):
    b=(t1-t0)/len(ch)
    for i,c in enumerate(ch):
        t=t0+i*b;root,tr=C[c];g=lv*(.9+.2*i/max(1,len(ch)-1));h=lambda:rng.normal(0,.008);e=b/8
        pat={'soft':[0,None,1,None,2,None,1,None],'flow':[0,1,2,3,2,1,2,1],'sad':[2,None,None,1,None,0,None,None],'full':[0,1,2,3,4,3,2,1]}[mode]
        hi=tr+[tr[0]+12,tr[1]+12]
        n(t+h(),0,root,58*g,b);n(t+h(),0,root-12 if mode=='full' else root+7 if root+7<55 else root,44*g,b)
        for k,p in enumerate(pat):
            if p is not None:n(t+k*e+h(),0,hi[p]+(12 if mode in('flow','full') else 0),(50 if k%4==0 else 40)*g+rng.integers(-3,4),b*.6)
        for p in tr:n(t,1,p,(34 if mode in('soft','sad') else 50 if mode=='flow' else 66)*lv,b+.25)
        n(t,1,root,(38 if mode!='full' else 62)*lv,b+.25)
        if mode=='full':
            for p in tr[:3]:n(t,2,p,54*lv,b+.2)
            n(t,3,root,60*lv,b+.1)
        if mode=='flow':n(t,3,root,44*lv,b+.1)
def mel(t0,b,seq,v,o=0):
    t=t0
    for p,l in seq:
        if p:n(t,4,p+o,v,l*b*1.05);n(t+.01,0,p+o,v*.8,l*b)
        t+=l*b
section(0,s(2)-.3,['Am9','F'],'soft',1.0)
section(s(2)-.3,s(7)-.2,['C','G','Am','F','C','G'],'flow',.85)
section(s(7)-.2,s(11)-.35,['Am','Em','F','Dm','G4'],'sad',.95)
section(s(11)-.35,s(16)-.2,['F','G','Am','F','C'],'flow',1.0)
section(s(16)-.2,s(20)-.2,['Dm','Am','F','C','G'],'flow',1.08)
section(s(20)-.2,s(23)-.35,['Am9','F','G4'],'soft',.95)
end=s(25)-.15;section(s(23)-.35,end,['F','G','C'],'full',1.1)
section(end,TOTAL-2.2,['F','G','Am'],'full',.95);
for p in(36,48,55,60,64,67,72,76):n(TOTAL-2.2,0,p,52,2.4)
for p in(48,60,64,67):n(TOTAL-2.2,1,p,58,2.2)
b=(end-s(23)+.35)/12;mel(s(23)-.35,b,[(72,1.5),(76,.5),(77,2),(79,2),(74,2),(76,4)],52)
b=(s(16)-.2-s(11)+.35)/20;mel(s(11)-.35,b,[(None,2),(69,2),(71,3),(67,1),(72,3),(71,1),(69,4),(67,4)],36)
mf=mido.MidiFile(ticks_per_beat=480);tr=mido.MidiTrack();mf.tracks.append(tr) # 120bpm: 960 tick/giây
m=[(0,0,mido.Message('program_change',channel=c,program=p)) for c,p in((0,0),(1,48),(2,52),(3,42),(4,40))]
for c,v,rv,pn in((0,104,70,60),(1,82,90,64),(2,66,100,64),(3,80,80,70),(4,62,100,52)):
    m+=[(0,1,mido.Message('control_change',channel=c,control=k,value=x)) for k,x in((7,v),(91,rv),(10,pn),(11,120))]
for t,c,p,v,d in ev:m+=[(int(t*960)+2,3,mido.Message('note_on',channel=c,note=p,velocity=v)),(int((t+d)*960)+1,2,mido.Message('note_off',channel=c,note=p))]
m.sort(key=lambda x:(x[0],x[1]));last=0
for t,_,x in m:x.time=t-last;last=t;tr.append(x)
mf.save(wd+'/m.mid')
subprocess.run(['fluidsynth','-ni','-q','-g','0.7','-r',str(SR),'-o','synth.reverb.room-size=0.75','-o','synth.reverb.level=0.6','-F',wd+'/m.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',wd+'/m.mid'],check=True)
def rd(cmd):return np.frombuffer(subprocess.run(['ffmpeg','-v','error',*cmd,'-ar',str(SR),'-ac','2','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
N=int(TOTAL*SR);fit=lambda a:np.pad(a[:N],((0,max(0,N-len(a))),(0,0)))
M=fit(rd(['-i',wd+'/m.wav','-af','highpass=f=35,equalizer=f=2500:t=q:w=1:g=-3']))
V=fit(rd(['-i',wd+'/voice.wav','-af','highpass=f=70,equalizer=f=170:t=q:w=1:g=2.5,equalizer=f=3200:t=q:w=1.2:g=1.5,acompressor=threshold=-20dB:ratio=2.6:attack=8:release=140:makeup=1.8,aecho=0.9:0.5:38|61:0.07|0.045']))
S=np.zeros(N,np.float32);r=np.random.default_rng(1)
def add(a,t,g):
    i=int(t*SR);a=a[-i:] if i<0 else a;i=max(0,i);j=min(N,i+len(a));S[i:j]+=(a[:j-i]*g).astype(np.float32)
def lp(x,k):return np.convolve(x,np.hanning(k)/np.hanning(k).sum(),'same')
def whoosh(t,d=.7,g=.35):
    q=int(d*SR);x=np.linspace(0,1,q);a=lp(r.standard_normal(q),40);add(a/np.abs(a).max()*np.sin(np.pi*x**1.5)**2,t-d*.6,g)
def boom(t,g=.5):
    x=np.arange(int(2.2*SR))/SR;add(np.sin(2*np.pi*(38*x+22*(1-np.exp(-x*9))/9*3))*np.exp(-x*2.3)*np.minimum(1,x/.005),t,g)
def rise(t,d=1.6,g=.22):
    q=int(d*SR);x=np.linspace(0,1,q);a=lp(r.standard_normal(q),14);add(a/np.abs(a).max()*x**3,t-d,g)
def chalk(t,d=.3,g=.05): # tiếng bút dạ
    q=int(d*SR);a=r.standard_normal(q)-lp(r.standard_normal(q),9);x=np.linspace(0,1,q);add(a/np.abs(a).max()*np.sin(np.pi*x)*(.6+.4*np.sin(x*40)),t,g)
boom(0,.45)
for i in(2,7,11,23):whoosh(s(i)-.2);boom(s(i)-.2,.4)
rise(s(11)-.3);rise(s(23)-.3,2.0,.3)
for i in(3,5,9,14,17,22,24):whoosh(s(i)-.1,.5,.13)
for t in(s(2)+.6,s(2)+1.6,s(2)+2.4,s(2)+3.0):boom(t,.10)
for sg in G:
    w=[x[2].strip(',.:?').lower() for x in sg['words']]
    for h in sg.get('hl',[]):
        q=h.lower().split()
        for i in range(len(w)-len(q)+1):
            if w[i:i+len(q)]==q:chalk(sg['words'][i][0],max(.2,sg['words'][i+len(q)-1][1]-sg['words'][i][0]));break
def rain(t0,t1,g):
    q=int((t1-t0)*SR);a=r.standard_normal(q);a=a-lp(a,31);f=np.minimum(1,np.minimum(np.arange(q),np.arange(q)[::-1])/(.5*SR));add(a*f*.12,t0,g)
rain(s(7)-.3,s(11)-.2,.13)
# hạ nhạc khi có giọng
e=np.abs(V).max(1);hop=480;e=e[:N//hop*hop].reshape(-1,hop).max(1);e=np.convolve((e>.02).astype(float),np.hanning(60)/np.hanning(60).sum(),'same');e=np.interp(np.arange(N),np.arange(len(e))*hop,e)
V=V/np.abs(V).max()*.85;M=M/np.sqrt((M**2).mean())*.075
mx=V+M*(1-.42*e)[:,None]+S[:,None]*.8
fo=int(1.0*SR);mx[-fo:]*=np.linspace(1,0,fo)[:,None]
import re
raw=mx.astype(np.float32).tobytes();A=['-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af'];gain=0
for _ in range(3): # đưa về -14 LUFS bằng khuếch đại đều + chặn đỉnh, giữ nguyên độ động
    af=f'volume={gain}dB,alimiter=limit=0.8:level=false:attack=3:release=80'
    r_=subprocess.run(['ffmpeg','-hide_banner','-nostats',*A,af+',ebur128=framelog=quiet','-f','null','-'],input=raw,capture_output=True).stderr.decode()
    gain+=-14-float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r_)[-1])
subprocess.run(['ffmpeg','-v','error','-y',*A,f'volume={gain}dB,alimiter=limit=0.8:level=false:attack=3:release=80',wd+'/audio.wav'],input=raw,check=True)
db=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9);act=e>.9
print('giọng/nhạc khi đọc (dB):',round(db(V[act]),1),round(db((M*(1-.42*e)[:,None])[act]),1))
