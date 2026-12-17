"""从单机位工程和交付双机位场景分别渲染同一画格，检验相机、姿势及材质。"""
import sys,os,csv,json,subprocess as sp
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from score import H,cuts
from render import draw
import numpy as np
a=H/'测试'/'双机位比图'
rows=[]
for i,k in [(5,59),(17,60),(26,40),(22,70)]:
 item=cuts[i]
 for up in (False,True):
  outputs=[]
  for orig in (True,False):
   folder=Path('测试/双机位比图含快门')/(('单' if orig else '双')+('竖' if up else '横'))/item['slug']
   scene=item['scene'] if orig else '片场/'+item['scene']
   scheduled=next(z for z in json.loads((H/'镜头'/('竖幅队列.json' if up else '出图队列.json')).read_text()) if z['key']==i)
   draw(dict(blur=scheduled['blur'],key=i,upright=up,scene=scene,folder=folder,frames=[k],scale=23,samples=4,min_samples=2,gpu=False,compression=10))
   o=H/folder/('%05d.png'%k)
   b=sp.check_output(['ffmpeg','-v','error','-threads','1','-i',str(o),'-threads','1','-f','rawvideo','-pix_fmt','rgb24','-'])
   outputs.append(np.frombuffer(b,dtype=np.uint8))
  diff=np.abs(outputs[0].astype('f')-outputs[1].astype('f'))
  rows.append([item['slug'],k,'竖屏' if up else '横屏',len(diff)//3,float(diff.mean()),int(diff.max()),int(np.count_nonzero(diff))])
  print('样本',rows[-1],flush=True)
with (H/'核验'/'双机位比图.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f)
 w.writerow(['镜头','帧','比例','像素数量','平均颜色差','单色通道最大差','有差异的颜色通道数'])
 w.writerows(rows)

