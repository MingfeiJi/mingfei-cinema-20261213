from pathlib import Path
import sys,os,shutil,subprocess as sp
H=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(H/'制作'))
from gallery import samples,resolve,D,picks
from score import cuts
os.chdir(D)
for upright in (False,True):
 os.environ.update(dict(STILLS='1',LAYOUT='5' if upright else '0',CLEAN='1'))
 i=20;j=picks[i-1];x=cuts[i]
 q=resolve(i,j,upright)
 assert q==H/('竖帧' if upright else '帧')/x['slug']/('%05d.png'%j)
 samples([(i,j)])
 a=H/'测试'/'过片'/(('V' if upright else 'H')+'-%05d.jpg'%(x['start']+j-1))
 f=H/'片场/样张'/(('竖' if upright else '横')+x['slug']+'.jpg')
 tmp=H/'补拍/测试'/f.name
 sp.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-threads','1','-i',str(a),'-filter_threads','1','-vf',('scale=594:1056:' if upright else 'scale=1056:594:')+'flags=lanczos','-frames:v','1','-q:v','2','-threads','1',str(tmp)],check=True)
 assert tmp.stat().st_size>8000
 if not (H/'补拍/原水面'/f.name).exists():shutil.copy2(f,H/'补拍/原水面'/f.name)
 shutil.copy2(tmp,f)
 shutil.copy2(f,H/'剪辑/样张'/f.name)
print('同步新样张')

