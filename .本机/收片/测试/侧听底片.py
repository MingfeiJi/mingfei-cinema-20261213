from pathlib import Path
import subprocess as sp,hashlib,struct
from 接回表演 import clone,sha
T=Path(__file__).resolve().parent;P=T.parent;D=T/'明眸';s=P/'合辑';file=s/'花娘侧听.mp4';orig=D/'修改前/合辑/花娘侧听.mp4'
if not orig.is_file():clone(file,orig)
assert sha(orig)==sha(file)
cmd=(s/'合成.sh').read_text().splitlines()
st=next(r for r in cmd if r.startswith(' ffmpeg'))
assert st.endswith(' 花娘侧听.mp4')
temp=D/'花娘侧听.mp4'
sp.run(['bash','-c',st.replace(' 花娘侧听.mp4',' "$1"'),'bash',temp],cwd=s,check=True)
def info(p):
 cmd=['ffmpeg','-nostdin','-v','error','-threads','2','-i',p,'-map','0:v:0','-f','framemd5','-']
 return [s.split()[-1]for s in sp.check_output(cmd,text=True).splitlines()if not s.startswith('#')]
old=info(orig);new=info(temp)
assert len(old)==len(new)==73 and len(set(new))==73
print('实际更新帧',[(k+1)for k in range(73) if old[k]!=new[k]][:16],flush=True)
if old[10:63]!=new[10:63]:
 import numpy as np
 def frames(p):
  return sp.Popen(['ffmpeg','-v','error','-threads','2','-i',p,'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
 v=frames(orig);w=frames(temp);level=[]
 for i in range(73):
  a,b=(np.frombuffer(t.stdout.read(1920*1080*3),np.uint8)for t in (v,w))
  level.append(float(np.mean(np.abs(a.astype('f')-b))))
 assert v.wait()==w.wait()==0
 print('59 秒选段的逐帧均差上限',max(level[10:63]),'最后三帧',level[70:],flush=True)
 # 长画面组的前向预测会受片尾重拍画格影响，用结构相似度检验原合辑引用的画格。
 import re
 target=D/'侧听结构.log'
 sp.run(['ffmpeg','-loglevel','error','-threads','1','-i',orig,'-threads','1','-i',temp,'-filter_complex','[0:v][1:v]ssim=stats_file='+str(target),' -f'.strip(),'null','-'],check=True)
 values=[float(re.search('All:([0-9.]+)',s)[1])for s in target.read_text().splitlines()]
 print('结构相似度最低',min(values[10:63]),flush=True)
 assert len(values)==73 and old[:41]==new[:41] and max(level[10:63])<1 and min(values[10:63])>.98
assert sha(temp)!=sha(orig) and sha(file)==sha(orig)
temp.replace(file)
print('试录底片 73 帧已核，合辑所用为第 11 到 63 帧。',flush=True)
