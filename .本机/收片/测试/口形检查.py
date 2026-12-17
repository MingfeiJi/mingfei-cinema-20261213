"""比较补拍前后的独立音视频。逐帧读出画面，另做实际成片的同帧检查，限定为本机审片。"""
from pathlib import Path
import subprocess as sp,json,csv,hashlib,sys,numpy as np
from scipy.ndimage import uniform_filter
T=Path(__file__).resolve().parent;P=T.parent
G=T/'退底'
D=T/'口形检查';D.mkdir(exist_ok=True)
def probe(v):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(v)]))['streams']
def sound(p):
 cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-i',p,'-vn','-ac','2','-ar','48000','-f','f32le','pipe:1']
 return np.frombuffer(sp.check_output(cmd),dtype='<f4')
def qa(p,name):
 before=G/p.relative_to(P)
 assert before.is_file()and p.is_file()
 s1,s2=probe(p),probe(before)
 for k in ('nb_frames','width','height','r_frame_rate','codec_name'):assert s1[0][k]==s2[0][k]
 u,v=sound(p),sound(before)
 n=min(len(u),len(v));assert abs(len(u)-len(v))<4096
 ac=float(np.corrcoef(u[:n:7],v[:n:7])[0,1]);assert ac>.993,(name,ac)
 w,h=int(s1[0]['width']),int(s1[0]['height'])
 n=int(s1[0]['nb_frames'])
 tw,th=(480,270) if w>h else(270,480)
 cuts=[(0,n)]
 if n==2160:cuts=[(330,464),(1830,2084)]
 if n==360:cuts=[(214,317)]
 if n==936:cuts=[(0,193),(685,933)] if '一声千里'in p.name else [(587,859)]
 rows=[];picks=[]
 def decode(src,i,j):
  cmd=['ffmpeg','-v','error','-xerror','-nostdin','-filter_threads','1','-threads','2','-ss','%.9f'%(i/24.),'-i',str(src),'-an','-vf','scale=%d:%d:flags=area:in_color_matrix=bt709,format=rgb24'%(tw,th),'-frames:v',str(j-i),'-threads','1','-f','rawvideo','-']
  return sp.Popen(cmd,stdout=sp.PIPE)
 for i,j in cuts:
  a=decode(before,i,j);b=decode(p,i,j)
  for f in range(i,j):
   k=tw*th*3
   x=np.frombuffer(a.stdout.read(k),np.uint8).reshape((th,tw,3)).astype('f')
   y=np.frombuffer(b.stdout.read(k),np.uint8).reshape((th,tw,3)).astype('f')
   delta=x-y
   d=np.abs(delta).mean(axis=2)
   # 红色多余部分变成肤色的区域。须人工看代表帧，不能仅凭色差断言穿帮原因。
   lost=((delta[:,:,0]-.67*delta[:,:,1]-.33*delta[:,:,2])*.64-.36*delta.mean(axis=2))
   lost=uniform_filter(lost,(3,5))
   cy,cx=np.unravel_index(np.argmax(lost),lost.shape)
   rows.append([f,round(float(d.mean()),4),round(float(np.quantile(d[::3,::3],.997)),4),round(float(lost[cy,cx]),3),round(int(cx)/tw,4),round(int(cy)/th,4)])
  assert a.wait()==b.wait()==0
 selections=[]
 for r in sorted(rows,key=lambda row:-row[3]):
  if all(abs(r[0]-v[0])>14 for v in selections):
   selections.append(r)
   if len(selections)>=3:break
 score=np.array(rows);summary=dict(文件=p.name,抽查帧=len(rows),平均绝对差最大值=round(float(max(score[:,1])),4),声轨相关系数=round(ac,8),同帧候选=selections)
 print(name,summary['平均绝对差最大值'],summary['声轨相关系数'],selections[0],flush=True)
 with (D/(name+'.csv')).open('w',encoding='utf-8-sig',newline='')as r:
  x=csv.writer(r);x.writerow(['画格','缩略平均绝对差','差异分位数','偏红修正候选','x','y']);x.writerows(rows)
 (D/(name+'.json')).write_text(json.dumps(summary,ensure_ascii=False,indent=1))
 for j,r in enumerate(selections[:2]):
  f=r[0];sf=round(min(w,h)*.412)
  l=max(0,min(w-sf,int(w*r[4]-sf*.5)));t=max(0,min(h-sf,int(h*r[5]-sf*.648)))
  key='crop=%d:%d:%d:%d,scale=382:382:flags=lanczos'%(sf,sf,l,t)
  run=['ffmpeg','-v','error','-nostdin','-y','-filter_complex_threads','1']
  for z in (before,p):run+=['-threads','2','-ss','%.9f'%(f/24.),'-i',str(z)]
  run+=['-filter_complex','[0:v]'+key+'[a];[1:v]'+key+'[b];[a][b]hstack','-q:v','1','-frames:v','1',D/(name+str(j)+'.jpg')]
  sp.run(run,check=True)
 assert max(score[:,1])<12
def inspect(k):
 d=json.loads((T/('已印-'+k+'.json')).read_text())
 x=[P/p for p in d if p.endswith('.mp4') and '无歌词' not in p]
 for i,p in enumerate(x):
  qa(p,k+('附'+str(i)if i else''))
if __name__=='__main__':
 for label in sys.argv[1:]:inspect(label)
