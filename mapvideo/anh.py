"""Tim anh that duoc phep dung thuong mai (chi CC BY) trong kho Flickr YFCC100M.
Tim:  python3 anh.py tim "fukuoka|hakata" [giay=55]   -> cache/anh/<tu khoa>.jpg (bang anh kem so ID); chay lai de quet tiep
Lay:  python3 anh.py lay <ID> <ten> stories/dhXX      -> ph/<ten>.jpg + khai bao tac gia trong photos.json
Tu tao/AI/anh cua cong ty: python3 anh.py them <file> <ten> stories/dhXX "<giay phep, vd Canva AI | Ảnh Vinamex HR>" ["<tac gia>"]"""
import sys,os,re,json,gzip,time,ssl,threading,urllib.request,urllib.parse,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor as TP
CA=os.environ.get("SSL_CERT_FILE") or ("/root/.ccr/ca-bundle.crt" if os.path.exists("/root/.ccr/ca-bundle.crt") else None)
X=ssl.create_default_context(cafile=CA); H=os.path.dirname(os.path.abspath(__file__)); K=H+"/cache/anh"; os.makedirs(K,exist_ok=True)
get=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"video-tool/1.0"}),context=X,timeout=30).read()
HF="https://huggingface.co/"; DS="dalle-mini/YFCC100M_OpenAI_subset"
def img(d):
    f=f"{K}/{d['photoid']}.jpg"; h=d["key"]
    if not os.path.exists(f): open(f,"wb").write(get(f"https://multimedia-commons.s3-us-west-2.amazonaws.com/data/images/{h[:3]}/{h[3:6]}/{h}.jpg"))
    return cv2.imread(f)
def luu(a,ten,st,meta):
    os.makedirs(st+"/ph",exist_ok=True); s=min(1,1920/max(a.shape[:2])); cv2.imwrite(f"{st}/ph/{ten}.jpg",cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) if s<1 else a,[1,88])
    j=st+"/photos.json"; P=json.load(open(j,encoding="utf-8")) if os.path.exists(j) else {}; P[ten]=meta; json.dump(P,open(j,"w",encoding="utf-8"),ensure_ascii=False,indent=1); print("da luu",f"{st}/ph/{ten}.jpg",a.shape[1::-1],meta)
def tim(q,lim=55):
    k=re.sub(r"\W+","_",q)[:40]; hit,done=f"{K}/{k}.jsonl",f"{K}/{k}.done"; dn=set(open(done).read().split()) if os.path.exists(done) else set()
    fs=[f["path"] for f in json.loads(get(HF+f"api/datasets/{DS}/tree/main/metadata")) if f["size"]>50000]; con=[f for f in fs if f not in dn]
    rx=re.compile(q.replace(" ","[ +]?").encode(),re.I); lk=threading.Lock(); t0=time.time()
    def one(p):
        if time.time()-t0>lim: return
        try: L=[l for l in gzip.decompress(get(HF+f"datasets/{DS}/resolve/main/{p}")).split(b"\n") if rx.search(l)]
        except Exception: time.sleep(6); return   # 429: lan sau quet lai
        with lk:
            open(hit,"ab").writelines(l+b"\n" for l in L); open(done,"a").write(p+"\n")
    with TP(5) as ex: list(ex.map(one,con))
    D={}
    if os.path.exists(hit):
        for l in open(hit,encoding="utf-8",errors="ignore"):
            try: d=json.loads(l)
            except ValueError: continue
            if d["licensename"].strip()=="Attribution License": D[d["photoid"]]=d
    D=list(D.values())[-60:]; print(f"da quet {len(open(done).read().split()) if os.path.exists(done) else 0}/{len(fs)} phan, co {len(D)} anh CC BY")
    if not D: return
    def safe(d):
        try: return img(d)
        except Exception: return None
    I=list(TP(10).map(safe,D)); rows=[]
    for r in range(0,len(D),6):
        row=np.zeros((250,1800,3),np.uint8)
        for n,(d,a) in enumerate(zip(D[r:r+6],I[r:r+6])):
            if a is None: continue
            s=min(294/a.shape[1],220/a.shape[0]); b=cv2.resize(a,None,fx=s,fy=s); row[26:26+b.shape[0],n*300:n*300+b.shape[1]]=b; cv2.putText(row,str(d["photoid"]),(n*300+3,19),0,.6,(0,255,255),2)
        rows.append(row)
    cv2.imwrite(f"{K}/{k}.jpg",np.vstack(rows)); print("xem bang anh:",f"{K}/{k}.jpg")
    for d in D: print(d["photoid"],"|",(d["title_clean"] or "")[:60])
c=sys.argv[1:] 
if len(c)>1 and c[0]=="tim": tim(c[1],float(c[2]) if len(c)>2 else 55)
elif len(c)==4 and c[0]=="lay":
    for f in os.listdir(K):
        if f.endswith(".jsonl"):
            for l in open(f"{K}/{f}",encoding="utf-8",errors="ignore"):
                if f'"photoid":{c[1]},' in l:
                    d=json.loads(l)
                    if d["licensename"].strip()!="Attribution License": sys.exit("Anh nay khong phai CC BY, khong dung")
                    luu(img(d),c[2],c[3].rstrip("/"),dict(by=urllib.parse.unquote_plus(d["unickname"]),lic="CC BY 2.0",src=d["pageurl"])); sys.exit()
    sys.exit("Khong thay ID, chay 'tim' truoc")
elif len(c)>4 and c[0]=="them": luu(cv2.imread(c[1]),c[2],c[3].rstrip("/"),dict(by=c[5] if len(c)>5 else "",lic=c[4],src="nguoi dung gui / tu tao"))
else: print(__doc__)
