"""检查素胎末段的眼球材质和镜头衔接。保留原始画面、模型和压缩版本。"""
from pathlib import Path
import numpy as np
import hashlib,json,subprocess as sp,sys,os
T=Path(__file__).resolve().parent;M=T.parent;D=T/'瓷瞳'
first=91
pts=json.loads((M/'制作/取形坐标.json').read_text())
assert pts==json.loads((D/'旧点.json').read_text())
q=sorted((D/'取形').glob('[0-9]*.png'));assert [int(v.stem)for v in q]==[87,88,*range(first,115)]
def check(d):
 cmd=['ffmpeg','-nostdin','-xerror','-v','error','-threads','2','-filter_threads','1','-f','image2','-pattern_type','glob','-i',str(d/'[0-9]*.png'),'-an','-pix_fmt','rgb24','-threads','1','-f','rawvideo','pipe:1']
 pipe=sp.Popen(cmd,stdout=sp.PIPE)
 rows=sorted(d.glob('[0-9]*.png'))
 e={}
 for rel in rows:
  f=int(rel.stem);pt=np.round(pts[f-1][0]).astype(int);x,y=pt
  a=np.frombuffer(pipe.stdout.read(1080*1920*3),np.uint8).reshape(1920,1080,3)
  patch=a[y-44:y+44,x-36:x+36,:]
  e[f]=[int((patch.max(2)<6).sum()),round(float(patch.mean()),2)]
  if e[f][0]>0:print('低亮度像素',f,e[f][0],flush=True)
 assert pipe.wait()==0
 return e
if '核对' in sys.argv:
 rows=check(M/'取形')
 assert len(rows)==114 and max(i[0]for i in rows.values())<16
 print('取形校验完成',len(rows))
 (T/'瓷面核对.json').write_text(json.dumps(rows,ensure_ascii=False))
 raise SystemExit(0)
ref=json.loads((T/'瓷面逐帧.json').read_text())
repl=check(D/'取形')
assert max(i[0]for i in repl.values())<16
for f in (87,88):
 assert ref[f-1][0]==f and abs(ref[f-1][2]-repl[f][1])<2.8
 print('重叠',f,ref[f-1][2],repl[f][1],flush=True)
B=D/'转侧前';B.mkdir(exist_ok=False)
def clone(a,b):
 assert a.is_file() and not a.is_symlink() and not b.exists()
 sp.run(['cp','-c',a,b],check=True)
for f in range(first,115):
 p='%04d.png'%f;dest=M/'取形'/p
 clone(dest,B/p)
for p in ('取形.blend','取形.mp4','检片/建模复核.json'):
 clone(M/p,B/Path(p).name)
for f in range(first,115):
 p='%04d.png'%f
 clone(D/'取形'/p,D/'正片修改.png')
 (D/'正片修改.png').replace(M/'取形'/p)
clone(D/'取形.blend',D/'正片修改.blend')
(D/'正片修改.blend').replace(M/'取形.blend')
(M/'取形.mp4').rename(B/'上次编码.mp4')
sys.path.insert(0,str(M/'制作'));sys.argv=['剪辑','人物']
from 剪辑 import encodeclay
encodeclay()
print('已完成编码',flush=True)
