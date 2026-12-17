"""只从已验收的包整理本机离线副本。已存在内容逐个比对，不覆盖用户文件。"""
from pathlib import Path
import os,hashlib,tempfile,sys,shutil,ctypes,stat,zipfile,json
B=Path(__file__).resolve().parent
O=B.parent
Z=O/'压缩包';Z.mkdir(exist_ok=True)
H=Path('/Users/temptrip/Documents/汴河人物-三视图重建-20261213')
S=Path('/Users/temptrip/Documents/鸣飞放映室-持续优化-20261213/大屏与手机')
F=Path('/Users/temptrip/Documents/鸣飞放映室-首版-20261213')/'film'
lib=ctypes.CDLL(None,use_errno=True)
lib.clonefile.argtypes=[ctypes.c_char_p,ctypes.c_char_p,ctypes.c_int]
lib.clonefile.restype=ctypes.c_int
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for s in iter(lambda:f.read(2**20),b''):h.update(s)
 return h.hexdigest()
def here(p):return p.is_file() and not p.is_symlink() and not p.stat().st_flags&0x40000000
def clone(p,z):
 assert here(p) and not z.exists() and not z.is_symlink(),(p,z)
 if lib.clonefile(os.fsencode(p),os.fsencode(z),0)!=0:raise OSError(ctypes.get_errno())
def project(key):
 home=H
 if key=='S':
  expected=json.loads((S/'.检查/整包核对.json').read_text())
  home=S
 else:
  receipt=H/'测试'/('已验'+key+'.json')
  if here(receipt):expected=json.loads(receipt.read_text())
  else:
   book=json.loads((F/'roundtrip.json').read_text())
   name=next(n for n in book if n.startswith('0'+key+'-花过虹桥-'))
   expected=dict(name=name,bytes=book[name]['size'],sha256=book[name]['sha256'])
  if key=='4':home=H/'片场'
 name=expected['name']
 target=Z/name
 if not target.exists():
  if (B/name).is_file() and here(B/name):(B/name).rename(target)
  else:clone(S/name if key=='S' else H/'交付'/name,target)
 assert here(target) and target.stat().st_size==expected['bytes'] and sha(target)==expected['sha256']
 title=target.stem;out=O/title;count=0;new=0
 assert not out.is_symlink()
 with zipfile.ZipFile(target) as z:
  root=title+'/'
  manifest=root+'SHA256SUMS.txt'
  sums=z.read(manifest)
  rows=[r.split('  ',1) for r in sums.decode().splitlines()]
  assert set(root+k for _,k in rows)==set(z.namelist())-{manifest}
  if out.exists():
   assert (out/'SHA256SUMS.txt').read_bytes()==sums
   for code,file in rows:
    f=out/file
    assert here(f) and sha(f)==code,file
   print(title,'原件通过',len(rows),flush=True);return
  with tempfile.TemporaryDirectory(prefix='离线整理-',dir=B) as where:
   temp=Path(where)
   for code,file in rows:
    k=Path(file); assert not k.is_absolute() and '..' not in k.parts
    source=home/k
    dest=temp/k;dest.parent.mkdir(parents=True,exist_ok=True)
    if here(source) and source.stat().st_size==z.getinfo(root+file).file_size and sha(source)==code:
     clone(source,dest);count+=1
    else:
     with z.open(root+file) as fp,dest.open('xb') as writer:shutil.copyfileobj(fp,writer,2**20)
     if file.endswith('.sh'):os.chmod(dest,0o755)
     new+=dest.stat().st_size
    assert here(dest) and sha(dest)==code,file
   (temp/'SHA256SUMS.txt').write_bytes(sums)
   temp.rename(out)
  print(title,len(rows),'校验通过','本机克隆',count,'解包 MB',round(new/1e6,2),flush=True)
for key in sys.argv[1:]:project(key)
