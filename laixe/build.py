"""python3 build.py episodes/<tên> WORKDIR -> timeline.json (mốc từng câu) + vo.npy. Lời đọc: {chữ hiện|cách đọc}."""
import asyncio,json,os,re,subprocess,sys,hashlib,certifi,numpy as np
CA=os.environ.get('SSL_CERT_FILE') or os.environ.get('CURL_CA_BUNDLE')
if CA and os.path.exists(CA): certifi.where=lambda:CA
import edge_tts
ED,WD=sys.argv[1:3]; EP=json.load(open(ED+'/script.json',encoding='utf-8')); SR=48000; os.makedirs(WD+'/vo',exist_ok=True); V=EP['voice']
show=lambda t:re.sub(r'\{([^|}]*)\|[^}]*\}',r'\1',t); say=lambda t:re.sub(r'\{[^|}]*\|([^}]*)\}',r'\1',t); norm=lambda s:re.sub(r'[\W_]','',s.lower())
async def tts(text,V=V):
    f=f"{WD}/vo/{hashlib.md5((text+json.dumps(V)).encode()).hexdigest()[:12]}"
    for k in range(6):
        if os.path.exists(f+'.json'): return f
        try:
            async def go():
                w=[];b=b''
                async for x in edge_tts.Communicate(text,V['name'],rate=V.get('rate','+0%'),pitch=V.get('pitch','+0Hz'),boundary='WordBoundary').stream():
                    if x['type']=='audio': b+=x['data']
                    else: w.append([x['text'],x['offset']/1e7,(x['offset']+x['duration'])/1e7])
                return w,b
            w,b=await asyncio.wait_for(go(),45); assert w
            open(f+'.mp3','wb').write(b); json.dump(w,open(f+'.json','w'),ensure_ascii=False)
        except Exception as e: print('thử lại',type(e).__name__,file=sys.stderr); await asyncio.sleep(1+2*k)
    raise SystemExit('không gọi được giọng đọc')
# mỗi cảnh đọc liền một hơi cho tự nhiên, rồi tách mốc từng câu theo từ
async def al():
    s=asyncio.Semaphore(3)
    async def g(x,v):
        async with s: return await tts(x,v)
    return await asyncio.gather(*[g(' '.join(say(l) for l in sc['vo']),EP['loa'] if sc.get('loa') else V) for sc in EP['scenes']])
t=0; out=[]; clips=[]
for sc,f in zip(EP['scenes'],asyncio.run(al())):
    st=t; t+=sc.get('pre',.12); W=json.load(open(f+'.json')); a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f+'.mp3','-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True,check=True).stdout,np.int16)/32768.
    c0=max(0,W[0][1]-.04); a=a[int(c0*SR):int((W[-1][2]+.12)*SR)].copy(); k=int(.02*SR); a[-k:]*=np.linspace(1,0,k)
    if sc.get('loa'):                                                # giọng phát ra từ loa trên xe: lọc dải hẹp, hơi rè, vang ngắn
        X=np.fft.rfft(a); fr=np.fft.rfftfreq(len(a),1/SR); a=np.fft.irfft(X/np.sqrt(1+(fr/3400)**8)*(1-1/np.sqrt(1+(fr/420)**6)),len(a)); a=np.tanh(a/np.abs(a).max()*2.6)*.5; d=int(.021*SR); a[d:]+=a[:-d]*.22
    clips.append((t,a)); b=t-c0; pos=[]; n=0
    for w,x,y in W: pos.append((n,x,y)); n+=len(norm(w))
    segs=[]; n=0
    for l in sc['vo']:
        L=len(norm(say(l))); q=[p for p in pos if n<=p[0]<n+L] or [pos[-1]]; segs.append({'text':show(l),'start':round(b+q[0][1],3),'end':round(b+q[-1][2],3),**({'loa':1} if sc.get('loa') else {})}); n+=L
    t=segs[-1]['end']+sc.get('post',.22); out.append({'id':sc['id'],'start':round(st,3),'end':round(t,3),'segs':segs})
TL={'total':round(t,3),'scenes':out}; json.dump(TL,open(WD+'/timeline.json','w'),ensure_ascii=False,indent=1); N=int(t*SR); vo=np.zeros(N+SR*2)
for x,a in clips: i=int(x*SR); vo[i:i+len(a)]+=a
np.save(WD+'/vo.npy',vo[:N].astype(np.float32)); print('tổng',TL['total'],'giây'); [print(f"{s['id']:12}{s['start']:6.2f}",*[f"| {g['start']:.2f}-{g['end']:.2f} {g['text']}" for g in s['segs']]) for s in out]
