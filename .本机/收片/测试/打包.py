"""把每一类资料独立打包并逐文件校验。不会直接打包工作目录。"""
import hashlib,time,json,csv,stat,os,sys,zipfile,shutil,re,subprocess as sp
from pathlib import Path
H=Path(__file__).resolve().parent.parent
base=H/'交付';base.mkdir(exist_ok=True)
names={1:'01-花过虹桥-放映室与汴河漫游',2:'02-花过虹桥-剪辑工程与四条分轨',3:'03-花过虹桥-人物建模与音乐制作',4:'04-花过虹桥-27个双机位场景'}
def take(n):
 root=H/'片场' if n==4 else H
 items={}
 def one(path,virtual=None):
  path=Path(path)
  if not path.is_absolute():path=root/path
  assert path.is_file() and path.stat().st_size>0 and not path.is_symlink(),path
  key=virtual or str(path.relative_to(root))
  assert '../' not in key and '/.' not in key and not key.startswith('.')
  if key in items:assert items[key]==path
  items[key]=path
 def tree(where,skip=(),only=()):
  obj=root/where
  assert obj.is_dir(),obj
  for path in sorted(obj.rglob('*')):
   if not path.is_file():continue
   orig=re.sub(r' [2-9][0-9]*$','',path.stem)+path.suffix
   if orig!=path.name and path.with_name(orig).is_file():continue
   if any(u.startswith('.') or u in skip or u=='__pycache__' for u in path.relative_to(obj).parts):continue
   if path.suffix in ('.blend1','.pyc','.tmp','.log','.part') or (only and path.suffix not in only):continue
   one(path)
 def few(where,names):
  for f in names.split():one(Path(where)/f)
 if n==1:
  one('放映室.html')
  one('验收.md')
  tree('汴河一日')
  tree('发布',only=('.txt','.jpg','.json'))
  tree('群像',only=('.jpg','.html'))
  assert sum(k.startswith('群像/角度/') and k.endswith('.jpg') for k in items)==480
  few('成片','花过虹桥-十五秒横屏-4K.mp4 花过虹桥-十五秒横屏.mp4 花过虹桥-十五秒竖屏.mp4 花过虹桥-十五秒横屏.srt 花过虹桥-十五秒竖屏.srt 花过虹桥.mp4 花过虹桥.srt 花过虹桥-竖屏.mp4 花过虹桥-竖屏.srt 花过虹桥-竖屏副歌.mp4 花过虹桥-竖屏副歌.srt 花娘-从首版到银幕.mp4 花娘-金线开妆.mp4 花娘-转身赠花.mp4 从汴河到星海-人物重制.mp4')
  few('设定','01-花娘-头部三视图.png 02-花娘-全身三视图.png 08-片名字标.png')
  tree('定妆',skip=('clay.png','portrait.png','从绢画到灯市.jpg'))
  tree('对照',skip=('同一时刻-小图.jpg',))
  tree('核验',only=('.csv','.json'),skip=('卖花新镜-媒体.json','卖花新镜.csv'))
  assert sum(k.endswith('.mp4') for k in items)>=12
 elif n==2:
  tree('剪辑')
  tree('配乐/剪辑分轨')
  few('配乐','花过虹桥-环境与动作.wav 花过虹桥-电影混音.wav 同步试听.m4a 十五秒-桥下拟音.wav')
  tree('成片',only=('.srt',))
  few('制作','score.py editing.py splitshots.py verses.py 歌词时间.tsv 歌词预告.tsv batch.sh 解说底片.py 大屏出片.py finalcut.py build_film.sh lacquer.mm lacquer.metal 合成交付版.py 人物特写.py')
  tree('制作/人物篇题签',only=('.png',))
  few('核验','分轨与混音.csv')
  few('成片','花过虹桥-无歌词.mp4 花过虹桥-竖屏-无歌词.mp4')
  assert sum(k.startswith(('剪辑/横屏镜头/','剪辑/竖屏镜头/')) and k.endswith('.mp4') for k in items)==54
  assert sum(k.startswith('剪辑/配解说/') and k.endswith('.mp4') for k in items)==2
  few('剪辑/配解说','十五秒-旁白示例.srt 十五秒-剪点.csv')
  assert sum(k.endswith('.blend') for k in items)==2
  assert sum(k.endswith('.jpg') for k in items)==54
 elif n==3:
  tree('Blender',only=('.blend',))
  tree('设定')
  tree('配乐',skip=('花过虹桥-试听.m4a','同步试听.m4a'))
  tree('定妆',skip=('clay.png','portrait.png','从绢画到灯市.jpg'))
  tree('制作',skip=('atelier.py','bridge_test.py','dump.py','probe.py','singtest.py','pitch.py','updatedemo.py','portrait.sh','test.sh','dualsample.py','roomcheck.py','touraudit.py','gallerycheck.py'))
  tree('合辑',skip=('prism','silent.mp4','proof.jpg'))
  tree('汴河一日')
  tree('镜头',only=('.json','.csv'))
  few('对照','首版街道.mp4 首版街道.jpg 原机位-花摊.jpg')
  few('核验','场景检查.csv 分轨与混音.csv 游览.csv 同机位.csv')
  few('成片','花娘-转身赠花.mp4 花娘-金线开妆.mp4 从汴河到星海-人物重制.mp4')
  keep={line.split('  ',1)[1] for line in (H.parent.parent/names[n]/'SHA256SUMS.txt').read_text().splitlines()}
  assert not keep-set(items)
  assert all(p.startswith('制作/') for p in set(items)-keep)
  items={k:v for k,v in items.items() if k in keep}
  for fn in ['editing.py','lacquer.metal','lacquer.mm','verses.py','大屏出片.py','歌词时间.tsv']:
   patch='制作/'+fn
   items[patch]=H.parent.parent/names[n]/patch
  assert sum(k.endswith('.blend') for k in items)==3
 elif n==4:
  tree('.',skip=('测试','帧','竖帧','片场','样图'))
  assert sum(k.endswith('.blend') for k in items)==27
  assert sum(k.endswith('.jpg') for k in items)==54
  assert '选镜头.html' in items
 else:raise ValueError(n)
 return items
