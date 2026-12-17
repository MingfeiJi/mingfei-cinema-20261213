"""对内核对镜头。逐一打开两场戏，检查帧区间、面部拓扑、右眼动作、口腔和相机投影。"""
from pathlib import Path
import os,bpy,sys,numpy as np,json
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
T=Path(__file__).resolve().parent
root=Path(os.environ.get('MOVIE_ROOT',T.parent))
R=[]
for name in ['取形','眨眼']:
 p=root/(name+'.blend')
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 s=bpy.context.scene
 r=s.render
 cam=s.camera
 lens=cam.data.lens
 shape=bpy.data.objects['花娘 · 面部连续曲面']
 face=shape.data
 assert len(face.vertices)==65824 and len(face.polygons)==65230
 assert bpy.data.objects['花娘 · 唇内 · 口腔'].get('颏侧收口')
 assert all(im.packed_file for im in bpy.data.images if im.type=='IMAGE'and im.source=='FILE')
 assert not bpy.data.libraries
 assert (r.resolution_x,r.resolution_y,r.resolution_percentage,r.fps)==(1080,1920,100,24)
 lo,hi=((1,114) if name=='取形'else(49,144))
 assert (s.frame_start,s.frame_end)==(lo,hi)
 row={'场景':p.name,'首帧':lo,'末帧':hi,'面部顶点数':len(face.vertices),'面部多边形':len(face.polygons),'依赖外部文件数':len(bpy.data.libraries)}
 if name=='取形':
  iris=next(o for o in s.objects if '右眼 · 虹膜与瞳孔'in o.name)
  pt=sum([Vector(v)for v in iris.bound_box],Vector())/8
  pos=json.loads((root/'制作/取形坐标.json').read_text())
  values=[]
  for f in range(1,115):
   s.frame_set(f);bpy.context.view_layer.update()
   x,y,z=world_to_camera_view(s,cam,iris.matrix_world@pt)
   values.append(max(abs(x*1080-pos[f-1][0][0]),abs((1-y)*1920-pos[f-1][0][1])))
  assert max(values)<.2,max(values)
  row['右眼逐帧重投影最大误差像素']=round(max(values),4)
  row['核过坐标的画格数']=len(values)
 else:
  assert len(face.attributes['经纬 · 细分前'].data)==65824
  k=face.shape_keys.key_blocks
  rec=[]
  for f in [49,71,89,95,100,109,120,144]:
   s.frame_set(f);bpy.context.view_layer.update()
   rec.append([(a.name,round(a.value,4)) for a in k])
  moved={k1 for t in rec for k1,v in t if abs(v-next(u for w,u in rec[0] if w==k1))>.11}
  print('形变',sorted(moved),flush=True)
  assert moved
  row['发生变化的主要形态键']=sorted(moved)
 R.append(row)
 print('单独打开',row,flush=True)
(T/'建模复核.json').write_text(json.dumps(R,ensure_ascii=False,indent=1))
