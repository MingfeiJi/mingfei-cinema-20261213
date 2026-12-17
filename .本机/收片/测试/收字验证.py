"""比较首版字幕和交付版，在面部特写上核对上一句确实已淡出，而演唱保持原样。"""
import numpy as np,sys,hashlib,csv,subprocess as sp,re
from pathlib import Path
H=Path(__file__).resolve().parent.parent
D=H/'测试'/'收字前';O=H/'成片'
sys.path.insert(0,str(H/'制作'))
from verses import tc
def read(path,pos):
 # 取从第 23 镜起第 4 帧，在固定宽高下检查。第 23 镜从全片第 1760 帧开始。
 v=sp.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-threads','2','-filter_threads','1','-ss','%.9f'%pos,'-i',str(path),'-frames:v','1','-vf','scale=864:486:flags=area','-pix_fmt','gray','-threads','1','-f','rawvideo','pipe:1'])
 return np.frombuffer(v,dtype='uint8').reshape(486,864).astype('f')
def sound(src):
 return sp.check_output(['ffmpeg','-hide_banner','-nostdin','-v','error','-i',str(src),'-vn','-c:a','copy','-f','hash','-hash','sha256','-']).decode().strip().split('=')[-1]
data=[]
for name,offset,up,total in [('花过虹桥',0,False,21),('花过虹桥-竖屏副歌',51,True,11),('花过虹桥-竖屏',0,True,21)]:
 path=O/(name+'.mp4')
 before=D/path.name
 if not path.is_file() and name=='花过虹桥-竖屏':continue
 sub=path.with_suffix('.srt').read_text()
 line=next(q for q in sub.strip().split('\n\n') if '都跟你回家' in q)
 assert tc(73.333-offset) in line and len(sub.strip().split('\n\n'))==total
 pos=1763/24.-offset
 now=read(path,pos)
 center=.804 if up else .907
 y=round(center*486)
 band=slice(y-13,y+13)
 minus=read(O/(('花过虹桥-竖屏' if up else '花过虹桥')+'-无歌词.mp4'),1763/24.) if not up or (O/'花过虹桥-竖屏-无歌词.mp4').is_file() else None
 afterdiff=''
 if minus is not None:
  afterdiff=round(float(abs(now[band]-minus[band]).mean()),4)
  assert afterdiff<1.4,afterdiff
 diffband=res=''
 if before.is_file():
  prev=read(before,pos)
  diffband=round(float(abs(prev[band]-now[band]).mean()),4)
  res=round(float(abs(prev[:y-47]-now[:y-47]).mean()),4)
  assert diffband>1.1 and diffband>res*3,(diffband,res)
  assert sound(path)==sound(before)
 else:assert sound(path)==sound(O/'花过虹桥-竖屏-无歌词.mp4')
 data.append([path.name,total,tc(73.333-offset),diffband,res,afterdiff,sound(path)])
 print(data[-1][:6],flush=True)
with (H/'核验/眼神特写字幕.csv').open('w',encoding='utf-8-sig',newline='') as fp:
 w=csv.writer(fp)
 w.writerow(['成片','字幕数','眼神镜头前的字幕终点','收字前后原文字区域亮度差','上部画面亮度差','本版与无歌词版同区域亮度差','原声编码 SHA256']);w.writerows(data)

