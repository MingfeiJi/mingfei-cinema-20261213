from pathlib import Path
import sys,subprocess as sp,csv,hashlib,json
import numpy as np
H=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(H/'制作'))
from audit import features
from finalcut import inspectfilm
from score import cuts
from teaser import plan
import mediaaudit
vertical='--vertical' in sys.argv
side='竖屏' if vertical else '横屏'
old=H/'补拍/原水面'
a=Path('成片')/('花过虹桥-十五秒'+side+'.mp4')
s=H/a
v=mediaaudit.inspect((a.stem,360,24,vertical))
assert v[12]<4 and not v[13] and v[10]<-.8
last=features(['-i',str(old/a)],360,vertical).astype('f');now=features(['-i',str(s)],360,vertical).astype('f')
ids=[idx for idx,(k,f,p) in enumerate(plan()) if k==20 and f>=25 and f<=40]
assert len(ids)==16
measure=lambda x:abs(np.diff(x.mean(1),n=2))
q=measure(last[ids]);b=measure(now[ids])
err=abs(last-now).mean(1)
z=[n for n,(k,f,p) in enumerate(plan()) if k!=20]
db=float(err[z].mean())
out={'电影':s.name,'尺寸':[v[2],v[3]],'画格':v[4],'镜内帧段':[25,40],'补拍前相邻亮度变化的二阶差分中位':round(float(np.median(q)),4),'补拍后相邻亮度变化的二阶差分中位':round(float(np.median(b)),4),'其余镜头亮度绝对差均值':round(db,4),'其他镜头最大帧差':round(float(err[z].max()),3),'文件SHA256':hashlib.sha256(s.read_bytes()).hexdigest()}
print(out,flush=True)
assert db<1.3 and np.median(b)<.71*np.median(q)
# 三维重拍前后的预告使用同一份录音，校对编码后的声音没有移位。
def ah(f):
 return hashlib.sha256(sp.check_output(['ffmpeg','-hide_banner','-nostdin','-v','error','-xerror','-i',str(f),'-vn','-c:a','pcm_s16le','-f','s16le','pipe:1'])).hexdigest()
assert ah(s)==ah(old/a)
out['解码后音轨保持原样']=True
(H/'核验'/('水面新片-'+side+'.json')).write_text(json.dumps(out,ensure_ascii=False,indent=1))

