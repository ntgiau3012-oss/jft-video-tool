"""python3 tools/test_nguoi.py OUT di,dung,mat : xem mẫu người"""
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib3d import *
out=sys.argv[1]; s,cam=setup(900,900,24); s.cycles.transparent_max_bounces=12; cam.data.sensor_fit='AUTO'; B=Build(); B.box((0,0,-.5),(200,200,1),asphalt()); obj(B.mesh('g')); m,_=house(3); obj(m,(0,6,0))
L=[Person('#3a6ea5'),Person('#c9543f','#3a3f4a',ten='nam2'),Person('#e8d9c0','#2b3b58',nu=True),Person('#f4f4f2','#24407a',kid=True)]
for i,q in enumerate(L): q.pose((-1.2+.8*i,0),math.pi+.4,.35*i+.2,1 if sys.argv[2][0]=='d' and sys.argv[2]!='dung' else 0)
v=dict(di=((.2,-4.2,1.3),(0,0,.85),42),dung=((.2,-4.2,1.3),(0,0,.85),42),mat=((-.75,-1.25,1.55),(-.75,0,1.50),40),be=((3.0,-1.6,1.2),(.6,0,.85),44))
for k in sys.argv[2].split(','): look(cam,*v[k]); s.render.filepath=f'{out}_{k}.jpg'; bpy.ops.render.render(write_still=True)
