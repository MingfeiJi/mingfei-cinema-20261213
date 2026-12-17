from pathlib import Path
import json,csv,hashlib,subprocess as sp,sys,struct,os
from 补拍 import jobs,inspect
T=Path(__file__).resolve().parent;P=T.parent;D=T/'柔颊'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as a:
  for k in iter(lambda:a.read(1048576),b''):h.update(k)
 return h.hexdigest()
def clone(a,b):
 assert a.is_file() and not a.is_symlink() and not b.exists()
 b.parent.mkdir(exist_ok=True,parents=True)
 sp.run(['cp','-c',a,b],check=True)
def do(arg):
 sample='试拍'in sys.argv
 label,key=arg[:2],int(arg[2:])
 job=next(q for q in jobs(label) if q['key']==key)
 st=D/'新灯'/arg
 work=D/('试验'if sample else '样片')/arg
 work.mkdir(exist_ok=True,parents=True)
 src=P/job['folder'];before=D/'上一条'/job['folder']
 assert not before.exists()
 meta=json.loads((st/'取景.json').read_text())
 nums=job['frames'];assert nums==[int(q)for q in meta]
 if sample:nums=[n for n in nums if (st/('%05d.png'%n)).is_file() and inspect(job,n)]
 rows=[];temp=D/('临时-'+arg+'.png')
 def check(p,w,h):
  with p.open('rb') as image:
   head=image.read(24);image.seek(-12,2);tail=image.read()
   assert head[:4]==b'\x89PNG' and struct.unpack('>II',head[16:24])==(w,h) and tail[4:8]==b'IEND'
 for f in nums:
  card=meta[str(f)]
  name='%05d.png'%f;bg=src/name;top=st/name;out=work/name;rect=card['region']
  assert bg.is_file() and not bg.is_symlink()
  w,h=card['size'];check(bg,w,h)
  if not rect:
   if not out.exists():clone(bg,out)
   score=['0']*6
  else:
   assert top.exists(),top
   check(top,w,h)
   args=[D/'表演合成',bg,top,temp]+list(map(str,[w,h,*rect]))
   r=sp.run(args,capture_output=True,text=True)
   if r.returncode:
    print(arg,f,r.stdout,r.stderr[:320],flush=True);raise RuntimeError('检查拼接边线')
   score=r.stdout.strip().split()
   assert len(score)==6
   check(temp,w,h)
   temp.replace(out)
  if sample or f%14==0:print('合成',arg,f,score,flush=True)
  check(out,w,h)
  rows.append([f,card['displacement'],*score,sha(bg),sha(out)])
 if sample:return
 assert len(rows)==len(nums)
 assert any(k[-1]!=k[-2]for k in rows)
 assert len(list(work.glob('*.png')))==len(rows)
 with (D/(arg+'修整.csv')).open('w',encoding='utf-8-sig',newline='')as f:
  a=csv.writer(f);a.writerow(['帧','顶点最大位移毫米','内部子像素','最大变化','区域均差','接边均差','空点','接边大差异比例','之前','修整后']);a.writerows(rows)
 print(arg,'核对',len(rows),'变化',sum(k[-1]!=k[-2]for k in rows),'接边平均差峰值',max(float(k[5])for k in rows),flush=True)
def switch(arg):
 label,key=arg[:2],int(arg[2:])
 job=next(q for q in jobs(label) if q['key']==key)
 work=D/'样片'/arg
 prev=D/'上一条'/job['folder'];src=P/job['folder']
 assert not prev.exists() and (D/(arg+'修整.csv')).is_file()
 prev.parent.mkdir(parents=True,exist_ok=True)
 ns=job['frames']
 checks=list(csv.reader((D/(arg+'修整.csv')).open(encoding='utf-8-sig')))[1:]
 assert [int(v[0]) for v in checks]==ns
 assert sorted(p.name for p in src.glob('*.png'))==sorted(p.name for p in work.glob('*.png'))==['%05d.png'%i for i in ns]
 for row in checks:
  file='%05d.png'%int(row[0])
  assert sha(src/file)==row[-2] and sha(work/file)==row[-1]
 src.rename(prev)
 try:work.rename(src)
 except:
  prev.rename(src);raise
 assert all(inspect(job,n) for n in ns)
 print(arg,'已接回',len(ns),flush=True)
for arg in sys.argv[1:]:
 if arg[-2:]in ('24','26'):
  if '切换'in sys.argv:switch(arg)
  else:do(arg)
