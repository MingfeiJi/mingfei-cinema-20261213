"""用 04 工程单独重拍灯市。不会改写原镜头。
在「一声千里-幕后」内用 Blender -b --factory-startup -t 4 --python-exit-code 1 --python 制作/双城.py -- 横屏
改为「竖屏」用手机机位。追加「只查」不渲染。STAGE_DIR 可指定 04 目录。
"""
from pathlib import Path
import bpy,os,hashlib,time,struct,json,sys,shutil
M=Path(__file__).resolve().parents[1]
T=M/'检片/瞳里';T.mkdir(exist_ok=True,parents=True)
H=Path(os.getenv('STAGE_DIR',str(M.parent/'04-花过虹桥-27个双机位场景'))).resolve()
assert (H/'制作/render.py').exists()
sys.path.insert(0,str(H/'制作'))
import render
args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
wide='横屏'in args;label='横屏'if wide else'竖屏'
assert wide!=('竖屏'in args)
root=T/('横向/街景' if wide else'街景')
meta=H/'镜头'
queue=json.loads((meta/('出图队列.json' if wide else'竖幅队列.json')).read_text())
sizes=(3840,2160) if wide else (1080,1920)
def sig(p):
 h=hashlib.sha256()
 with p.open('rb')as r:
  for b in iter(lambda:r.read(1048576),b''):h.update(b)
 return h.hexdigest()
def test(p):
 with p.open('rb')as f:
  head=f.read(24);f.seek(-12,2);tail=f.read()
 assert head[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>II',head[16:24])==sizes and tail[4:8]==b'IEND',p.name
 return sig(p)
guard=render.render
def run(scene,n,path):
 now=time.monotonic()
 if shutil.disk_usage(root).free<float(os.getenv('SAFE_GB','4.5'))*(2**30):raise OSError('磁盘空间不足，留出空间后执行同一命令可续拍')
 guard(scene,n,path);test(path)
 print(label,'已拍',n,round(time.monotonic()-now,3),flush=True)
render.render=run
begin=time.monotonic()
checks={'机位':label,'尺寸':sizes,'场次':{}}
for name,count in [('21-千盏',74),('22-汴京月',140)]:
 folder=root/name;folder.mkdir(exist_ok=True,parents=True)
 src=meta/(name+'.blend')
 item=next(row.copy()for row in queue if row['key']==int(name[0:2]))
 assert bool(item.get('upright')) != wide
 item.update(folder=str(folder),scene=str(src),frames=list(range(1,count+1)),size=list(sizes),compression=40 if wide else 55)
 if os.getenv('DEVICE')=='cpu':item.update(gpu=False)
 rec={'源场景SHA256':sig(src),'画格数':count,'采样上限':item['samples'],'编号与摘要':{}}
 if '只查' not in args:
  render.draw(item)
  assert sig(src)==rec['源场景SHA256']
 for n in item['frames']:
  path=folder/('%05d.png'%n)
  if '只查'in args and not path.is_file():continue
  rec['编号与摘要'][n]=test(path)
 if '只查' not in args:assert len(set(rec['编号与摘要'].values()))==count
 checks['场次'][name]=rec;print('已核',label,name,len(rec['编号与摘要']),'/',count,flush=True)
checks['计算秒数']=round(time.monotonic()-begin,3)
if '只查' not in args:(T/('双城-'+label+'.json')).write_text(json.dumps(checks,ensure_ascii=False,indent=1))
print('结束',label,checks['计算秒数'],flush=True)
