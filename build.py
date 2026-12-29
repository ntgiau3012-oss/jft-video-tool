"""Build voiceover + timeline + audio for one episode.
Usage: python3 build.py episodes/epXX.json WORKDIR"""
import subprocess, json, urllib.parse, os, sys, wave, numpy as np
EPF, WD = sys.argv[1], sys.argv[2]
EP = json.load(open(EPF, encoding='utf-8'))
os.makedirs(WD+'/vo', exist_ok=True)
SR=44100
def tts(key,text,lang,tempo):
    raw=f'{WD}/vo/{key}.mp3'; out=f'{WD}/vo/{key}.wav'
    if not os.path.exists(out):
        url='https://translate.googleapis.com/translate_tts?client=gtx&ie=UTF-8&tl=%s&q=%s'%(lang,urllib.parse.quote(text))
        subprocess.run(['curl','-sf','--retry','3','-A','Mozilla/5.0','-o',raw,url],check=True)
        trim='silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse'
        subprocess.run(['ffmpeg','-v','error','-y','-i',raw,'-af',f'{trim},atempo={tempo}','-ar',str(SR),'-ac','1',out],check=True)
    w=wave.open(out);a=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768;return a
VI,JA=1.22,1.08
ITEMS=[(it['vo_sit'],it['w'],it['r'],it['vo_tip']) for it in EP['items']]
clips=[]  # (time, array)
def put(t,a): clips.append((t,a)); return t+len(a)/SR
tl={}
# hook
a=tts('h1',EP['hook']['vo1'],'vi',VI)
b=tts('h2',EP['hook']['vo2'],'vi',VI)
t=put(0.15,a); stamp=t+0.05; t=put(stamp,b)
tl['hook']={'stamp':stamp,'h3':stamp+0.5,'emoji':t-0.3,'dur':t+0.45}
cur=tl['hook']['dur']; tl['items']=[]
dn=tts('dn',EP.get('vo_wrong','Đừng nói'),'vi',VI); hn=tts('hn',EP.get('vo_right','mà hãy nói'),'vi',VI)
for i,(s,w,r,tip) in enumerate(ITEMS):
    st=cur; e={}
    t=put(st+0.35,tts(f's{i}',s,'vi',VI))
    e['wrong']=t+0.1-st; t=put(t+0.15,dn); t=put(t+0.05,tts(f'w{i}',w,'ja',JA))
    e['strike']=t+0.1-st
    e['right']=t+0.45-st; t=put(t+0.45,hn); t=put(t+0.05,tts(f'r{i}',r,'ja',JA))
    e['tip']=t+0.25-st; t=put(t+0.3,tts(f't{i}',tip,'vi',VI))
    e['start']=st; e['dur']=t+0.55-st; tl['items'].append(e); cur=st+e['dur']
c0=cur; t=put(c0+0.25,tts('c1',EP['cta']['vo1'],'vi',VI))
fol=t+0.15; t=put(fol,tts('c2',EP['cta']['vo2'],'vi',VI))
tl['cta']={'start':c0,'follow':fol-c0,'dur':t+1.3-c0}
T=c0+tl['cta']['dur']; tl['total']=T
open(WD+'/timeline.js','w').write('window.TL='+json.dumps(tl)+';')
N=int(SR*T)
vo=np.zeros(N)
for t0,a in clips:
    i=int(t0*SR); vo[i:i+len(a)]+=a[:N-i]
# --- music ---
music=np.zeros(N); sfx=np.zeros(N)
def add(buf,sig,t0,g=1):
    i=int(t0*SR)
    if i>=N: return
    j=min(N,i+len(sig)); buf[i:j]+=g*sig[:j-i]
def env(n,a=.005,d=.3):
    t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def tone(f,dur,d=.25,shape='tri'):
    n=int(dur*SR); t=np.arange(n)/SR
    w=2/np.pi*np.arcsin(np.sin(2*np.pi*f*t)) if shape=='tri' else np.sin(2*np.pi*f*t)
    return w*env(n,.004,d)
