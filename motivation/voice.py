"""Đọc script.json -> WORKDIR/voice.wav + timeline.json. python voice.py WORKDIR"""
import asyncio,json,sys,subprocess,os,wave,numpy as np,edge_tts
wd=sys.argv[1];os.makedirs(wd+'/vo',exist_ok=True);S=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'script.json'),encoding='utf-8'));SR=48000
async def one(i,s,sem):
    async with sem:
        for k in range(4):
            try:
                au=b'';w=[]
                async for c in edge_tts.Communicate(s['t'],S['voice'],rate=s.get('rate','-12%'),pitch=S['pitch'],boundary='WordBoundary').stream():
                    if c['type']=='audio':au+=c['data']
                    elif c['type']=='WordBoundary':w.append([c['offset']/1e7,(c['offset']+c['duration'])/1e7,c['text']])
                open(f'{wd}/vo/{i}.mp3','wb').write(au);return w
            except Exception as e:
                if k==3:raise
                await asyncio.sleep(2)
async def main():
    sem=asyncio.Semaphore(4);return await asyncio.gather(*[one(i,s,sem) for i,s in enumerate(S['segs'])])
W=asyncio.run(main());t=0.12;out=[];parts=[np.zeros(int(t*SR),np.float32)]
for i,(s,w) in enumerate(zip(S['segs'],W)):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{wd}/vo/{i}.mp3','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
    nz=np.where(np.abs(a)>.008)[0];b0,b1=max(0,nz[0]-600),min(len(a),nz[-1]+2400);a=a[b0:b1];off=b0/SR
    # gắn từ hiển thị (có dấu câu) với mốc thời gian
    toks=s['t'].split();clean=[x.strip(',.:?') for x in toks];flat=[]
    for x in w:
        ps=x[2].split();d=(x[1]-x[0])/max(1,len(ps))
        for j,p in enumerate(ps):flat.append([x[0]+j*d,x[0]+(j+1)*d,p])
    assert [f[2].strip(',.:?').lower() for f in flat]==[c.lower() for c in clean],(i,flat,clean)
    words=[[round(t+max(0,f[0]-off),3),round(t+f[1]-off,3),k] for f,k in zip(flat,toks)]
    g=s.get('gap',.45);d=len(a)/SR
    out.append({**s,'start':round(t,3),'end':round(t+d,3),'words':words})
    parts+=[a,np.zeros(int(g*SR),np.float32)];t+=len(a)/SR+int(g*SR)/SR
v=np.concatenate(parts);v=v/np.abs(v).max()*.9
json.dump({'segs':out,'voice_end':t,'channel':S['channel'],'slug':S['slug']},open(wd+'/timeline.json','w'),ensure_ascii=False)
w=wave.open(wd+'/voice.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((v*32767).astype(np.int16).tobytes());w.close()
for o in out:print(o['start'],o['end'],o['s'],o['t'][:40])
print('total',t)
