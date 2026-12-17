from pathlib import Path
import numpy as np,subprocess as sp
def trace(p):
 cmd=['ffmpeg','-v','error','-ss',str(197/24.),'-threads','1','-i',p,'-filter_threads','1','-vf','format=gray','-frames:v','52','-threads','1','-f','rawvideo','-']
 x=np.frombuffer(sp.check_output(cmd),np.uint8).reshape((-1,2,960,1080)).astype(float)
 assert x.shape[0]==52
 yy=[]
 for f in range(0,52,2):
  v=x[f,1]-x[f,0];d=v[340:544,185:249].mean(1)
  pk=int(d.argmax())
  yy.append((f,f//2+20,pk+340,round(float(d[pk]),1),sum(v[340:544,168:273].max(0)>4)))
 print(yy)
 Path('细线位置.txt').write_text('\n'.join(map(str,yy)))
if __name__=='__main__':trace('../../眼里有灯/细节-无字.mp4')
