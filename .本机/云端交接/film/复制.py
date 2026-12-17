from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,shutil,os
D=Path(__file__).resolve().parent
F=Path('/Users/temptrip/Documents/鸣飞放映室-首版-20261213/film')
labels='legacy retake kit3 kit4 kit2 kit1 backstage pocket hero hook mobile landscape ear orbit pair bundle phone first portal making eyes'.split()
files=['assets.py','分片.py','roundtrip.py','proof.py','indexlinks.py','retouch.py','recover.py','deliver.py','比原片.py','roundtrip.json']+[q+'.xml' for q in labels]
files+=['../url']+[q.name for q in F.glob('record-bundle-fa4a8c*json')]+[q.name for q in F.glob('查大包-21*.json')]
files+=['sub-'+json.loads((F/name).read_text())['tag']+'.xml' for name in list(files)if name.startswith('record-bundle') and not (F/name).stat().st_flags & 0x40000000]
def copy(name):
 src=F/name;dst=D/name
 if not src.exists():print('缺',name,flush=True);return
 if dst.exists():return
 assert 0<src.stat().st_size<3145728
 raw=src.read_bytes()
 tmp=dst.with_suffix(dst.suffix+'.copy')
 tmp.write_bytes(raw);tmp.chmod(0o600);assert len(raw)==src.stat().st_size
 if not dst.exists():tmp.replace(dst)
 print('已移入工作副本',name,len(raw),flush=True)
D.chmod(0o700)
with ThreadPoolExecutor(9) as pool:
 list(pool.map(copy,sorted(files,key=lambda n: (not (F/n).is_file() or bool((F/n).stat().st_flags&0x40000000),n!='roundtrip.json',n not in ['kit3.xml','kit4.xml']))))
print('复制完成')
