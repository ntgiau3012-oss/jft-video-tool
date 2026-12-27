"""python3 tools/pack_skill.py -> ../output/video-lai-xe.zip"""
import os,zipfile
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O=R+'/output/video-lai-xe.zip'; os.makedirs(R+'/output',exist_ok=True)
with zipfile.ZipFile(O,'w',zipfile.ZIP_DEFLATED) as z:
    for src,dst in((R+'/.claude/skills/video-lai-xe','video-lai-xe'),(R+'/laixe','video-lai-xe/laixe')):
        for d,ds,fs in os.walk(src):
            ds[:]=[x for x in ds if x!='__pycache__']
            for f in fs: z.write(d+'/'+f,dst+'/'+os.path.relpath(d+'/'+f,src))
print(O,os.path.getsize(O)//1024,'KB')
