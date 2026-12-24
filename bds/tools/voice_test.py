"""Nghe thử giọng: python3 tools/voice_test.py OUTDIR ["câu đọc"]  -> 1 mp3 cho mỗi giọng, dùng đúng kiểu đọc trong build.py"""
import asyncio,ast,os,re,subprocess,sys,certifi
CA=os.environ.get('SSL_CERT_FILE') or os.environ.get('CURL_CA_BUNDLE')
if CA and os.path.exists(CA): certifi.where=lambda:CA
import edge_tts
S=ast.literal_eval(re.search(r'^STYLES=(.*)$',open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','build.py'),encoding='utf-8').read(),re.M)[1])['tin-tuc']
T=sys.argv[2] if len(sys.argv)>2 else 'Vành đai 3 Thành phố Hồ Chí Minh dài hơn bảy mươi sáu ki lô mét, đi qua ba địa phương. Khi thông xe, xe tải không còn phải xuyên qua nội đô. Vậy khu vực nào được hưởng lợi nhiều nhất? Cùng xem những con số đáng chú ý ngay sau đây.'
L=[('1-nam-minh-tin-tuc',S['name'],S['rate'],S['pitch']),('2-andrew-tin-tuc','en-US-AndrewMultilingualNeural','+18%','+0Hz'),('3-brian-tin-tuc','en-US-BrianMultilingualNeural','+24%','+0Hz')]
os.makedirs(sys.argv[1],exist_ok=True)
async def one(n,v,r,p):
    f=f'{sys.argv[1]}/{n}'
    for k in range(4):
        try: await edge_tts.Communicate(T,v,rate=r,pitch=p).save(f+'.tmp'); break
        except (edge_tts.exceptions.EdgeTTSException,OSError):
            if k==3: raise
            await asyncio.sleep(3*(k+1))
    subprocess.run(['ffmpeg','-v','error','-y','-f','mp3','-i',f+'.tmp','-af',S['af']+',loudnorm=I=-14.2:TP=-1.2','-ar','48000','-b:a','160k',f+'.mp3'],check=True); os.remove(f+'.tmp'); print(f+'.mp3')
async def main():
    for l in L: await one(*l)
asyncio.run(main())
