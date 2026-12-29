"""donhang.json (phieu don hang) -> WORK/story.json (loi doc) + WORK/don.json (chu tren hinh) + WORK/ph + WORK/photos.json
Usage: python3 donhang/kichban.py stories/dhXX WORK"""
import sys,json,os,shutil
ST,W=sys.argv[1],sys.argv[2]; H=os.path.dirname(os.path.abspath(__file__)); rd=lambda p:json.load(open(p,encoding="utf-8"))
D=rd(ST+"/donhang.json"); C={**rd(H+"/congty.json"),**D.get("cong_ty",{})}
def loi(m): sys.exit("PHIEU DON HANG CHUA DUNG: "+m)
for k in("slug","noi","so_luong","gioi_tinh","cong_viec","anh_viec","canh"):
    if not D.get(k): loi(f"thieu '{k}'")
for k in("ten","doc","lon","lat","tinh"):
    if k not in D["noi"]: loi(f"thieu 'noi.{k}'")
S="không một hai ba bốn năm sáu bảy tám chín".split()
def so(n):   # 0..999999 -> chu
    if n>=1000: a,b=divmod(n,1000); return so(a)+" nghìn"+("" if b==0 else (" không trăm " if b<100 else " ")+(("lẻ " if b<10 else "")+so(b)))
    if n>=100: a,b=divmod(n,100); return S[a]+" trăm"+("" if b==0 else (" lẻ " if b<10 else " ")+so(b))
    if n<10: return S[n]
    a,b=divmod(n,10); return ("mười" if a==1 else S[a]+" mươi")+("" if b==0 else " "+("lăm" if b==5 else "mốt" if b==1 and a>1 else S[b]))
p=C["sdt"]; g=[p[:4],p[4:7],p[7:]]; doc_sdt=", ".join(" ".join(S[int(c)] for c in x) for x in g)
N=D["noi"]; gt=D["gioi_tinh"]; gd={"nữ":"bạn nữ","nam":"bạn nam"}.get(gt.lower(),"bạn, cả nam và nữ"); n=D["so_luong"]; t=D.get("tuoi")
cv=D["cong_viec"]; cvd=D.get("cong_viec_doc",cv.lower()); cham=C["toc_do_ten_cong_ty"]
HK=D.get("hook",{}); ls=[dict(id="a1",gap=.15,vo=HK.get("doc") or f"Cần tuyển {so(n)} {gd}, đi Nhật làm {cvd}.")]
for i,c in enumerate(D["canh"]):
    if not (c.get("anh") or (c.get("ban_do") and D.get("gan"))) or not c.get("doc"): loi(f"canh[{i}] phai co 'doc' va it nhat 1 'anh' (dia diem nao cung phai kem hinh)")
    ls.append(dict(id=f"b{i+1}",gap=.3 if i==0 else .12,vo=c["doc"]))
q=dict(so=f"{so(n)} bạn",viec=" ".join(cvd.replace(",","").split()[:2]),noi="tại "+N["doc"].split()[0])
v=f"{C['doc']}, đang tuyển {so(n)} {gd}"
if t: q["tuoi"]=f"từ {so(t[0])}"; v+=f", từ {so(t[0])} đến {so(t[1])} tuổi"
ls.append(dict(id="c1",gap=.3,rate=cham,vo=f"{v}, cho đơn hàng {cvd}, tại {N['doc']}."))
if D.get("dot"): ls.append(dict(id="c2",gap=.15,rate=cham,vo=D.get("dot_doc") or f"Đây là đơn hàng truyền thống của công ty, lần tuyển thứ {so(D['dot'])}."))
CT=D.get("chi_tiet",[])
if len(CT)>5: loi("chi_tiet toi da 5 dong cho vua man hinh")
for i,c in enumerate(CT): ls.append(dict(id=f"d{i+1}",gap=.25 if i==0 else .1,vo=c["doc"]))
LG=D.get("luong"); CH=D.get("chuong_trinh")
if LG:
    for i,k in enumerate(("co_ban","thuc_nhan","tang_ca")):
        if LG.get(k): ls.append(dict(id=f"l{i+1}",gap=.3 if i==0 else .18,vo=LG[k]["doc"]))
if CH: ls+=[dict(id=f"k{i}",gap=.3 if i==0 else .15,vo=x["doc"]) for i,x in enumerate([CH]+CH.get("y",[]))]
ls+= [dict(id="y1",gap=.3,vo=f"Muốn đăng ký, hãy gọi {C['nguoi_doc']}. Số điện thoại, {doc_sdt}."),dict(id="z1",gap=.25,rate=cham,vo=f"Theo dõi {C['doc']}, để xem thêm đơn hàng mới nhé.")]
json.dump(dict(slug=D["slug"],voice=C["giong"],rate=C["toc_do"],tail=2.5,lines=ls),open(W+"/story.json","w"),ensure_ascii=False,indent=1)
# anh: uu tien stories/dhXX/ph, roi thu vien chung stories/map01/ph
LIB=H+"/../stories/map01"; src=[(ST+"/ph",ST+"/photos.json"),(LIB+"/ph",LIB+"/photos.json")]; PH={}; os.makedirs(W+"/ph",exist_ok=True)
for k in [D["anh_viec"]]+[a["ten"] for c in D["canh"] for a in c.get("anh",[])]+[x["anh"] for x in(LG,CH) if x]:
    for d,j in src:
        f=f"{d}/{k}.jpg"
        if os.path.exists(f):
            m=rd(j).get(k) if os.path.exists(j) else None
            if not m or not m.get("lic"): loi(f"anh '{k}' chua khai bao nguon trong {j} (by, lic, src)")
            PH[k]=m; shutil.copy(f,f"{W}/ph/{k}.jpg"); break
    else: loi(f"khong thay anh {k}.jpg trong {ST}/ph hoac thu vien {LIB}/ph")
json.dump(PH,open(W+"/photos.json","w"),ensure_ascii=False)
D.update(cong_ty=C,cue=q,sdt_hien=" ".join(g),so_nguoi=f"{n} {gt.upper()}",spot=f"spot_{round(N['lon']*100)}_{round(N['lat']*100)}",**({"spot_gan":f"gan_{round(N['lon']*1000)}_{round(N['lat']*1000)}"} if D.get("gan") else {}))
D["tom_tat"]=" · ".join(x for x in(f"{n} {gt}",f"{t[0]}–{t[1]} tuổi" if t else "",D.get("cong_viec_ngan",cv)) if x)
json.dump(D,open(W+"/don.json","w"),ensure_ascii=False)
for l in ls: print(l["id"],l["vo"])
