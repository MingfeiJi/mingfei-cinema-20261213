# 在制片副本里处理口腔后壁。镜头的帧号、机位和表演都不变。
from pathlib import Path
import os,bpy,numpy as np
from mathutils.bvhtree import BVHTree
import json
root=Path(__file__).resolve().parent.parent
def carve(o):
 # 加深口腔下方的内壁。口缝处的形状、门齿和外唇不移动。
 if '口腔' not in o.name:return False
 if o.get('颏侧收口'):return True
 mesh=o.data
 assert len(mesh.vertices)==58*12 and not mesh.shape_keys
 assert mesh.vertices[29].co.z>mesh.vertices[667].co.z
 for v in mesh.vertices:
  t=(v.index//58)/11
  k=min(1.,max(0.,(t-.49)/.39))
  v.co.y+=.0061*k*k*(3.-2.*k)
 mesh.update()
 o['颏侧收口']='把唇内面的下段向后收进面壳，保留上排、齿列和口缝。'
 return True

def skin(o):
 name=o.name.split(' · ')[0]
 return next(q for q in bpy.data.objects if name+' · 面部连续曲面'in q.name and q.parent==o.parent)
def depth(o):
 # 下沿沿法线附近的前后距离，单位毫米。取面部细分前的四边面。
 head=skin(o)
 m=head.data
 f=[];k=set()
 for v in m.polygons:
  a=v.vertices[0];co=m.vertices[a].co
  if co.z>=-.002 or co.z<=-.049 or abs(co.x)>.035 or co.y>-.068:continue
  f.append(tuple(v.vertices));k.update(v.vertices)
 tri=BVHTree.FromPolygons([v.co for v in m.vertices],f)
 out={}
 for row in range(12):
  samples=[]
  for vertex in o.data.vertices[row*58:(row+1)*58]:
   p=vertex.co
   r=tri.ray_cast((p.x,-.2,p.z),(0.,1.,0.))
   if r[0] is not None:samples.append(round((p.y-r[0].y)*1000.,3))
  out[row]=min(samples) if samples else 9.9
 return out
def setup():
 frames=root/'片场/镜头'
 targets=[root/'Blender/花娘-金线开妆.blend']+[next(frames.glob('%02d-*.blend'%i)) for i in (5,24,25,26)]
 record={}
 for p in targets:
  bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
  scene=bpy.context.scene
  oral=[o for o in bpy.data.objects if '口腔' in o.name]
  assert len(oral)>=1,p
  seen=set()
  info=[]
  for o in oral:
   if o.data.name in seen:continue
   seen.add(o.data.name)
   orig=depth(o)
   prev={i for i,d in orig.items() if d<0}
   if '24-' in p.name and min(orig.values())>1.65:
    info.append(dict(actor=o.name,before=orig,after=orig,changed=False));continue
   assert carve(o)
   after=depth(o)
   assert min(after.values())>0,(p,o.name,after)
   info.append(dict(actor=o.name,before=orig,after=after,changed=True))
  print(p.name,[(i['actor'],min(i['before'].values()),min(i['after'].values()),i['changed'])for i in info],flush=True)
  record[p.name]=info
  if any(x['changed']for x in info):
   temp=p.with_name('临时-'+p.name)
   bpy.context.preferences.filepaths.save_version=0
   bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True,relative_remap=False)
   assert temp.stat().st_size>2500000
   temp.replace(p)
 (root/'测试/唇内几何.json').write_text(json.dumps(record,ensure_ascii=False,indent=1))
if __name__=='__main__':setup()
