"""đo thời gian và so chất hình vài phương án: OUT=thư_mục python3 tools/bench.py <tập> <giây>  -> bm_*.jpg"""
import sys,os,time,runpy; N,t=sys.argv[1],float(sys.argv[2]); sys.argv=['render3d.py','episodes/'+N,'../work/'+N,'none','0:0']; sys.path.insert(0,'.')
import bpy
g=runpy.run_path('render3d.py'); s=g['s']; c=s.cycles; O=os.environ.get('OUT','/tmp')
def go(k,dt,w,spp,gi):
    s.render.resolution_x,s.render.resolution_y=w,w*16//9; c.samples=spp; c.use_fast_gi=gi; g['go'](t+dt); s.render.filepath=f'{O}/bm_{k}.jpg'; a=time.time(); bpy.ops.render.render(write_still=True); print('GIAY',k,round(time.time()-a,2),flush=True)
s.world.light_settings.distance=8; c.fast_gi_method='REPLACE'; c.ao_bounces_render=1
go('nong',0,360,1,False)
for k,(w,spp,gi) in enumerate([(648,4,False),(648,4,True),(648,3,True)]): go(f'{w}_{spp}_{int(gi)}',.033*(k+1),w,spp,gi)
