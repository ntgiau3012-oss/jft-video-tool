"""python3 render3d.py episodes/<tên> WORKDIR preview 1,5,9 | track | frames [a:b]   (chạy lại thì tự bỏ qua khung đã có)"""
import sys,os,json,importlib.util,time
ED,WD,MODE=sys.argv[1:4]; ARG=sys.argv[4] if len(sys.argv)>4 else ''; os.environ['TEXDIR']=os.path.abspath(WD)+'/tex'
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib3d; from mathutils import Vector; from bpy_extras.object_utils import world_to_camera_view as wcv
TL=json.load(open(WD+'/timeline.json')); FPS=int(os.environ.get('FPS',24)); W,H=(int(x) for x in os.environ.get('SIZE','648x1152').split('x')); SPP=int(os.environ.get('SPP',4))
def T(sid,i=0,end=False,d=0): g=next(s for s in TL['scenes'] if s['id']==sid); return (g['segs'][i]['end' if end else 'start'] if i is not None else g['end' if end else 'start'])+d
s,cam=lib3d.setup(W,H,SPP); sp=importlib.util.spec_from_file_location('scene',ED+'/scene.py'); m=importlib.util.module_from_spec(sp); a=time.time(); m.T=T; m.TOTAL=TL['total']; m.SIGN=lambda n:f'{WD}/signs/{n}.png'; sp.loader.exec_module(m); print('dựng cảnh',round(time.time()-a,1),'giây',flush=True)
def go(t): m.update(t); p,q,f=m.CAM.at(t); lib3d.look(cam,p,q,f); s.view_settings.exposure=m.EXPO(t) if hasattr(m,'EXPO') else 0
n=int(round(TL['total']*FPS))
if MODE=='track':
    O=[dict(o) for o in m.OVER]; TR=[[] for _ in O]; lab=[(i,o['p']) for i,o in enumerate(O) if 'p' in o]
    for f in range(n):
        t=f/FPS; m.update(t) if m.DYN_LABEL else None; p,q,fv=m.CAM.at(t); lib3d.look(cam,p,q,fv); bpy.context.view_layer.update()
        for i,P in lab: v=wcv(s,cam,Vector(P(t) if callable(P) else P)); TR[i].append([round(v.x*1080,1),round((1-v.y)*1920,1),int(v.z>0)])
    for i,o in enumerate(O): o.pop('p',None); o['tr']=TR[i]
    json.dump({'fps':FPS,'n':n,'total':TL['total'],'over':O,'segs':[g for c in TL['scenes'] for g in c['segs']],'sfx':m.SFX,'eng':getattr(m,'ENG',None),'nhac':getattr(m,'NHAC',1)},open(WD+'/track.json','w'),ensure_ascii=False); print('xong',n,'khung')
elif MODE=='preview':
    for x in ARG.split(','): go(float(x)); s.render.filepath=f"{WD}/pv_{float(x):05.1f}.jpg"; bpy.ops.render.render(write_still=True)
else:
    d=WD+'/frames'; os.makedirs(d,exist_ok=True); a,b=(int(x) for x in ARG.split(':')) if ARG else (0,n); t0=time.time(); k=0
    for f in range(a,min(b,n)):
        o=f'{d}/{f:05d}.jpg'
        if os.path.exists(o): continue
        s.cycles.seed=0; go(f/FPS); s.render.filepath=o[:-4]+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(o[:-4]+'.tmp.jpg',o); k+=1
        if k%30==0: print(f'khung {f}/{n}, {(time.time()-t0)/k:.2f} giây/khung',flush=True)
