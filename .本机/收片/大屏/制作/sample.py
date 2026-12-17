"""取对应画格验证字幕、颜色和剪点。短样不替代整片。"""
import sys,os
from pathlib import Path
import subprocess
from score import H,cuts
P=H/'测试'
def index(i,k):
 z=cuts[i]
 return z['start']+k-1
def resolve(i,k,portrait=False):
 z=cuts[i]
 assert 0<k<=z['frames']
 if portrait:
  for folder in [H/'竖帧',P/'竖构图C',P/'竖构图B',P/'竖构图']:
   q=folder/z['slug']/('%05d.png'%k)
   if q.is_file():return q
  raise ValueError("找不到这个竖构图的渲染结果 "+str((i,k)))
 hd=H/z['folder']/('%05d.png'%k)
 sd=P/('S%02d-%04d.png'%(i,k))
 if hd.is_file():return hd
 if sd.is_file():return sd
 raise ValueError(str((i,k)))
def samples(shots):
 out=P/'过片'
 out.mkdir(exist_ok=True)
 ids=[index(i,k) for i,k in shots]
 stem='V' if int(os.getenv('LAYOUT','0'))&1 else 'H'
 dim=(1080,1920) if stem=='V' else (1920,1080)
 files=[resolve(i,k,stem=='V') for i,k in shots]
 table=P/'预演帧.txt'
 table.write_text(' '.join(map(str,ids)))
 p=subprocess.Popen(['../测试/lacquer'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,env={**os.environ,'FRAMES_TABLE':str(table)})
 end=subprocess.Popen(['ffmpeg','-y','-nostdin','-loglevel','error','-f','rawvideo','-s','%dx%d'%dim,'-pix_fmt','rgba','-r','24','-i','pipe:0','-q:v','1','-threads','2','-pix_fmt','yuvj444p',str(out/(stem+'%04d.jpg'))],stdin=p.stdout)
 p.stdout.close()
 for f in files:
  vf='scale=%d:%d:flags=lanczos,format=rgba'%dim
  subprocess.run(['ffmpeg','-v','error','-nostdin','-threads','1','-i',str(f),'-vf',vf,'-threads','1','-pix_fmt','rgba','-f','rawvideo','pipe:1'],stdout=p.stdin,check=True)
 p.stdin.close()
 if p.wait()!=0 or end.wait()!=0:raise RuntimeError('未完成')
 for j,q in enumerate(ids):
  (out/(stem+'%04d.jpg'%(j+1))).replace(out/(stem+'-%05d.jpg'%q))
 print([stem+'-%05d.jpg'%x for x in ids])
if __name__=='__main__':
 samples([tuple(map(int,v.split('/'))) for v in sys.argv[1:]])
