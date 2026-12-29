"""Giọng đọc + mốc thời gian + nhạc/hiệu ứng cho 1 tập BĐS/hạ tầng.
python3 build.py episodes/x.json WORKDIR     Lời đọc: "Metro số {2S|hai ét} dài {34 km|ba mươi bốn ki lô mét}." -> phụ đề hiện vế trái, giọng đọc vế phải."""
import asyncio,json,os,re,subprocess,sys,wave,hashlib,certifi,numpy as np
CA=os.environ.get('SSL_CERT_FILE') or os.environ.get('CURL_CA_BUNDLE')
if CA and os.path.exists(CA): certifi.where=lambda:CA
import edge_tts
EPF,WD=sys.argv[1:3]; EP=json.load(open(EPF,encoding='utf-8')); SR=44100; CF=os.path.join(os.path.dirname(os.path.abspath(__file__)),'contact.json')
if os.path.exists(CF): EP['contact']=json.load(open(CF,encoding='utf-8'))
if EP.get('contact',{}).get('url'):
    import segno; EP['contact']['qr']=segno.make(EP['contact']['url'],error='m',micro=False).svg_data_uri(border=4,scale=10,dark='#0b1730',light='#fff')
for sc in EP['scenes']:
    if 'contact' not in EP: sc['els']=[e for e in sc.get('els',[]) if e['t']!='contact']; sc['vo']=[l for l in sc.get('vo',[]) if '@FB' not in l]
    else: sc['vo']=[l.replace('@FB',EP['contact']['facebook']) for l in sc.get('vo',[])]
os.makedirs(WD+'/vo',exist_ok=True); HERE=os.path.dirname(os.path.abspath(__file__))
def wavread(p,af='anull'):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-af',af,'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.int16)/32768.
norm=lambda s:re.sub(r'[\W_]','',s.lower())
def toks(t):
    out=[]
    for m in re.finditer(r'\{([^|}]*)\|([^}]*)\}([^\s{]*)|(\S+)',t):
        if m[4]: out.append((m[4],m[4]))
        else: out.append((m[1]+(m[3] or ''),m[2]+(m[3] or '')))
    return out
# kiểu đọc: rate/pitch cho máy đọc + bộ lọc làm sáng, nén cho chắc tiếng. Tập nào ghi sẵn "rate"/"pitch"/"name" thì giữ theo tập đó
STYLES={'tin-tuc':{'name':'vi-VN-NamMinhNeural','rate':'+17%','pitch':'+12Hz','gap':.12,'af':'highpass=f=85,equalizer=f=170:t=q:w=0.9:g=-4,equalizer=f=1500:t=q:w=0.9:g=3.5,equalizer=f=3200:t=q:w=0.9:g=5,treble=g=4:f=6500,acompressor=threshold=-21dB:ratio=3.2:attack=6:release=110:makeup=2.2,alimiter=limit=0.95:level=false'}}
V=EP.get('voice') or {'name':'vi-VN-NamMinhNeural','rate':'+16%'}
if 'style' in V: V={**STYLES[V['style']],**{k:v for k,v in V.items() if k!='style'}}
AF=V.pop('af','anull') if 'af' in V else 'anull'; GAP=V.pop('gap',.16)
async def tts(text):
    k=hashlib.md5((text+json.dumps(V)).encode()).hexdigest()[:12]; f=f'{WD}/vo/{k}'
    if not os.path.exists(f+'.json'):
        c=edge_tts.Communicate(text,V.get('name','vi-VN-NamMinhNeural'),rate=V.get('rate','+14%'),pitch=V.get('pitch','+0Hz'),boundary='WordBoundary',receive_timeout=8,connect_timeout=8); w=[]
        with open(f+'.mp3','wb') as o:
            async for x in c.stream():
                if x['type']=='audio': o.write(x['data'])
                else: w.append([x['text'],x['offset']/1e7,(x['offset']+x['duration'])/1e7])
        json.dump(w,open(f+'.json','w'),ensure_ascii=False)
    return f
async def allt():
    s=asyncio.Semaphore(4)
    async def g(x):
        for k in range(14):  # dịch vụ hay treo từng câu: bỏ sớm, thử lại nhiều lần
            try:
                async with s: return await tts(x)
            except (edge_tts.exceptions.EdgeTTSException,OSError,asyncio.TimeoutError):
                if k==13: raise
                await asyncio.sleep(1+k*.5)
    return await asyncio.gather(*[g(' '.join(b for _,b in toks(l))) for sc in EP['scenes'] for l in sc.get('vo',[])])
