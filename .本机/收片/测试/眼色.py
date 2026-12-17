"""量出虹膜范围里的近黑占比和色阶。只读。根据相机投影逐格比对，眼睑闭合时另看小样。"""
from pathlib import Path
import sys,os,json,subprocess as sp,csv,numpy as np,struct
T=Path(__file__).resolve().parent;P=T.parent
D=T/'口形检查';D.mkdir(exist_ok=True)
def inspect(mode,bank='新'):
 key=mode.replace('大屏','横屏')
 sc=json.loads((T/('眼与口-'+key+'.json')).read_text())
 if key=='金线':path=Path('帧/金线')
 else:
  base=P/('大屏/帧'if '大屏'in mode else'竖帧' if '竖屏'in mode else '帧')
  path=next(base.glob(key[-2:]+'-*')).relative_to(P)
 main=P if bank=='新' else T/('原片实底'if bank=='原'else '光学实底'if bank=='合'else '拍摄实底')
 src=main/path
 files=sorted(src.glob('[0-9][0-9][0-9][0-9][0-9].png'))
 if not files:return
 st=int(files[0].stem);total=len(files)
 assert st+total-1==int(files[-1].stem)
 with files[0].open('rb')as f:w,h=struct.unpack('>II',f.read(24)[16:24])
 cmd=['ffmpeg','-v','error','-threads','2','-filter_threads','1','-nostdin','-xerror','-framerate','24','-start_number',str(st),'-i',src/'%05d.png','-frames:v',str(total),'-an','-pix_fmt','rgb24','-threads','1','-f','rawvideo','pipe:1']
 p=sp.Popen(cmd,stdout=sp.PIPE)
 result=[]
 for row in files:
  nr=int(row.stem);x=np.frombuffer(p.stdout.read(w*h*3),np.uint8).reshape((h,w,3))
  proj=sc[str(nr)]
  points=[]
  for a,b,c,d in proj['eyes']:
   X,Y,U,V=int(w*a),int(h*b),int(w*c+1),int(h*d+1)
   patch=x[max(0,Y):min(h,V),max(0,X):min(w,U),:]
   if X>w or Y>h or U<0 or V<0 or patch.size<75:points += [-1.]*4;continue
   y=patch.astype('f')
   points +=[round(float(v),4) for v in [(np.max(y,axis=2)<=3).mean(),(np.max(y,axis=2)<=12).mean(),np.mean(y),np.std(y)]]
  result.append([nr]+points)
 assert p.wait()==0
 with (D/(bank+mode+'虹膜.csv')).open('w',encoding='utf-8-sig',newline='')as r:
  q=csv.writer(r);q.writerow(['帧','右纯黑','右深','右均值','右标准差','左纯黑','左深','左均值','左标准差']);q.writerows(result)
 records=np.array(result);anomaly=[v[0]for v in result if max(v[1],v[5])>.023]
 def flatten(a):
  groups=[]
  for k in a:
   if not groups or k!=groups[-1][-1]+1:groups.append([])
   groups[-1].append(k)
  return ','.join(str(g[0])+('–'+str(g[-1]) if len(g)>1 else '')for g in groups)
 print(bank,mode,st,'至',st+total-1,'纯黑比例峰值',round(max(records[:,1].max(),records[:,5].max()),3),'候选',len(anomaly),flatten(anomaly),flush=True)
if __name__=='__main__':
 for arg in sys.argv[1:]:inspect(arg[1:],arg[0])
