"""在 04 的独立副本中，直接用 3840 × 2160 的渲染尺寸拍先导片。
把 02 和 04 的完整目录并排解压，不改目录名。用 Mac 版 Blender、FFmpeg、Xcode
命令行工具和 Python 3，运行 python3 制作/大屏出片.py 看样 或 python3 制作/大屏出片.py 出片。
原来分辨率的缓存不会混用。出片后到「大屏 / 成片」查看。看样只渲三个画格。
"""
from pathlib import Path
import sys,os,shutil,subprocess as sp,json,struct,hashlib
H=Path(__file__).resolve().parent.parent
src=H/'片场' if (H/'片场'/'制作'/'teaser.py').is_file() else H.with_name('04-花过虹桥-27个双机位场景')
out=H/'大屏';build=out/'制作';T=out/'测试'
def adapt(path,pairs):
 dest=build/path
 code=(src/'制作'/path).read_text()
 for old,new in pairs:
  if code.count(old)!=1:raise RuntimeError(path+': 找不到唯一的 '+old)
  code=code.replace(old,new)
 dest.write_text(code)
def prepare():
 assert src.is_dir(),src
 out.mkdir(exist_ok=True)
 marker=out/'.花过虹桥3840'
 if not marker.exists() and list(out.iterdir()):raise FileExistsError('已有其他文件，请在解压副本内运行')
 marker.touch()
 for folder in (build,out/'镜头',out/'设定',out/'配乐',out/'成片',T):folder.mkdir(exist_ok=True)
 for pat in ['镜头/*.blend','镜头/出图队列.json','设定/08-片名字标.png','配乐/花过虹桥-十五秒.wav']:
  assets=sorted(src.glob(pat))
  assert len(assets)==(27 if '*.blend' in pat else 1)
  for p in assets:
   link=out/p.relative_to(src)
   if link.is_symlink() and link.resolve()!=p.resolve():link.unlink()
   if not link.exists():link.symlink_to(p)
   assert link.resolve()==p.resolve()
 for p in (src/'制作').iterdir():
  if p.suffix in {'.tsv','.py','.sh'}:shutil.copyfile(p,build/p.name)
 # 横、竖屏模板在同一内核中，版心采用两倍像素坐标，宋体在两倍大的字形图集上绘制。
 adapt('lacquer.mm',[
 ('W=(mode&1)?1080:1920;H=(mode&1)?1920:1080;','W=(mode&1)?2160:3840;H=(mode&1)?3840:2160;'),
 ('w=1024,h=4096','w=2048,h=8192'),('W>H?47.:62.','W>H?94.:124.'),('h-128*k-64','h-256*k-128'),('t.offset=4.f','t.offset=8.f')])
 adapt('lacquer.metal',[
 ('float band=exp','delta*=.5;float band=exp'),
 ('float3 sum=float3(0.);','k+=1.;float3 sum=float3(0.);'),
 ('vertical?1.115:1.08','vertical?.115:.08')])
 # 4K 画格有 4 倍像素。保留动态模糊，控制码率，给灯市和发丝更多细节。
 adapt('teaser.py',[
 ("format=yuv420p','-c:v','libx264','-threads'", "format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:v','libx264','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-threads'"),
 ("'1080x1920' if vertical else '1920x1080'","'2160x3840' if vertical else '3840x2160'"),
 ("name='花过虹桥-十五秒'+take+'屏'","name='花过虹桥-十五秒'+take+'屏-4K'"),
 ("'38M'","'96M'"),("'50M'","'120M'"),("'4.1'","'5.1'"),
 ("'288k'","'320k'"),("title=花过虹桥 · 十五秒预告","title=花过虹桥 · 十五秒预告 · 4K")])
 adapt('render.py',[
 ("  tmp=out/('_%05d.png'%f)","  if __import__('shutil').disk_usage(out).free < int(os.getenv('SAFE_GB','9'))*2**30:raise RuntimeError('工作盘需要更多可用空间')\n  tmp=out/('_%05d.png'%f)")])
 sp.run(['bash','build_film.sh'],check=True,cwd=build)
 sp.run([sys.executable,'teaser.py','--queue'],check=True,cwd=build)
 jobs=json.loads((T/'横屏预告.json').read_text())
 for j in jobs:
  j.update(size=[3840,2160],scale=100,compression=40)
  if os.getenv('DEVICE')=='cpu':j.update(gpu=False)
 assert sum(len(j['frames']) for j in jobs)==360
 checks=[]
 for j in jobs:
  k=j['key']
  if k in (23,22,26):
   m={23:4,22:110,26:40}[k]
   assert m in j['frames']
   checks.append(dict(j,frames=[m]))
 assert len(checks)==3
 for label,q in [('取样',checks),('全片',jobs)]:
  (T/(label+'.json')).write_text(json.dumps(q,ensure_ascii=False,indent=1))
 return jobs,checks
def verify(jobs):
 sys.path.insert(0,str(build))
 from score import cuts
 rows=[]
 for j in jobs:
  slug=cuts[j['key']]['slug']
  for frame in j['frames']:
   path=out/'帧'/slug/('%05d.png'%frame)
   assert path.is_file() and path.stat().st_size>65536,path
   with path.open('rb') as fd:
    head=fd.read(24)
    assert head[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('!II',head[16:24])==(3840,2160)
    fd.seek(0);sha=hashlib.sha256()
    for block in iter(lambda:fd.read(2**20),b''):sha.update(block)
   rows.append([slug,frame,3840,2160,path.stat().st_size,sha.hexdigest()])
 assert len(rows)==len(set((q[0],q[1]) for q in rows))==len(set(q[-1] for q in rows))
 import csv
 with (T/('原生画格-%d.csv'%len(rows))).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['镜头','镜内帧','宽','高','字节','SHA256']);w.writerows(rows)
 print('原生 3840 × 2160 画格已核对',len(rows),flush=True)
def act(cmd):
 if cmd not in ('准备','看样','出片','合成'):raise SystemExit(__doc__)
 jobs,checks=prepare()
 if cmd=='准备':return
 if cmd in ('看样','出片'):
  srcfile='../测试/'+('取样' if cmd=='看样' else '全片')+'.json'
  sp.run(['bash','hdqueue.sh',srcfile],check=True,cwd=build)
 verify(checks if cmd=='看样' else jobs)
 if cmd!='看样':
  sp.run([sys.executable,'teaser.py'],check=True,cwd=build)
  print(out/'成片'/'花过虹桥-十五秒横屏-4K.mp4',flush=True)
if __name__=='__main__':act(sys.argv[1] if len(sys.argv)==2 else '?')

