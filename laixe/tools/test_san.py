"""python3 tools/test_san.py OUT a,b,c : xem sân sa hình từ vài góc"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sahinh import *
import subprocess
out=sys.argv[1]; P=os.path.dirname(out)+'/signs'; s,cam=setup(648,1000,6); S=San(lambda n:f'{P}/{n}.png')
C=dict(cao=((62,-52,85),(-42,38,0),58),xp=((6.5,-13,5),(0,14,.5),55),b2=((1.75,6,1.6),(1.75,30,1.2),55),nga=((-41,12,9),(-42,44,0),55),dau=((-3,36,7),(-1,66,1.5),55),s=((-62,28,24),(-62,72,0),55),do=((-30,-6,18),(-50,4,0),62),ga=((-40.3,-16,1.7),(-40.3,4,1.2),58))
for k in sys.argv[2].split(','): look(cam,*C[k]); s.render.filepath=f'{out}_{k}.jpg'; bpy.ops.render.render(write_still=True)
