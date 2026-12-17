from pathlib import Path
import json,hashlib,subprocess as sp,os
from 成片复核 import sig,T,M,P
B=P/'测试/明眸/幕后接光前'
for nm,area in [('这一枝不卖','人物'),('第三声从哪儿来','幕后')]:
 proofs=json.loads((T/(nm+'-核验.json')).read_text())
 for rec in proofs['输出']:
  p=M/rec['文件'];dest=B/rec['文件']
  assert sig(p)==rec['SHA256']
  if not dest.exists():
   dest.parent.mkdir(parents=True,exist_ok=True)
   sp.run(['cp','-c',p,dest],check=True)
  assert sig(p)==sig(dest)
 log=T/('收片-'+area+'.log')
 if not (B/log.name).exists():sp.run(['cp','-c',log,B/log.name],check=True)
 print('已归档',nm,flush=True)
def digest(path):
 ff=['ffmpeg','-nostdin','-threads','1','-v','error','-filter_threads','1','-i',path,'-vf','select=between(n\\,1760\\,1803)+between(n\\,960\\,1175)+between(n\\,1345\\,1482)','-an','-fps_mode','passthrough','-threads','1','-f','framemd5','pipe:1']
 return [s.split()[-1] for s in sp.check_output(ff,text=True).splitlines()if not s.startswith('#')]
p=Path('成片/花过虹桥-竖屏-无歌词.mp4')
x=digest(P/'测试/明眸/接光前'/p);y=digest(P/p)
assert len(x)==len(y)==399
print('72 秒原始素材逐帧有变动的画格',sum(a!=b for a,b in zip(x,y)),flush=True)
