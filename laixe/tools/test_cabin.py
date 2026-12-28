import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cabin import *
out=sys.argv[1]; s,cam=setup(700,700,12); cam.data.clip_start=.02; cam.data.sensor_fit='AUTO'
B=Build(); B.box((0,0,-.5),(200,200,1),asphalt()); obj(B.mesh('g')); X=Khoang(); X.man('a','BÀI 1: XUẤT PHÁT','XUẤT PHÁT','#5dff9b')
C=dict(
 ch1=((-.425,.40,.74),(-.425,.76,.34),78,dict(con=1,phanh=1,man='a')),ch2=((-.66,.36,.66),(-.41,.76,.38),75,dict(con=1,phanh=1,man='a')),ch3=((-.43,.50,.61),(-.43,.80,.36),88,dict(con=1,phanh=1,man='a')),
 xn1=((-.62,.0,1.12),(-.50,.36,.84),55,dict(xn=1,tayT='xinhan',nhay=True,den='xanh',man='a')),xn2=((-.40,-.06,1.18),(-.47,.36,.86),55,dict(xn=1,tayT='xinhan',nhay=True,den='xanh',man='a')),xn3=((-.70,.12,1.02),(-.46,.38,.86),60,dict(xn=1,tayT='xinhan',nhay=True,den='xanh',man='a')),
 
 toan=((.05,-.95,1.28),(-.15,.6,.85),75,dict(den='xanh',man='a')),
 day=((-.02,.45,1.15),(-.30,-.25,.72),58,dict(day=1,tayP='keo',tayT='volang',man='a')),
 day2=((-.05,.5,1.12),(-.45,-.2,.85),62,dict(day=.35,tayP='keo',man='a')),
 so=((.34,-.02,1.05),(-.01,.20,.64),46,dict(so=1,tayP='canso',man='a')),
 pt=((.36,.10,.98),(.0,-.24,.60),55,dict(phanhtay=1,tayP='phanhtay',man='a')),
 xn=((-.18,-.10,1.12),(-.47,.33,.84),45,dict(xn=1,tayT='xinhan',nhay=True,den='xanh',man='a')),
 chan=((-.13,.33,.60),(-.40,.72,.38),70,dict(con=1,phanh=1,man='a')),
 vl=((-.36,-.12,1.22),(-.36,.5,.88),62,dict(man='a',den='xanh')),
 ngoai=((-3.2,3.6,1.7),(0,0,.8),42,dict(man='a',lamps=dict(left=True,noc_xanh=True))),
 sau=((2.2,-4.2,1.9),(0,0,.8),42,dict(man='a',lamps=dict(left=True,noc_vang=True))))
for k in sys.argv[2].split(','):
    p,t,f,st=C[k]; X.pose((0,0),0,**st); look(cam,p,t,f); s.view_settings.exposure=0 if k in('ngoai','sau') else .5; s.render.filepath=f'{out}_{k}.jpg'; bpy.ops.render.render(write_still=True)
