"""从已经校验过的上一遍合成继续，不覆盖此前的任何成片或本地原版。"""
from pathlib import Path
import sys,os,json,hashlib
P=Path(__file__).resolve().parents[1];T=P/'测试';D=T/'柔颊';save=D/'颊部修整前'
def digest(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for data in iter(lambda:f.read(1048576),b''):h.update(data)
 return h.hexdigest()
assert (D/'上一条/大屏/帧/26-送你啦').is_dir() and (D/'上一条/大屏/帧/24-几文钱').is_dir()
assert not save.exists()
wants=[]
for key in ('大屏','联映'):
 note=T/('已印-'+key+'.json');q=json.loads(note.read_text())
 assert len(q)==1
 for rel,ref in q.items():
  assert digest(P/rel)==ref and not (P/rel).is_symlink() and (T/'退底'/rel).is_file()
  wants.append(P/rel)
  if key=='大屏':
   assert digest(P/'大屏'/rel)==ref
   wants.append(P/'大屏'/rel)
 wants.append(note)
for w in wants:
 dest=save/w.relative_to(P)
 dest.parent.mkdir(exist_ok=True,parents=True);w.rename(dest)
 print('归档上一条',w.name)