F=iter(asyncio.run(allt())); clips=[]; TL={'scenes':[]}; t=0
for sc in EP['scenes']:
    st=t; t+=sc.get('pre',.15); segs=[]
    for l in sc.get('vo',[]):
        f=next(F); a=wavread(f+'.mp3',AF); W=json.load(open(f+'.json')); s0=W[0][1]; e0=W[-1][2]; a=a[int(max(0,s0-.04)*SR):int((e0+.09)*SR)]; b=t-max(0,s0-.04); clips.append((t,a))
        T=toks(l); pos=[];n=0
        for x,y,z in W: pos.append((n,y)); n+=len(norm(x))
        ws=[];n=0
        for d,sp in T:
            y=[q for p,q in pos if p<=n] or [s0]; ws.append([d,round(b+y[-1],3)]); n+=len(norm(sp))
        segs.append({'start':round(t,3),'end':round(b+e0,3),'words':ws}); t=b+e0+sc.get('gap',GAP)
    t=max(t+sc.get('post',.12),st+sc.get('min',0)); TL['scenes'].append({'start':round(st,3),'dur':round(t-st,3),'segs':segs})
TL['total']=round(t,3); N=int(t*SR); vo=np.zeros(N+SR*3)
for x,a in clips: i=int(x*SR); vo[i:i+len(a)]+=a
vo=vo[:N]; open(WD+'/timeline.js','w').write('window.TL='+json.dumps(TL,ensure_ascii=False)+';'); open(WD+'/episode.js','w').write('window.EP='+json.dumps(EP,ensure_ascii=False)+';')
# ---- nhạc nền điện ảnh/công nghệ (tự tạo, không vướng bản quyền) ----
rng=np.random.default_rng(3); L=np.zeros(N+SR*6);Rr=np.zeros(N+SR*6); BPM=EP.get('bpm',104); bt=60/BPM; hz=lambda m:440*2**((m-69)/12)
def add(x,t0,g=1,p=0):
    i=int(t0*SR)
    if 0<=i<N: n=min(len(x),len(L)-i); L[i:i+n]+=x[:n]*g*(1-max(0,p)); Rr[i:i+n]+=x[:n]*g*(1+min(0,p))
def lp(x,fc):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(f/fc)**4)**.5,len(x))
def saw(f,n,d=0): t_=np.arange(n)/SR; return 2*((f*(1+d)*t_)%1)-1
CH=[[45,57,60,64,71],[41,57,60,65,69],[48,55,60,64,67],[43,55,59,62,69]]; bars=int(t/(4*bt))+1; cache={}
def pad(c):
    n=int((4*bt+1.2)*SR); x=sum(saw(hz(m),n,d) for m in c[1:] for d in(-.004,.003,.006)); e=np.minimum(np.arange(n)/SR/.6,1)*np.minimum((n-np.arange(n))/SR/1.1,1); return lp(x,900)*e/14
def pl(m,g=1): n=int(.5*SR);u=np.arange(n)/SR; return (np.sin(2*np.pi*hz(m)*u)+.35*np.sin(4*np.pi*hz(m)*u)+.12*np.sin(6*np.pi*hz(m)*u))*np.exp(-u*9)*np.minimum(u/.003,1)
u=np.arange(int(.42*SR))/SR; kick=np.sin(2*np.pi*(46*u+22*(1-np.exp(-u*32))/8))*np.exp(-u*9); h=np.arange(int(.06*SR))/SR; hat=np.diff(rng.standard_normal(len(h)+1))*np.exp(-h*75)
cu=np.arange(int(.22*SR))/SR; clap=lp(np.diff(rng.standard_normal(len(cu)+1)),6000)*np.exp(-cu*22)
for b in range(bars):
    c=CH[b%4]; T0=b*4*bt
    if b%4 not in cache: cache[b%4]=pad(c)
    add(cache[b%4],T0,.55); n=int(bt*.95*SR); uu=np.arange(n)/SR
    for k in range(4): add(np.tanh(1.6*np.sin(2*np.pi*hz(c[0]-12)*uu))*np.exp(-uu*3.2)*np.minimum(uu/.006,1),T0+k*bt,.42); add(kick,T0+k*bt,.75 if b else .5)
    for k in range(16):
        if b: add(pl(c[1+[0,2,1,3,2,1,3,2][k%8]]+12+(12 if k%8==5 else 0)),T0+k*bt/4,.13,(-.5,.5)[k%2])
        if b>1: add(hat,T0+k*bt/4,.05 if k%4!=2 else .13,.2)
    if b>1:
        for k in(1,3): add(clap,T0+k*bt,.22)
def fades(x): f=int(1.2*SR); x=x[:N].copy(); x[-f:]*=np.linspace(1,0,f); x[:2000]*=np.linspace(0,1,2000); return x
L,Rr=fades(L),fades(Rr)
# ---- hiệu ứng ----
fx=np.zeros(N+SR*4)
def put(x,t0,g):
    i=max(0,int(t0*SR))
    if i<N: n=min(len(x),len(fx)-i); fx[i:i+n]+=x[:n]*g
