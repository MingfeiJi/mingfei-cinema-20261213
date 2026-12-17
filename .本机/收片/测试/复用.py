from pathlib import Path
import ctypes,os,json
lib=ctypes.CDLL(None,use_errno=True)
P=Path(__file__).resolve().parent.parent;O=P.parents[1]
H=Path('/Users/temptrip/Documents/汴河人物-三视图重建-20261213')
def clone(p,q,force=False):
 assert not p.is_symlink() and p.is_file() and not p.stat().st_flags&0x40000000,p
 if q.exists() and not force:return
 q.parent.mkdir(exist_ok=True,parents=True)
 t=q.with_name('.正在复制-'+q.name)
 assert not t.exists()
 if lib.clonefile(os.fsencode(p),os.fsencode(t),0)!=0:raise OSError(ctypes.get_errno())
 assert t.stat().st_size==p.stat().st_size
 t.replace(q)
def tree(src,dst):
 for item in sorted(src.rglob('*')):
  if item.name.startswith('.') or not item.is_file() or item.is_symlink() or item.name=='SHA256SUMS.txt':continue
  clone(item,dst/item.relative_to(src))
if __name__=='__main__':
 for k in (1,2,3,4,0):
  tree(next(O.glob(('0'+str(k)+'-*') if k else '三作大屏*')),P/'片场' if k==4 else P if k else P/'待装')
 for p in (H/'测试').iterdir():
  if p.is_file() and p.suffix in ('.py','.log','.json','.csv','.sh') and not p.stat().st_flags&0x40000000:
   if p.name.startswith('已验'):continue
   clone(p,P/'测试'/p.name)
 for p in (H/'制作').iterdir():
  if p.is_file() and not p.name.startswith('.') and p.suffix in ('.py','.mm','.sh','.tsv','.template','.metal') and not p.stat().st_flags&0x40000000:
   clone(p,P/'制作'/p.name)
 for p in (H/'大屏/制作').iterdir():
  if p.is_file() and not p.name.startswith('.') and not p.stat().st_flags&0x40000000:clone(p,P/'大屏/制作'/p.name)
 for p in (H/'大屏/设定').glob('*'):
  if p.is_file() and not p.name.startswith('.') and not p.stat().st_flags&0x40000000:clone((P/'设定'/p.name) if p.is_symlink() else p,P/'大屏/设定'/p.name)
 print('拷贝完成')
