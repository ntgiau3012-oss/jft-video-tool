"""python3 build.py episodes/x.json WORKDIR -> timeline.js + audio.wav. Lời đọc: {chữ hiện|cách đọc}, *từ nhấn*."""
import asyncio,json,os,re,subprocess,sys,wave,hashlib,certifi,numpy as np
CA=os.environ.get('SSL_CERT_FILE') or os.environ.get('CURL_CA_BUNDLE')
if CA and os.path.exists(CA): certifi.where=lambda:CA
import edge_tts
EP=json.load(open(sys.argv[1],encoding='utf-8')); WD=sys.argv[2]; SR=44100; os.makedirs(WD+'/vo',exist_ok=True)
def rd(p):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.int16)/32768.
norm=lambda s:re.sub(r'[\W_]','',s.lower())
def toks(t):
    """[(chữ hiện, cách đọc, nhấn)] - mỗi từ hiện một phần tử, từ trong {} chung một mốc"""
    out=[];hi=False
    for m in re.finditer(r'(\*)|\{([^|}]*)\|([^}]*)\}([^\s{*]*)|([^\s*]+)',t):
        if m[1]: hi=not hi
        elif m[5]:
            if not re.sub(r'\W','',m[5]) and out: out[-1]=(out[-1][0]+m[5],out[-1][1]+m[5],out[-1][2])
            else: out.append((m[5],m[5],hi))
        else: out.append((m[2]+m[4],m[3]+m[4],hi))
    return out
async def tts(text,v):
    V=EP['voices'][v]; f=WD+'/vo/'+hashlib.md5((text+json.dumps(V)).encode()).hexdigest()[:12]
    if not os.path.exists(f+'.json'):
        for k in range(5):
            try:
                async def go():
                    w=[];B=b''
                    async for x in edge_tts.Communicate(text,V['name'],rate=V['rate'],pitch=V['pitch'],boundary='WordBoundary').stream():
                        if x['type']=='audio': B+=x['data']
                        else: w.append([x['text'],x['offset']/1e7,(x['offset']+x['duration'])/1e7])
                    return w,B
                w,B=await asyncio.wait_for(go(),12)  # dịch vụ đôi khi treo: bỏ và gọi lại
                if not w: raise OSError('giọng đọc trả về rỗng')
                open(f+'.mp3','wb').write(B)
                json.dump(w,open(f+'.json','w'),ensure_ascii=False); break
            except (edge_tts.exceptions.EdgeTTSException,OSError,asyncio.TimeoutError) as e:
                print('giọng đọc: thử lại',k+1,type(e).__name__,file=sys.stderr)
                if k==4: raise
                await asyncio.sleep(1+k)
    return f
LN=[(sc,l if isinstance(l,dict) else {'t':l}) for sc in EP['scenes'] for l in sc['vo']]
async def al():
    s=asyncio.Semaphore(4)
    async def g(l):
        async with s: return await tts(' '.join(b for _,b,_ in toks(l['t'])),l.get('v','ke'))
    return await asyncio.gather(*[g(l) for _,l in LN])
F=iter(asyncio.run(al())); t=0; clips=[]; out=[]; CPS,DPS=17,30; BT=60/126
def when(x,st,segs,dur):
    if isinstance(x,(int,float)): return st+x
    m=re.match(r's(\d+)(e?)([+-][\d.]+)?$',x); return segs[int(m[1])]['end' if m[2] else 'start']+float(m[3] or 0)
for sc in EP['scenes']:
    st=t; t+=sc.get('pre',.1); segs=[]
    for l in sc['vo']:
        l=l if isinstance(l,dict) else {'t':l}; t+=l.get('pre',0)
        f=next(F); a=rd(f+'.mp3'); W=json.load(open(f+'.json')); s0,e0=W[0][1],W[-1][2]; c0=max(0,s0-.04); a=a[int(c0*SR):int((e0+.12)*SR)].copy(); k=int(.02*SR); a[-k:]*=np.linspace(1,0,k)
        clips.append((t,a,l.get('v','ke'))); b=t-c0; pos=[];n=0
        for x,y,_ in W: pos.append((n,y)); n+=len(norm(x))
        ws=[];n=0
        for d,sp,h in toks(l['t']): y=[q for p,q in pos if p<=n] or [s0]; ws.append([d,round(b+y[-1],3),int(h)]); n+=len(norm(sp))
        segs.append({'start':round(t,3),'end':round(b+e0,3),'v':l.get('v','ke'),'words':ws}); t=b+e0+l.get('pause',sc.get('gap',.06 if EP.get('style')=='vui' else .22))
    ms=[]
    for m in sc.get('msg',[]):
        a=when(m['at'],st,segs,0); q={'who':m.get('who','nam'),'del':m.get('del',''),'send':m['send'],'a':a}
        q['b']=a+len(q['del'])/CPS; q['c']=q['b']+(m.get('hold',.75) if q['del'] else 0); q['d']=q['c']+len(q['del'])/DPS; q['e']=q['d']+(.3 if q['del'] else 0)
        q['f']=q['e']+len(q['send'])/(9 if m.get('waver') else CPS); q['g']=q['f']+(1.3 if m.get('waver') else .3); ms.append({k:(round(v,3) if isinstance(v,float) else v) for k,v in q.items()}); t=max(t,q['g']+.55)
    t+=sc.get('post',.1)
    if EP.get('style')=='vui': t=max(1,np.ceil((t-.12)/BT))*BT  # cắt cảnh đúng phách
    out.append({'id':sc['id'],'title':sc.get('title',''),'jp':sc.get('jp',''),'vn':sc.get('vn',''),'ask':sc.get('ask',0),'tr':sc.get('tr'),'shots':sc.get('shots'),'color':sc.get('color'),'start':round(st,3),'end':round(t,3),'segs':segs,'msg':ms})
TL={'total':round(t,3),'series':EP['series'],'note':EP['note'],'contact':EP.get('contact'),'scenes':out}; open(WD+'/timeline.js','w').write('window.TL='+json.dumps(TL,ensure_ascii=False)+';'); print('tổng',TL['total']); [print(s['id'],s['start'],round(s['end']-s['start'],2)) for s in out]
if os.environ.get('NOAUDIO'): sys.exit()
import importlib; sound=importlib.import_module('sound_vui' if EP.get('style')=='vui' else 'sound'); sound.make(TL,clips,WD,SR)