S={k:wavread(f'{HERE}/sfx/{k}.wav') for k in('whoosh','page-turn','shutter-modern','ding','mouse-click')}; S={k:v/np.abs(v).max() for k,v in S.items()}
u=np.arange(int(1.5*SR))/SR; boom=(np.sin(2*np.pi*(34*u+7*(1-np.exp(-u*12))))*np.exp(-u*3)+lp(rng.standard_normal(len(u)),420)*np.exp(-u*9)*2); boom/=np.abs(boom).max()
def riser(d): n=int(d*SR);x=lp(rng.standard_normal(n),3500)*np.linspace(0,1,n)**2.6; return x/np.abs(x).max()
pop=np.sin(2*np.pi*(420*h+5200*h*h))*np.exp(-h*38); tick=np.sin(2*np.pi*2100*h)*np.exp(-h*190); thud=np.sin(2*np.pi*(70*u[:9000]+4*(1-np.exp(-u[:9000]*50))))*np.exp(-u[:9000]*22)
n=int(2.6*SR);train=lp(rng.standard_normal(n),700)*np.sin(np.linspace(0,np.pi,n))**1.5; tt=np.arange(n)/SR; train*=1+.7*(np.sin(2*np.pi*5.2*tt)>.75); train/=np.abs(train).max()
def tm(x,g):
    if x is None: return 0
    if isinstance(x,(int,float)): return x
    m=re.match(r'^(?:s(\d+)(e?)|end)([+-][\d.]+)?$',x); b=g['dur'] if x.startswith('end') or int(m[1])>=len(g['segs']) else g['segs'][int(m[1])]['end' if m[2] else 'start']-g['start']; return b+float(m[3] or 0)
for i,(sc,g) in enumerate(zip(EP['scenes'],TL['scenes'])):
    o=g['start']
    if i and sc.get('tr')!='none': put(S['whoosh'],o-.22,.5)
    if sc.get('boom'): put(boom,o,.8)
    if sc.get('riser'): put(riser(1.4),o+g['dur']-1.4,.28)
    if sc.get('train'): put(train,o+.1,.28)
    for e in sc.get('els',[]):
        a=o+tm(e.get('at'),g); T=e['t']
        if e.get('mute'): continue
        if T=='label': put(pop,a,.32)
        elif T=='pin': put(thud,a+.4,.75)
        elif T=='count': [put(tick,a+.9*(1-(1-k/16)**2),.16) for k in range(16)]; put(S['ding'],a+.95,.2)
        elif T=='title': put(boom,a,.38)
        elif T=='doc': put(S['page-turn'],a,.6); [put(S['mouse-click'],a+e.get('hd',1)+k*.38,.3) for k in range(len(e.get('hl',[])))]
        elif T in('clip','media'): put(S['shutter-modern'],a,.35)
        elif T=='contact': put(S['ding'],a+.2,.3)
        elif T=='stat': put(S['whoosh'],a-.1,.28); put(thud,a+.15,.6)
        elif T in('line','area'): put(riser(min(1.6,e.get('dur',1) or .5)),a,.13)
        elif T=='lot': put(riser(.8),a,.13); put(S['ding'],a+1.1,.22)
        elif T=='build': put(S['whoosh'],a-.1,.3); [put(thud,a+(e.get('dur') or 1.8)*k/5,.22+.06*k) for k in range(1,6) if e.get('dur')!=0]
        elif T=='wall': put(boom,a,.5)
        elif T in('card','badge'): put(pl(e.get('note',72),1),a,.30); put(pop,a,.16)
        elif T=='tl': put(S['whoosh'],a-.05,.3); put(S['ding'],a+1.05,.22)
        elif T in('bars','donut','split','zone'):
            q=e.get('bars') or e.get('seg') or e.get('rs') or [e['a'],e['b']]
            for k,b in enumerate(q):
                c=o+tm(b.get('at'),g); put(riser(.75),c,.2); [put(tick,c+.9*(1-(1-j/14)**2),.2) for j in range(14)]; [put(pl(m_+2*k,1),c+.72+j*.07,.34) for j,m_ in enumerate((69,72,76))]; put(thud,c+.85,.8)
            if T=='bars': put(boom,c+.9,.7); put(S['ding'],c+1.0,.35)
        elif T=='legend': [put(tick,a+k*.07,.22) for k in range(len(e['items']))]; put(S['ding'],a+.07*len(e['items'])+.1,.35)
fx=fx[:N]; k=int(.18*SR); d=np.convolve((np.abs(vo)>.015).astype(float),np.ones(k)/k,'same'); duck=1-.62*np.clip(d*2.5,0,1)
m=max(np.abs(L).max(),np.abs(Rr).max()); G=EP.get('music_gain',.42)/m; VG=1.15*EP.get('vo_gain',1); duck=1-EP.get('duck',.62)*np.clip(d*2.5,0,1)  # vo_gain>1: lời dẫn to hơn so với nhạc
x=np.stack([L*G*duck+fx*.5+vo*VG,Rr*G*duck+fx*.5+vo*VG],1); x=np.tanh(x/np.abs(x).max()*1.5)
w=wave.open(WD+'/raw.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*30000).astype(np.int16).tobytes());w.close()
subprocess.run(['ffmpeg','-v','error','-y','-i',WD+'/raw.wav','-af','loudnorm=I='+str(EP.get('lufs',-14.2))+':TP=-1.2:LRA=7','-ar','48000',WD+'/audio.wav'],check=True)
print(f"tổng {t:.1f}s"); [print(i,s.get('id',''),g['start'],g['dur']) for i,(s,g) in enumerate(zip(EP['scenes'],TL['scenes']))]
