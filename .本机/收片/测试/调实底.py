import os,sys,hashlib,json,shutil,time
from pathlib import Path
import concurrent.futures as cf
T=Path(__file__).resolve().parent;P=T.parent
H=Path('/Users/temptrip/Documents/汴河人物-三视图重建-20261213')
def restore(src):
 file=H/src;dest=T/'原片实底'/src
 dest.mkdir(exist_ok=True,parents=True)
 def copy(a):
  candidate=dest/a.name
  if candidate.exists()and candidate.stat().st_size==a.stat().st_size:return
  if shutil.disk_usage(T).free<4.95*2**30:raise OSError('磁盘检查未通过')
  data=a.read_bytes()
  assert len(data)==a.stat().st_size and data[1:4]==b'PNG'and data[-8:-4]==b'IEND',a
  t=candidate.with_suffix('.part');t.write_bytes(data);t.replace(candidate)
 files=sorted(file.glob('[0-9][0-9][0-9][0-9][0-9].png'))
 with cf.ThreadPoolExecutor(max_workers=3)as pool:
  for i,_ in enumerate(pool.map(copy,files),1):
   if i%20==0:print(src,i,flush=True)
 print('到齐',src,len(files),flush=True)
for key in sys.argv[1:]:restore(key)
