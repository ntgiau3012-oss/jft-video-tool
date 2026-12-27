import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib3d import *
out=sys.argv[1]; s,cam=setup(1000,800,24); cam.data.sensor_fit='AUTO'
B=Build(); B.box((0,0,-.5),(200,200,1),asphalt()); obj(B.mesh('g'))
a=Car('#f2f3f4',tap_lai=True); a.pose((0,0),0,steer=.3,brake=True,right=True); b=Car('#c4232b'); b.pose((3,1),math.pi+.4); c=Car('#2d5f9e','suv'); c.pose((-3.2,2),.5); d=Bike(); d.pose((1.9,-2.3),-.3); e=Bike('#2255aa',shirt='#7a9a5a'); e.pose((3.4,-3),2.6)
p=Person(); p.pose((-1.8,-2.6),.5,.4); q=Person('#fafafa','#24407a',kid=True); q.pose((-2.8,-3),2.7,.9); m,_=house(3); obj(m,(-3,9,0)); m,_=house(5); obj(m,(2,9,0)); m,_=house(8); obj(m,(7,9,0)); obj(tree(1),(-6,6,0)); t=Truck(); t.pose((7.5,2),.3)
v={'a':((-1,-10,3.4),(0,1.5,.9),38),'b':((5,8.2,2),(0,0,.6),45),'c':((0,-22,7),(0,6,5),48),'d':((-1,-6,1.7),(-2.2,-2.5,1),45),'e':((-1.2,-5.2,1.5),(0,-2,.7),32),'f':((-1.3,5.4,1.2),(0,2,.5),32)}
for k in sys.argv[2]: look(cam,*v[k]); s.render.filepath=f'{out}_{k}.jpg'; bpy.ops.render.render(write_still=True)
