"""story.json -> WORK/vo/*.wav + WORK/timeline.json (moc thoi gian tung cau va TUNG TU).
Usage: python3 voice.py stories/map01/story.json WORK"""
import sys,json,os,asyncio,subprocess,wave,hashlib
CA=os.environ.get("SSL_CERT_FILE") or ("/root/.ccr/ca-bundle.crt" if os.path.exists("/root/.ccr/ca-bundle.crt") else None)
if CA:
    import certifi; certifi.where=lambda:CA
import edge_tts
S=json.load(open(sys.argv[1],encoding="utf-8")); W=sys.argv[2]; os.makedirs(W+"/vo",exist_ok=True)
sem=asyncio.Semaphore(3)
async def one(l):
    rate=l.get("rate",S["rate"])   # toc do rieng tung cau, vd cau co ten cong ty doc cham lai
    key=hashlib.md5((l["vo"]+S["voice"]+rate).encode()).hexdigest()[:10]; b=f"{W}/vo/{l['id']}_{key}"
    if not os.path.exists(b+".wav"):
        async with sem:
            for k in range(6):
                try:
                    a=b"";w=[]
                    async for c in edge_tts.Communicate(l["vo"],S["voice"],rate=rate,boundary="WordBoundary").stream():
                        if c["type"]=="audio": a+=c["data"]
                        elif c["type"]=="WordBoundary": w.append([c["offset"]/1e7,c["duration"]/1e7,c["text"]])
                    assert a and w; break
                except Exception as e:
                    if k==5: raise
                    await asyncio.sleep(1.5*(k+1))
        open(b+".mp3","wb").write(a); json.dump(w,open(b+".json","w"),ensure_ascii=False)
        subprocess.run(["ffmpeg","-v","error","-y","-i",b+".mp3","-ar","48000","-ac","1",b+".wav"],check=True)
    return b
async def main(): return await asyncio.gather(*[one(l) for l in S["lines"]])
B=asyncio.run(main()); t=0; out=[]
for l,b in zip(S["lines"],B):
    w=json.load(open(b+".json")); n=wave.open(b+".wav").getnframes()/48000
    s0=max(0,w[0][0]-.04); s1=min(n,w[-1][0]+w[-1][1]+.12)   # cat khoang lang dau/cuoi
    t+=l["gap"]; out.append(dict(id=l["id"],start=t,end=t+s1-s0,wav=os.path.basename(b)+".wav",cut=[s0,s1],words=[[round(t+o-s0,3),x] for o,_,x in w])); t+=s1-s0
json.dump(dict(slug=S["slug"],lines=out,total=round(t+S.get("tail",1.6),3)),open(W+"/timeline.json","w"),ensure_ascii=False)
for o in out: print(f"{o['start']:6.2f}-{o['end']:6.2f} {o['id']}")
print("total",t+S.get("tail",1.6))
