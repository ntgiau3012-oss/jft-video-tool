"""Tai anh ve tinh khong may (ESA WorldCover S2, CC BY 4.0) + mat nuoc + do cao/do sau bien cho 1 lop.
Chay trong thu muc cache: python3 fetch.py <asia|L1|L2|tokyo|osaka|ise>"""
import os,sys,math,io,numpy as np,cv2,urllib.request,ssl,time
from concurrent.futures import ThreadPoolExecutor as TP
CA=os.environ.get("SSL_CERT_FILE") or ("/root/.ccr/ca-bundle.crt" if os.path.exists("/root/.ccr/ca-bundle.crt") else None)
if CA: os.environ["CURL_CA_BUNDLE"]=CA
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",GDAL_HTTP_MAX_RETRY="4",GDAL_HTTP_RETRY_DELAY="1",VSI_CACHE="TRUE")
import rasterio
from rasterio.windows import from_bounds
from rasterio.enums import Resampling as R
ctx=ssl.create_default_context(cafile=CA)
S2="/vsicurl/https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/N%02d/ESA_WorldCover_10m_2021_v200_N%02dE%03d_S2RGBNIR.tif"
WC="/vsicurl/https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N%02dE%03d_Map.tif"
L={"hiro":(131.9,33.9,133.5,35.1,2000,10),"asia":(97,5,146,46,60,6),"L1":(128.5,30.5,146.0,45.6,220,8),"L2":(134.3,33.4,141.1,36.4,1200,10),
"tokyo":(139.5,35.1,140.3,35.9,4000,11),"osaka":(134.9,34.25,135.7,34.95,4000,11),"ise":(136.4,34.5,137.4,35.4,4000,11)}
def run(name):
    x0,y0,x1,y1,p,z=L[name]; W=round((x1-x0)*p);H=round((y1-y0)*p)
    rgb=np.zeros((H,W,3),np.uint16); wc=np.zeros((H,W),np.uint8); miss=[]
    def rd(url,lon,lat,step,bands,dst,rs):
        a0,b0,a1,b1=max(x0,lon),max(y0,lat),min(x1,lon+step),min(y1,lat+step)
        if a1<=a0 or b1<=b0:return
        c0,c1=round((a0-x0)*p),round((a1-x0)*p);r0,r1=round((y1-b1)*p),round((y1-b0)*p)
        for k in range(3):
            try:
                with rasterio.open(url) as d:
                    a=d.read(bands,window=from_bounds(a0,b0,a1,b1,d.transform),out_shape=(len(bands),r1-r0,c1-c0),resampling=rs)
                dst[r0:r1,c0:c1]=a.transpose(1,2,0) if len(bands)>1 else a[0]; return
            except Exception as e:
                if '404' in str(e) or 'not recognized' in str(e) or 'does not exist' in str(e): return
                err=str(e); time.sleep(1)
        miss.append((lon,lat,err))
    with TP(24) as ex:
        for lon in range(math.floor(x0),math.ceil(x1)):
            for lat in range(math.floor(y0),math.ceil(y1)):
                ex.submit(rd,S2%(lat,lat,lon),lon,lat,1,[1,2,3],rgb,R.average)
        for lon in range(int(x0//3*3),math.ceil(x1),3):
            for lat in range(int(y0//3*3),math.ceil(y1),3):
                ex.submit(rd,WC%(lat,lon),lon,lat,3,[1],wc,R.nearest)
    # terrarium
    n=2**z; X=lambda lo:(lo+180)/360*n
    Y=lambda la:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
    tx0,tx1,ty0,ty1=int(X(x0)),int(X(x1)),int(Y(y1)),int(Y(y0))
    big=np.zeros(((ty1-ty0+1)*256,(tx1-tx0+1)*256),np.float32)
    def tl(x,y):
        for k in range(4):
            try:
                b=urllib.request.urlopen(f"https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x}/{y}.png",context=ctx,timeout=30).read()
                a=cv2.imdecode(np.frombuffer(b,np.uint8),1).astype(np.float32)
                big[(y-ty0)*256:(y-ty0+1)*256,(x-tx0)*256:(x-tx0+1)*256]=a[...,2]*256+a[...,1]+a[...,0]/256-32768;return
            except Exception as e: err=e;time.sleep(1)
        miss.append((x,y,str(err)))
    with TP(24) as ex:
        for x in range(tx0,tx1+1):
            for y in range(ty0,ty1+1): ex.submit(tl,x,y)
    lo=np.linspace(x0,x1,W,endpoint=False)+.5/p; la=y1-(np.arange(H)+.5)/p
    mx=((lo+180)/360*n-tx0)*256-.5; my=(((1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n)-ty0)*256-.5
    el=cv2.remap(big,np.tile(mx.astype(np.float32),(H,1)),np.tile(my.astype(np.float32)[:,None],(1,W)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    np.savez(f"geo/{name}.npz",rgb=rgb,wc=wc,el=el); print(name,rgb.shape,"valid",(rgb[...,0]>0).mean().round(3),"el",el.min(),el.max(),"miss",miss[:4],len(miss),flush=True)
if __name__=="__main__": run(sys.argv[1])
