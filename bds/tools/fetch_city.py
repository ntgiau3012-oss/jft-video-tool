"""Tải thêm nền cho mô hình khu đô thị: python3 tools/fetch_city.py CONFIG.geo.json GEO_DIR   (sau fetch_geo.py, trước prep_city.py)
Sinh GEO_DIR/water.parquet, bld.parquet (Overture) và now.png (Sentinel-2 ngày 12/12/2026, khung dùng làm hệ tọa độ vẽ của prep_city.py).
Khung và cảnh vệ tinh đang đặt cho Hóc Môn; dự án khác thì đổi BOX, SCENE và tọa độ trong prep_city.py."""
import sys,os,json,numpy as np,rasterio,pyarrow.dataset as ds,pyarrow.fs as fs,pyarrow.compute as pc,pyarrow.parquet as pq
from rasterio.warp import reproject,transform_bounds,Resampling
from rasterio.transform import from_bounds
from PIL import Image
C=json.load(open(sys.argv[1]));G=sys.argv[2];CA=os.environ.get('SSL_CERT_FILE');F=pc.field
BOX=(106.488,10.880,106.582,10.942);SCENE='48/P/XT/2026/12/S2A_48PXT_20261212_1_L2A'
s3=fs.S3FileSystem(anonymous=True,region='us-west-2',**({'proxy_options':os.environ['HTTPS_PROXY']} if os.environ.get('HTTPS_PROXY') else {}),**({'tls_ca_file_path':CA} if CA else {}))
def q(n,th,ty,cols,B):
    if os.path.exists(f'{G}/{n}.parquet'): return
    f=(F('bbox','xmin')<B[2])&(F('bbox','xmax')>B[0])&(F('bbox','ymin')<B[3])&(F('bbox','ymax')>B[1])
    t=ds.dataset(f"overturemaps-us-west-2/release/{C['overture']}/theme={th}/type={ty}/",filesystem=s3,format='parquet').to_table(columns=cols,filter=f);pq.write_table(t,f'{G}/{n}.parquet');print(n,len(t))
q('water','base','water',['subtype','class','names','geometry'],(106.44,10.86,106.60,10.96))
q('bld','buildings','building',['height','num_floors','class','geometry'],C['bbox'])
if CA: os.environ['CURL_CA_BUNDLE']=CA
b=transform_bounds(4326,3857,*BOX);W=1900;H=int(W*(b[3]-b[1])/(b[2]-b[0]));T=from_bounds(*b,W,H);a=np.zeros((3,H,W),np.uint8)
with rasterio.open(f'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/{SCENE}/TCI.tif') as r:
    for i in range(3): reproject(rasterio.band(r,i+1),a[i],dst_transform=T,dst_crs=3857,resampling=Resampling.cubic_spline)
Image.fromarray(np.clip(np.moveaxis(a,0,2)*1.4,0,255).astype(np.uint8)).save(G+'/now.png');print('now.png',W,H)
