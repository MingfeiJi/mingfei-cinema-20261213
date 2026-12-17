"""在离线副本中重渲四个有口腔模型的镜头和定妆片。原工程和相机文件不读写。"""
from pathlib import Path
import os,sys,subprocess as sp,json,shutil,struct,time
P=Path(__file__).resolve().parent.parent
T=P/'测试'
sys.path.insert(0,str(P/'制作'))
from score import cuts
screens=['金线','大屏','横屏','竖屏']
def jobs(mode):
 if mode=='金线':
  a=json.loads((P/'镜头/金线渲染.json').read_text())
  a.update(samples=19,min_samples=8,threshold=.05)
  a['frames']=[*range(1,145)]
  return [a]
 if mode=='大屏':Q=P/'大屏/测试/全片.json'
 else:Q=P/'镜头'/('竖幅队列.json' if mode=='竖屏' else '出图队列.json')
 queue=json.loads(Q.read_text())
 items=[]
 for e in queue:
  k=e['key']
  if k not in (5,24,25,26):continue
  work=cuts[k].copy();work.update(e)
  work['scene']='片场/'+cuts[k]['scene']
  if mode=='大屏':work['folder']='大屏/'+work['folder']
  if isinstance(work['frames'],int):work['frames']=[*range(1,work['frames']+1)]
  work['samples']=max(work['samples'],19 if mode=='大屏' else 18)
  work['min_samples']=max(work.get('min_samples',7),8)
  items.append(work)
 return sorted(items,key=lambda k:[26,24,25,5].index(k['key']))
def inspect(job,n):
 file=P/job['folder']/('%05d.png'%n)
 if not file.is_file() or file.stat().st_size<50000:return False
 if file.is_symlink():raise RuntimeError('渲染输出不能是链接')
 with file.open('rb') as f:
  head=f.read(24);f.seek(-12,2);last=f.read()
 return head[:8]==b'\x89PNG\r\n\x1a\n' and tuple(job.get('size',[1080,1920] if job.get('upright')else[1920,1080]))==struct.unpack('>II',head[16:24]) and last[4:8]==b'IEND'
def shoot(mode,proof=False):
 plan=jobs(mode)
 print(time.ctime(),'开工',mode,sum(len(j['frames'])for j in plan),flush=True)
 failures=[]
 for job in plan:
  start=time.monotonic()
  if proof:job['frames']=[job['frames'][int(.62*len(job['frames']))]]
  for repeat in range(2):
   todo=[n for n in job['frames'] if not inspect(job,n)]
   if not todo:break
   if shutil.disk_usage(P).free<4.1*2**30:
    print('磁盘小于 4.1 吉字节，当前批次未写入',flush=True);raise SystemExit(2)
   damaged=[P/job['folder']/('%05d.png'%n) for n in todo if (P/job['folder']/('%05d.png'%n)).exists()]
   for p in damaged:
    p.rename(p.with_suffix('.重画前'))
   call=dict(job,frames=todo)
   print('渲染',mode,job['folder'],len(todo),flush=True)
   with (T/('运行-'+mode+'.log')).open('a')as trace:
    result=sp.run(['nice','-n','8','bash','batch.sh','render.py',json.dumps(call,ensure_ascii=False)],cwd=P/'制作',stdout=trace,stderr=sp.STDOUT,env=dict(os.environ,THREADS='5'))
   if result.returncode:print('渲染未完成',job['folder'],result.returncode,flush=True)
  missing=[n for n in job['frames'] if not inspect(job,n)]
  if missing:failures.append([mode,job['folder'],missing])
  print('复核',job['folder'],'余',len(missing),'用时',round(time.monotonic()-start,1),time.ctime(),flush=True)
 return failures
if __name__=='__main__':
 req=[q for q in sys.argv[1:] if q in screens] or screens
 if '--check'in sys.argv:
  for mode in req:
   print(mode,[(job['folder'],sum(inspect(job,n) for n in job['frames']),len(job['frames']))for job in jobs(mode)])
 else:
  errors=[]
  for mode in req:errors+=shoot(mode,'--proof'in sys.argv)
  if errors:print(errors,flush=True);raise SystemExit(1)
  print('本批次已完整渲染',time.ctime(),flush=True)
