"""按屏幕分批接片。所有输入来自离线副本，只有各自 100% 完整而且复核完毕时才允许接片。"""
from pathlib import Path
import subprocess as sp,time,sys,json,shutil,hashlib,os,csv
P=Path(__file__).resolve().parent.parent
T=P/'测试';D=P/'制作';O=P/'成片';U=P/'待装'
M=U/'一声千里'
G=T/'退底'
from 补拍 import inspect,jobs
from 打包 import names,filehash
def hash(p):
 with p.open('rb') as s:return filehash(s)
def call(where,*args,env=None):
 print(time.ctime(),' '.join(args),flush=True)
 sp.run(args,cwd=where,check=True,env=dict(os.environ,**(env or {})))
def go(*a):call(D,'python3',*a)
def test(*a):call(T,'python3',*a)
def verify(mode,partial=False):
 for job in jobs(mode):
  if partial and job['key'] not in (26,24):continue
  missing=[i for i in job['frames'] if not inspect(job,i)]
  assert not missing,(mode,job['folder'],len(missing))
 print(mode,'画格完整',flush=True)
def keep(f,remove=False):
 if not f.exists():return
 before=G/f.relative_to(P)
 if not before.exists():
  before.parent.mkdir(parents=True,exist_ok=True)
  sp.run(['cp','-c',f,before],check=True)
 if remove:
  if hash(before)!=hash(f):raise RuntimeError(str(f)+' 已经重新出过片')
  f.unlink()
def gate(src,n,a=None):
 info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(src)]))
 v,s=info['streams'][:2]
 assert v['codec_name']=='h264' and s['codec_name']=='aac' and int(v['nb_frames'])==n and v['r_frame_rate']=='24/1'
 assert int(s['sample_rate'])==48000 and abs(float(s['duration'])-n/24)<.035
 if a:assert (v['width'],v['height'])==a
 old=G/src.relative_to(P)
 dig=hash(src)
 if old.is_file():assert dig!=hash(old),'输出与修订前一致 '+str(src)
 print('核验',src.name,n,src.stat().st_size,dig[:13],flush=True)
 return dig
def copy(src,f):
 if f.exists() and hash(src)==hash(f):return
 keep(f)
 tmp=T/('转-'+f.name)
 if tmp.is_file():tmp.unlink()
 sp.run(['cp','-c',src,tmp],check=True)
 assert hash(src)==hash(tmp)
 tmp.replace(f)
def release(mode):
 screen={'竖屏':(1080,1920),'横屏':(1920,1080),'大屏':(3840,2160)}
 completed=[]
 if mode=='金线':
  verify(mode)
  t=O/'花娘-金线开妆.mp4'
  keep(t)
  call(D,'bash','开妆出片.sh')
  completed.append([t,144,(1080,1920)])
  go('-c',"from mediaaudit import inspect,specs;print(inspect(specs[6]))")
 elif mode=='大屏':
  verify(mode)
  t=O/'花过虹桥-十五秒横屏-4K.mp4'
  keep(t,True)
  go('大屏出片.py','合成')
  test('大屏核验.py')
  gate(t,360,screen[mode])
  copy(t,U/'04-行舟'/t.name)
  completed.append([t,360,screen[mode]])
 elif mode in ('横屏先导','竖屏先导'):
  side=mode[:2];args=['--vertical'] if side=='竖屏' else []
  verify(side,True)
  t=O/('花过虹桥-十五秒'+side+'.mp4')
  b=P/'剪辑/配解说'/('十五秒-'+side+'-配解说.mp4')
  keep(t);keep(b)
  go('teaser.py',*args)
  test('补拍预告核对.py',*args)
  go('解说底片.py',side)
  for q in (t,b):completed.append([q,360,screen[side]])
  if side=='横屏':
   gate(b,360,screen[side])
   copy(b,U/'04-行舟'/b.name)
  else:
   gate(t,360,screen[side])
   copy(t,U/'04-行舟'/t.name)
 elif mode in ('横屏','竖屏'):
  verify(mode)
  vert=mode=='竖屏'
  args=['--vertical'] if vert else []
  name='花过虹桥'+('-竖屏' if vert else '')
  base=O/(name+'.mp4');dry=O/(name+'-无歌词.mp4')
  keep(base);keep(dry)
  go('finalcut.py',*args)
  completed.extend([[p,2160,screen[mode]] for p in [base,dry]])
  if vert:
   sub=O/'花过虹桥-竖屏副歌.mp4'
   keep(sub)
   go('finalcut.py','--single','--vertical','--from-frame','1224','--name',sub.stem)
   completed.append([sub,936,screen[mode]])
   go('audit.py',str(sub),'1224','2160')
  go('splitshots.py',*args)
  test('逐段比对.py',*args)
  for p in [base,dry]:go('audit.py',str(p))
  go('-c','from audit import inspectcast;inspectcast('+str(vert)+')')
 elif mode=='人物篇':
  assert (T/'已印-金线.json').is_file() and (T/'已印-竖屏.json').is_file()
  out=O/'花娘-从首版到银幕.mp4'
  keep(out)
  old=set(O.glob('画里卖花人-近看-*.mp4'))
  go('人物特写.py')
  [now]=set(O.glob('画里卖花人-近看-*.mp4'))-old
  now.replace(out)
  completed.append([out,636,(1080,1920)])
 elif mode in ('联映','手机','解说'):
  label={'联映':'母片','手机':'竖屏','解说':'解说'}[mode]
  src={'联映':'大屏','手机':'竖屏先导','解说':'横屏先导'}[mode]
  sub={'联映':'4K','手机':'竖屏','解说':'配解说'}[mode]
  file=M/('一声千里-'+sub+'.mp4')
  assert (T/('已印-'+src+'.json')).is_file(),src
  keep(file,True)
  if mode=='手机':
   call(M,'python3','竖屏出片.py','出片')
   call(M,'python3','竖屏核对.py')
  else:
   call(M,'python3','出片.py','母片' if mode=='联映' else '配解说')
   call(M,'python3','核对.py',label)
  completed.append([file,936,screen[dict(联映='大屏',手机='竖屏',解说='横屏')[mode]]])
 else:raise ValueError(mode)
 stamp={}
 for f,n,size in completed:stamp[str(f.relative_to(P))]=gate(f,n,size)
 (T/('已印-'+mode+'.json')).write_text(json.dumps(stamp,ensure_ascii=False,indent=1))
 print('收片完成',mode,time.ctime(),flush=True)
if __name__=='__main__':
 for key in sys.argv[1:]:
  f=T/('已印-'+key+'.json')
  if f.is_file() and all(hash(P/k)==v for k,v in json.loads(f.read_text()).items()):
   print('已核对',key,flush=True);continue
  release(key)
