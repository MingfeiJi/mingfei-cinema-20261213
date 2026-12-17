"""按清单逐镜出片，可从上次成功的画格恢复。支持先抽检、再补足其余画格。"""
import os,sys,time,shutil,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render import *
from score import cuts
D=H/'镜头'
def renderfilm():
 which=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv and len(sys.argv)>sys.argv.index('--')+1 else '拍摄表.json'
 source=D/which
 failures=set();used=set()
 while True:
  pending=json.loads(source.read_text())
  if not isinstance(pending,list):pending=[pending]
  job=None
  for row in pending:
   key=row['key']
   if key in failures or key in used:continue
   j=cuts[int(key)].copy();j.update(row)
   if not (H/j['scene']).exists():continue
   job=j;break
  if job is None:break
  key=job['key'];print('NEXT',job['slug'],time.strftime('%Y-%m-%d %H:%M:%S'),flush=True)
  # 交给 render.py 的 frames 是显式的帧范围。拍摄表里的 frames 是画格数。
  steps=job.pop('frames')
  if type(steps)==list:job['frames']=steps
  else:job.setdefault('first',1);job.setdefault('last',int(steps))
  if os.environ.get('SPOT'):
   k=cuts[key]['frames'];job['frames']=[max(1,round(k*float(x))) for x in os.environ['SPOT'].split(',')]
  if os.environ.get('TRIAL'):job['folder']='测试/测算/'+job['slug']
  if os.environ.get('SCALE'):job['scale']=int(os.environ['SCALE'])
  if os.environ.get('SAMPLES'):job['samples']=int(os.environ['SAMPLES'])
  if os.environ.get('DEVICE')=='cpu':job['gpu']=False
  if shutil.disk_usage(str(H)).free<7*1024**3:raise RuntimeError('可用空间不足七 GB，暂停连续渲染')
  if (H/'.暂停出图').exists():break
  try:
   ts=time.monotonic();draw(job)
   used.add(key)
   print('FINISHED',job['slug'],round(time.monotonic()-ts,2),flush=True)
  except Exception as e:
   failures.add(key);traceback.print_exc()
 if failures:raise RuntimeError('失败镜号 '+str(sorted(failures)))
if __name__=='__main__':renderfilm()
