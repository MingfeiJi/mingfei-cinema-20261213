from pathlib import Path
import os,json,hashlib,ctypes,sys
this=Path(__file__).resolve().parent
base=this.parent
links={}
for f in base.rglob('*'):
 if f.is_symlink():
  q=f.resolve(strict=True)
  assert q.is_file() and str(q).startswith('/Users/temptrip/素材库工作区/视频素材总库/99_来源实体/Downloads归档/鸣飞放映室-20261213/')
  links[str(f.relative_to(base))]=str(q)
def calc(p):
 h=hashlib.sha256()
 with open(p,'rb') as fp:
  for x in iter(lambda:fp.read(1048576),b''):h.update(x)
 return h.hexdigest()
if links:
 with (this/'归档路径.json').open('x') as f:json.dump(links,f,ensure_ascii=False,indent=2)
 lib=ctypes.CDLL(None,use_errno=True)
 for p,src in links.items():
  f=base/p
  package=base/Path(p).parts[0]
  data=dict((k,c) for c,k in [r.split('  ',1) for r in (package/'SHA256SUMS.txt').read_text().splitlines()])
  assert f.is_symlink() and str(f.resolve())==src and calc(src)==data[str(f.relative_to(package))],p
  temp=this/'同盘-校验.tmp'
  assert not temp.exists()
  if lib.clonefile(os.fsencode(src),os.fsencode(temp),0)!=0:raise OSError(ctypes.get_errno())
  assert calc(temp)==data[str(f.relative_to(package))] and f.is_symlink() and str(f.resolve())==src
  temp.replace(f)
print('恢复离线整包',len(links))