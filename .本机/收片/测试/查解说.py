"""交付前核对底片与先导片的运动节奏、真实音轨以及旁白的时间范围。"""
import pathlib,sys,hashlib,subprocess as sp,csv,re
import numpy as np
H=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(H/'制作'))
from audit import features
from teaser import plan,outline
from score import cuts
import mediaaudit
win=H/'剪辑'/'配解说'
mediaaudit.OUT=win
def hear(path):
 raw=sp.check_output(['ffmpeg','-hide_banner','-nostdin','-xerror','-v','error','-i',str(path),'-vn','-ar','48000','-ac','2','-f','f32le','pipe:1'])
 v=np.frombuffer(raw,dtype='<f4').reshape(-1,2)
 assert 720000<=len(v)<=721024,(len(v),path)
 return v[:720000]
ref=hear(H/'配乐'/'十五秒-桥下拟音.wav')
def one(label):
 orient=label=='竖屏'
 name='十五秒-'+label+'-配解说'
 movie=win/(name+'.mp4')
 rows=mediaaudit.inspect((name,360,24,orient))
 assert rows[-2]==0 and rows[-3]<7 and rows[10]<-1.5
 sound=hear(movie)
 corr=[np.corrcoef(ref[:,c],sound[:,c])[0,1] for c in range(2)]
 assert min(corr)>.965,corr
 original=H/'成片'/('花过虹桥-十五秒'+label+'.mp4')
 d=(360,160,90) if orient else (360,90,160)
 v=features(['-i',str(movie)],360,orient).astype('f').reshape(d)
 s=features(['-i',str(original)],360,orient).astype('f').reshape(d)
 # 移除字幕和片名后该区域会不同。用前 303 帧画面上方的 55% 检验运动。
 delta=abs(v[:303,:round(.55*d[1])]-s[:303,:round(.55*d[1])]).mean((1,2))
 diff=abs(v[326:348]-s[326:348]).mean()
 print(label,'原声相关',min(corr),'画面差',delta.max(),diff,flush=True)
 assert delta.max()<2.8 and diff>2.
 return rows[:11]+[round(float(min(corr)),5),round(float(delta.max()),3),round(float(diff),3)]
def read():
 with (win/'十五秒-剪点.csv').open(encoding='utf-8-sig') as r:cells=list(csv.reader(r))[1:]
 assert len(cells)==11
 k=0
 for r,(t,q,f) in zip(cells,outline):
  i,j,b,e,in90,out90=map(int,r[2:])
  assert k==i==t and j-i==e-b==out90-in90 and b==f-1
  assert in90==cuts[q]['start']+b and out90<=cuts[q]['start']+cuts[q]['frames']
  k=j
 assert k==360
 times=re.findall(r'00:00:(\d+),(\d+) --> 00:00:(\d+),(\d+)',(win/'十五秒-旁白示例.srt').read_text())
 assert len(times)==4
 last=0
 for r in times:
  x,y,z,w=map(int,r);a=x+y/1000;b=z+w/1000
  assert last<=a<b<15 and b-a>1.
  last=b
read()
rows=[]
for s in ('横屏','竖屏'):
 if '--partial' in sys.argv and not (win/('十五秒-'+s+'-配解说.mp4')).is_file():continue
 rows.append(one(s))
if len(rows)==2:
 with (H/'核验'/'配解说.csv').open('w',encoding='utf-8-sig',newline='') as f:
  a=csv.writer(f)
  a.writerow(['视频','字节','宽','高','帧数','帧率','时长','采样率','声道','综合响度 LUFS','真峰值 dBTP','与独立拟音两声道相关系数下限','前 303 帧顶部 55% 亮度平均差值上限','片名处亮度平均差异'])
  a.writerows(rows)

