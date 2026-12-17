from pathlib import Path
import shutil,subprocess as sp,json,hashlib,csv
T=Path(__file__).resolve().parent;P=T.parent;G=T/'口形检查';O=P.parent.parent
dest=G/'上线前';dest.mkdir(exist_ok=True)
def h(p):
 a=hashlib.sha256()
 with p.open('rb') as s:
  for u in iter(lambda:s.read(1048576),b''):a.update(u)
 return a.hexdigest()
def safe(p):
 assert not p.is_symlink()
 q=dest/p.name
 if not q.exists():
  sp.run(['cp','-c',p,q],check=True)
 assert h(q)==h(p)
def mid(f):
 p=G/(f+'金线虹膜.csv')
 return list(csv.reader(p.open(encoding='utf-8-sig')))[1:]
assert len(mid('合'))==144 and mid('原')==mid('合')
A=T/'已印-金线.json'
assert list(json.loads(A.read_text()).values())[0].startswith('2ba32f9665cb6')
film=P/'成片/花娘-金线开妆.mp4'
assert h(film).startswith('2ba32f9665cb6')
safe(film);safe(O/'.本机/花娘先看.mp4');safe(A)
receipt=json.loads((T/'已验3.json').read_text())
assert receipt['sha256'].startswith('d37338b39a58e86')
root=Path(receipt['name']).stem
Z=P/'交付'/receipt['name']
assert h(Z)==receipt['sha256']
virtual=T/'虚拟交付'
sp.run(['python3',T/'分层接回.py','金线','切换'],check=True)
A.rename(dest/'归档-已印-金线.json')
(virtual/root).rename(dest/root)
(virtual/'压缩包'/Z.name).rename(dest/Z.name)
(T/'已验3.json').rename(dest/'已验3.json')
Z.rename(dest/('存-'+Z.name))
print('新眼睛与新口腔已经合到同一底片，原来数值和摄影轨迹复核通过。')
