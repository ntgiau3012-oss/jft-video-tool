"""Đóng gói skill: python3 tools/pack_skill.py -> ../output/video-ha-tang-bds.zip
Chỉ lấy tệp git đang quản lý hoặc chưa bị bỏ qua, nên contact.json và ảnh báo không lọt vào gói."""
import os,subprocess,zipfile
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));N='video-ha-tang-bds'
F=subprocess.run(['git','ls-files','-co','--exclude-standard','bds'],cwd=R,capture_output=True,text=True,check=True).stdout.split('\n')
os.makedirs(R+'/output',exist_ok=True);o=f'{R}/output/{N}.zip'
with zipfile.ZipFile(o,'w',zipfile.ZIP_DEFLATED) as z:
    z.write(f'{R}/.claude/skills/{N}/SKILL.md',f'{N}/SKILL.md')
    for f in sorted(filter(None,F)):
        assert os.path.basename(f)!='contact.json'
        if os.path.isfile(f'{R}/{f}'): z.write(f'{R}/{f}',f'{N}/{f}')
print(o,os.path.getsize(o)//1024,'KB')
