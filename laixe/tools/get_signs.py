"""python3 tools/get_signs.py "P102 W225 R303 S505a"  -> signs/<mã>.svg (Wikimedia Commons).
Trang này giới hạn lượt tải: mỗi biển cách nhau vài giây, bị từ chối thì chờ theo Retry-After."""
import json,os,sys,time,urllib.error,urllib.parse,urllib.request
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'signs'); UA={'User-Agent':'video-tool/1.0'}
def get(u):
    for k in range(8):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            w=max(30,int(e.headers.get('Retry-After') or 0)); print('bị giới hạn, chờ',w,'giây',flush=True); time.sleep(w)
    raise SystemExit('Wikimedia vẫn từ chối, thử lại sau')
N=[n for n in sys.argv[1].split() if not os.path.exists(f'{OUT}/{n}.svg')]
if N:
    q='|'.join(f'File:Vietnam road sign {n}.svg' for n in N)
    r=json.loads(get('https://commons.wikimedia.org/w/api.php?action=query&format=json&redirects=1&prop=imageinfo&iiprop=url|extmetadata&titles='+urllib.parse.quote(q)))
    back={x['to']:x['from'] for x in r['query'].get('redirects',[])}
    for p in r['query']['pages'].values():
        n=back.get(p['title'],p['title']).replace('File:Vietnam road sign ','').replace('.svg','')
        if 'imageinfo' not in p: print('KHÔNG CÓ',n); continue
        i=p['imageinfo'][0]; b=get(i['url']); assert b'<!DOCTYPE html>' not in b,n
        open(f'{OUT}/{n}.svg','wb').write(b); print(n,len(b),i['extmetadata'].get('LicenseShortName',{}).get('value'),flush=True); time.sleep(3)
