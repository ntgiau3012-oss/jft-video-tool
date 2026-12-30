"""python3 tools/test_xe.py OUT a,b,c : xem mẫu xe từ nhiều góc"""
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib3d import *
out=sys.argv[1]; s,cam=setup(900,640,24); cam.data.sensor_fit='AUTO'; B=Build(); B.box((0,0,-.5),(200,200,1),asphalt()); obj(B.mesh('g'))
K=sys.argv[2].split(','); a=Car('#f4f5f6',plate='30A-000.05',sat_hach='05') if any(k[0]!='s' for k in K) else None; b=Car('#9c1c22','suv')
if a: a.pose((0,0),0,steer=.3,left=True,brake=True,noc_vang=True)
b.pose((3.4,.6),0,brake=True) if a else b.pose((0,0),0,steer=.3)
for i,x in enumerate((-9,-4,1,6)): m,_=house(3+i); obj(m,(x,12,0)); obj(m,(x,-12,0),math.pi)
v=dict(t=((-3.6,4.6,1.5),(0,.3,.62),38),s=((3.6,-4.8,1.7),(0,-.3,.65),38),h=((-6.2,0,1.0),(0,0,.7),44),m=((-.9,4.4,.95),(-.2,2,.6),36),d=((.9,-4.4,1.1),(.2,-2,.65),36),st=((-3.6,4.6,1.5),(0,.3,.75),40),ss=((3.6,-4.8,1.7),(0,-.3,.75),40),b=((-2.3,2.0,.8),(-.85,1.2,.45),38))
for k in K: look(cam,*v[k]); s.render.filepath=f'{out}_{k}.jpg'; bpy.ops.render.render(write_still=True)
