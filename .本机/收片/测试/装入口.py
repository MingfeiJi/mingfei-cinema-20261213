"""在本机原样保留前一版入口。只有两个有声片包和全部影片已经到齐才更新入口。"""
from pathlib import Path
import json,sys,os,hashlib,subprocess as sp
T=Path(__file__).resolve().parent;P=T.parent;O=P.parents[1]
def digest(p):
 h=hashlib.sha256()
 with p.open('rb')as s:
  for chunk in iter(lambda:s.read(1048576),b''):h.update(chunk)
 return h.hexdigest()
src=P/'打开鸣飞放映室.html';target=O/src.name;archive=T/'退底'/target.name
assert not src.is_symlink() and not target.is_symlink()
old='5542386ca5a3c0181e20c1fb948db85ce312abcace6216a03692a4e4d3db7c7a'
assert digest(target) in (old,digest(src)),'已有新的手工改动，不能覆盖'
note=json.loads((T/'已验幕后.json').read_text())
assert note['offline'] and digest(O/'压缩包/一声千里-幕后.zip')==note['sha256']
for k,h in note['films'].items():assert digest(O/'一声千里-幕后'/(k+'.mp4'))==h
if not archive.exists():sp.run(['cp','-c',target,archive],check=True)
assert digest(archive)==old
if digest(target)!=digest(src):
 tmp=T/'入口待换.html'
 sp.run(['cp','-c',src,tmp],check=True)
 assert digest(tmp)==digest(src)
 assert digest(target)==old and not target.is_symlink()
 tmp.replace(target)
print('入口安装',digest(target)[:14],flush=True)
sp.run(['python3','-u',T/'入口联排.py'],cwd=P,check=True)
if '整机'in sys.argv:sp.run(['python3','-u',O/'.本机/看样.py'],cwd=O,check=True)
print('本机放映通过',flush=True)
