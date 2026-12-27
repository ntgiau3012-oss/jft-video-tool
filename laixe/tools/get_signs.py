"""python3 tools/get_signs.py "P102 W225 R303 S505a"  -> signs/<mã>.svg (Wikimedia Commons, mỗi biển đúng một lượt tải).
Bị giới hạn lượt tải thì chờ đúng thời gian máy chủ yêu cầu rồi thử lại."""
import hashlib,os,sys,time,urllib.error,urllib.request
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'signs'); os.makedirs(OUT,exist_ok=True); bad=[]
for n in sys.argv[1].split():
    p=f'{OUT}/{n}.svg'
    if os.path.exists(p): continue
    f=f'Vietnam_road_sign_{n}.svg'; h=hashlib.md5(f.encode()).hexdigest(); u=f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{f}'
    for k in range(30):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'video-tool/1.0'}),timeout=30).read(); assert b'<svg' in b and b'<!DOCTYPE html>' not in b
            open(p,'wb').write(b); print(n,len(b),flush=True); time.sleep(4); break
        except urllib.error.HTTPError as e:
            if e.code==404: print('KHÔNG CÓ',n,'(xem tên tệp trên Commons)',flush=True); bad.append(n); break
            if e.code!=429: raise
            w=max(5,int(e.headers.get('Retry-After') or 30))+1; print(n,'bị giới hạn, chờ',w,'giây',flush=True); time.sleep(w)
    else: bad.append(n)
if bad: sys.exit('chưa có: '+' '.join(bad))