def filehash(f):
 d=hashlib.sha256()
 while True:
  b=f.read(2**20)
  if not b:break
  d.update(b)
 return d.hexdigest()
def pack(n,dry=False):
 items=take(n)
 total=sum(p.stat().st_size for p in items.values());print(names[n],len(items),total,flush=True)
 if dry:return
 assert shutil.disk_usage(H).free-total>int(3.6*1024**3)
 target=base/(names[n]+'.zip');tmp=target.with_suffix('.writing')
 receipts={}
 with zipfile.ZipFile(tmp,'w',allowZip64=True) as z:
  for k,p in sorted(items.items()):
   name=names[n]+'/'+k
   t=zipfile.ZIP_STORED if p.suffix in ('.mp4','.m4a','.jpg','.png','.blend') else zipfile.ZIP_DEFLATED
   z.write(p,name,compress_type=t,compresslevel=1 if t==zipfile.ZIP_DEFLATED else None)
   with p.open('rb') as raw:receipts[name]=filehash(raw)
  lines=''.join('%s  %s\n'%(d,k.split('/',1)[1]) for k,d in receipts.items())
  z.writestr(names[n]+'/SHA256SUMS.txt',lines,compress_type=zipfile.ZIP_DEFLATED)
 with zipfile.ZipFile(tmp) as z:
  assert len(z.namelist())==len(receipts)+1
  for k,d in receipts.items():
   with z.open(k) as f:assert filehash(f)==d,k
 with tmp.open('rb') as f:sha=filehash(f)
 tmp.replace(target)
 state=dict(name=target.name,files=len(items),bytes=target.stat().st_size,sha256=sha)
 (H/'测试'/('已验'+str(n)+'.json')).write_text(json.dumps(state,ensure_ascii=False,indent=1))
 print(state,flush=True)
if __name__=='__main__':
 for a in sys.argv[1:]:
  if a.isdigit():pack(int(a),'--list' in sys.argv)

