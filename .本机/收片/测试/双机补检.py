"""复核重出的 4 镜。与原始单画幅制作文件分别从内壁改起，最后对照摄影机与时间点，并实渲同一帧。"""
from pathlib import Path
import os,sys,csv,bpy,subprocess as sp,numpy as np
T=Path(__file__).resolve().parent
sys.path[:0]=[str(T.parent/'制作'),str(T)]
from 唇内几何 import carve,depth
from dual import augment,cuts,queue,H
from render import draw
d=H/'片场/核验'
jobs=[(5,59),(24,35),(25,50),(26,40)]
def proof():
 a=d/'摄影机检查.csv'
 b=d/'双机位比图.csv'
 def read(p):
  return list(csv.reader(p.open(encoding='utf-8-sig',newline='')))
 def write(p,x):
  temp=T/('新-'+p.name)
  with temp.open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(x)
  temp.replace(p)
 rows=read(a)
 fixes={cuts[i]['slug'] for i,k in jobs}
 pix=[e for e in read(b) if e[0] not in fixes]
 for i,m in jobs:
  single=H/cuts[i]['scene']
  assert single.is_file() and single.parent==H/'镜头' and not single.is_symlink()
  bp=T/'正本原样'/single.name
  assert bp.is_file()
  bpy.ops.wm.open_mainfile(filepath=str(bp),load_ui=False,use_scripts=False)
  objs=[o for o in bpy.data.objects if '口腔' in o.name]
  assert objs
  for o in objs:
   carve(o)
   assert min(depth(o).values())>0
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(single),compress=True,relative_remap=False)
  assert rows[i][1]==cuts[i]['slug']
  rows[i]=augment(i,False)
  for vert in (False,True):
   view=[]
   for orig in [True,False]:
    out='测试/两版比对/'+('单' if orig else '双')+('竖' if vert else '横')+'/'+cuts[i]['slug']
    scene=cuts[i]['scene'] if orig else '片场/'+cuts[i]['scene']
    scheduled=queue('竖幅队列' if vert else '出图队列')[i]
    draw(dict(key=i,upright=vert,scene=scene,folder=out,frames=[m],blur=scheduled['blur'],scale=23,samples=4,min_samples=2,gpu=False,compression=10))
    item=H/out/('%05d.png'%m)
    view.append(np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-threads','1','-i',str(item),'-threads','1','-f','rawvideo','-pix_fmt','rgb24','-']),dtype='u1'))
   diff=np.abs(view[0].astype('f')-view[1].astype('f'))
   pix.append([cuts[i]['slug'],m,'竖屏' if vert else '横屏',len(diff)//3,float(diff.mean()),int(diff.max()),int(np.count_nonzero(diff))])
   print('单机位与双机位结果',pix[-1],flush=True)
   assert diff.mean()<.02 and diff.max()<8
 for row in rows[1:]:assert int(row[-1])==(H/'片场'/'镜头'/(row[1]+'.blend')).stat().st_size
 pix=[pix[0]]+sorted(pix[1:],key=lambda v:v[0])
 assert len(pix)==13 and len(rows)==28
 write(a,rows);write(b,pix)
 for p in (a,b):
  if (H/'核验'/p.name).exists():
   import shutil
   shutil.copyfile(p,H/'核验'/p.name)
 print('实测完毕',len(rows)-1,len(pix)-1)
proof()
