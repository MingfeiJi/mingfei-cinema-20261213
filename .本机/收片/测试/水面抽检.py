from pathlib import Path
import sys,subprocess as sp,numpy as np,csv
H=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(H/'制作'))
from audit import features
u='--vertical'in sys.argv
final='--final'in sys.argv
name='竖帧' if u else '帧'
foot=(H/'补拍/测试/抽检') if not final else H/'补拍'/name/'20-入水'
first,last=(25,40) if u else (25,42)
if u and final:foot=H/name/'20-入水'
def gather(p):
 q=features(['-framerate','24','-start_number',str(first),'-i',str(p/'%05d.png'),'-frames:v',str(last-first+1)],last-first+1,u).astype('f')
 std=q.std(1)
 b=q.mean(1)
 step=np.diff(b)
 residual=abs(np.diff(step))
 print(p.relative_to(H),len(b),'帧',list(map(round,b)),'亮度二阶差中位',round(np.median(residual),2),'最大',round(residual.max(),2),'帧间亮度差上限',round(abs(step).max(),2))
 return b
before=H/name/'20-入水'
old=H/'补拍/原水面'/name/'20-入水'
if old.is_dir():before=old
a=gather(before) if (before/('%05d.png'%last)).exists() else None
b=gather(foot)
if final and a is not None:
 with (H/'核验'/('水面变化-'+name+'.csv')).open('w',encoding='utf-8-sig') as h:
  writer=csv.writer(h);writer.writerow(['镜内画格','原版平均亮度','补拍平均亮度'])
  for j,(c,d) in enumerate(zip(a,b)):writer.writerow([first+j,round(float(c),3),round(float(d),3)])
