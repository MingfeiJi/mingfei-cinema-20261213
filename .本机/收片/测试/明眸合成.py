"""灯光与摄影机取自同一镜头。逐图验证接边与瞳色，先生成一整组，再替换本机工作副本，原镜头按路径保留。"""
from pathlib import Path
import os,sys,csv,json,time,struct,subprocess as sp,numpy as np,hashlib,shutil
T=Path(__file__).resolve().parent;P=T.parent;D=T/'明眸'
sys.path.insert(0,str(T))
from 接回表演 import sha,clone
def checks(p,w,h):
 assert p.is_file() and not p.is_symlink(),p
 with p.open('rb')as f:
  h1=f.read(24);f.seek(-12,2)
  assert h1[:4]==b'\x89PNG' and struct.unpack('>II',h1[16:24])==(w,h) and f.read()[4:8]==b'IEND'
def pct(p,w,h,pts):
 jpg=sp.check_output(['ffmpeg','-nostdin','-loglevel','error','-threads','1','-i',p,'-filter_threads','1','-threads','1','-f','rawvideo','-pix_fmt','rgb24','pipe:1'])
 img=np.frombuffer(jpg,np.uint8).reshape(h,w,3)
 values=[]
 for x,y,l,b in pts:
  if x>=1 or y>=1 or l<=0 or b<=0:continue
  box=img[max(0,int(y*h)):min(h,int(b*h+1)),max(0,int(x*w)):min(w,int(l*w+1)),:]
  if box.size<75:continue
  values.append(float((box.max(2)<4).mean()))
 return round(max(values or [0]),5)
def work(arg,final=False):
 label,part=arg.split(':');nums=[]
 for seq in part.split(','):
  lim=list(map(int,seq.split('-')));nums.extend(range(lim[0],lim[-1]+1))
 src=D/'眼光'/label;meta=json.loads((src/'取景.json').read_text())
 eyes=json.loads((T/('眼与口-'+label+'.json')).read_text())
 multi=json.loads((D/('群像-'+label+'.json')).read_text()) if label.endswith('08') else {}
 res=D/'试映'/label;res.mkdir(parents=True,exist_ok=True)
 info=D/('签收-'+label+'.csv')
 sheet=[]
 if final:
  with info.open(encoding='utf-8-sig')as handle:
   reader=csv.DictReader(handle);paths=list(reader)
  assert [int(v['帧'])for v in paths]==nums
  assert max(float(v['新纯黑'])for v in paths)<.097
  assert max(float(v['接边均差'])for v in paths)<7.
  assert max(float(v['原纯黑'])for v in paths)>.11
  for v in paths:
   n=v['帧'];name='%05d.png'%int(n);folder=meta[n]['folder'];bg=P/folder/name;out=res/name;prev=D/'原底'/folder/name
   assert sha(bg)in (v['原摘要'],v['新摘要']) and sha(out)==v['新摘要']
   if prev.exists():assert sha(prev)==v['原摘要']
   else:assert sha(bg)==v['原摘要'];clone(bg,prev)
   if sha(bg)==v['新摘要']:continue
   temp=D/('临时-'+label+'.png')
   clone(out,temp);assert sha(temp)==v['新摘要'] and sha(bg)==v['原摘要']
   temp.replace(bg)
  assert all(sha(P/meta[v['帧']]['folder']/('%05d.png'%int(v['帧'])))==v['新摘要']for v in paths)
  print('合回',label,len(paths),'复核原件摘要和新副本通过',flush=True);return
 for f in nums:
  data=meta[str(f)];name='%05d.png'%f
  bg=P/data['folder']/name;top=src/name;out=res/name;w,h=data['size'];rect=data['region']
  assert not (D/'原底'/data['folder']/name).exists()
  checks(bg,w,h);checks(top,w,h)
  tmp=D/('压片-'+label+'.png')
  r=sp.run([T/'柔颊/表演合成',bg,top,tmp]+list(map(str,[w,h,*rect])),capture_output=True,text=True)
  if r.returncode:print(label,f,r.returncode,r.stdout[:131],r.stderr[:121],flush=True);raise RuntimeError('需人工看接边')
  notes=r.stdout.strip().split();assert len(notes)==6
  checks(tmp,w,h);tmp.replace(out)
  pts=[a for k in ['花娘','罗娘']for a in multi[str(f)][k]] if multi else eyes[str(f)]['eyes']
  before,after=[pct(p,w,h,pts)for p in [bg,out]]
  sheet.append([f,before,after,*notes,sha(bg),sha(out)])
  if after>.093 or f%15==0 or float(notes[3])>6:print(label,f,before,after,'均差',notes[3],flush=True)
 assert len(sheet)==len(nums)>0
 print('本组',label,len(nums),'原及新纯黑峰值',max(x[1]for x in sheet),max(x[2]for x in sheet),'接边均差峰值',max(float(x[6])for x in sheet),flush=True)
 with info.open('w',encoding='utf-8-sig',newline='')as a:
  b=csv.writer(a);b.writerow(['帧','原纯黑','新纯黑','内部子像素','差异峰值','区域均差','接边均差','空点','接边大差异比例','原摘要','新摘要']);b.writerows(sheet)
if __name__=='__main__':
 for label in sys.argv[2:]:work(label,sys.argv[1]=='合回')