mid=lambda m:440*2**((m-69)/12)
prog=[[60,64,67],[55,59,62,67],[57,60,64],[53,57,60,65]]; bass=[36,31,33,29]
beat=60/118; t=0; bar=0; rng=np.random.default_rng(1)
while t<T:
    ch=prog[bar%4]
    for k in range(8): add(music,tone(mid(ch[[0,1,2,1,0,2,1,2][k]]+12),.4,.12),t+k*beat/2,.10)
    for k in range(4):
        tt=t+k*beat; n=int(.25*SR); tk=np.arange(n)/SR
        add(music,np.sin(2*np.pi*(50+90*np.exp(-tk*30))*tk)*np.exp(-tk*12),tt,.55)
        add(music,tone(mid(bass[bar%4]),beat*.9,.35,'sin'),tt,.35)
        hn_=int(.05*SR); add(music,rng.standard_normal(hn_)*env(hn_,.001,.012),tt+beat/2,.08)
        if k in(1,3): cn=int(.15*SR); add(music,rng.standard_normal(cn)*env(cn,.002,.04),tt,.18)
    t+=4*beat; bar+=1
fo=int(1.5*SR); music[N-fo:]*=np.linspace(1,0,fo)
def whoosh(t0):
    n=int(.35*SR); y=np.convolve(rng.standard_normal(n),np.ones(30)/30,'same')*np.sin(np.linspace(0,np.pi,n)); add(sfx,y,max(0,t0-.05),.9)
def ding(t0):
    for f,dt in((mid(84),0),(mid(91),.08)): add(sfx,tone(f,.8,.35,'sin'),t0+dt,.3)
def buzz(t0):
    n=int(.3*SR); tt=np.arange(n)/SR; add(sfx,np.sign(np.sin(2*np.pi*120*tt))*env(n,.002,.12),t0,.15)
def pop(t0):
    n=int(.12*SR); tt=np.arange(n)/SR; add(sfx,np.sin(2*np.pi*(400+900*tt*8)*tt)*env(n,.001,.04),t0,.35)
def impact(t0):
    n=int(.8*SR); tt=np.arange(n)/SR
    add(sfx,np.sin(2*np.pi*(40+120*np.exp(-tt*15))*tt)*np.exp(-tt*4)+.4*rng.standard_normal(n)*np.exp(-tt*10),t0,.9)
h=tl['hook']; impact(0); impact(h['stamp']); pop(h['h3']); pop(h['emoji'])
for e in tl['items']:
    s=e['start']; whoosh(s); pop(s+.05); pop(s+e['wrong']); buzz(s+e['strike']); ding(s+e['right']); pop(s+e['tip'])
c=tl['cta']; whoosh(c['start']); ding(c['start']+c['follow'])
# ducking envelope
lv=np.abs(vo); k=int(.25*SR); cs=np.cumsum(np.pad((lv>.02).astype(float),(k//2+1,k//2))); duck=(cs[k:]-cs[:-k])/k  # trung bình trượt, k lẻ
musg=.55-.38*np.clip(duck*3,0,1)
mix=music*musg+sfx*.8+vo*1.25
mix=mix/np.max(np.abs(mix))*.92
w=wave.open(WD+'/audio.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR)
w.writeframes((np.stack([mix,mix],1)*32767).astype(np.int16).tobytes());w.close()
# --- âm lượng: đưa về LUFS (mặc định -11), chặn đỉnh để không vỡ tiếng ---
def lufs(f):
    e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True,check=True).stderr
    return float(e.rsplit('I:',1)[1].split()[0])
LOUD=float(os.environ.get('LOUD','-11')); A=WD+'/audio.wav'; R=WD+'/audio_raw.wav'; os.replace(A,R)
base=lufs(R); g=LOUD-base
for _ in range(3):
    subprocess.run(['ffmpeg','-v','error','-y','-i',R,'-af',f'volume={g}dB,aresample=176400,alimiter=limit=0.84:attack=5:release=60:level=disabled,aresample={SR}',A],check=True)
    now=lufs(A); g+=LOUD-now
print('loudness %.1f -> %.1f LUFS'%(base,now))
open(WD+'/episode.js','w',encoding='utf-8').write('window.EP='+json.dumps(EP,ensure_ascii=False)+';')
print('duration %.1fs'%T)
