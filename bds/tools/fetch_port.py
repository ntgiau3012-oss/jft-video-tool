"""Tải nước, đất, công trình quanh cảng từ Overture: python3 tools/fetch_port.py PORT_DIR episodes/x.geo.json (khóa "port": [tây, nam, đông, bắc])"""
import json,os,sys,pyarrow.dataset as ds,pyarrow.fs as fs,pyarrow.compute as pc,pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor as TP
CA=os.environ.get('SSL_CERT_FILE');F=pc.field;O=sys.argv[1];C=json.load(open(sys.argv[2]));B=C['port'];V=C['overture'];os.makedirs(O,exist_ok=True)
s3=fs.S3FileSystem(anonymous=True,region='us-west-2',**({'proxy_options':os.environ['HTTPS_PROXY']} if os.environ.get('HTTPS_PROXY') else {}),**({'tls_ca_file_path':CA} if CA else {}))
def q(a):
    n,th,ty,c=a;f=(F('bbox','xmin')<B[2])&(F('bbox','xmax')>B[0])&(F('bbox','ymin')<B[3])&(F('bbox','ymax')>B[1])
    t=ds.dataset(f'overturemaps-us-west-2/release/{V}/theme={th}/type={ty}/',filesystem=s3,format='parquet').to_table(columns=c,filter=f);pq.write_table(t,f'{O}/{n}.parquet');print(n,len(t),flush=True)
with TP(3) as e: list(e.map(q,[('water','base','water',['subtype','class','names','geometry']),('infra','base','infrastructure',['subtype','class','names','geometry']),('land','base','land',['subtype','class','names','geometry']),('luse','base','land_use',['subtype','class','names','geometry'])]))
