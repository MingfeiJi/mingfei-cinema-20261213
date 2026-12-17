import bpy
from pathlib import Path
import numpy as np
from mathutils import Vector
s=bpy.context.scene
def vec(p):return tuple(round(v,4)for v in p)
for o in s.objects:
 if o.type=='CAMERA' or (o.type=='EMPTY' and ('花娘'not in o.name or o.name.endswith(('位','头','发','肩','腕','束','眼','首',' neck')))) or o.type=='LIGHT' or any(k in o.name for k in ['灯影','面部','手持 · 蔷薇','朱绳','花枝','幕','背景']):
  print(o.name,o.type,'父',o.parent.name if o.parent else '-','位',vec(o.matrix_world.translation),'尺',vec(o.dimensions),'光能',round(o.data.energy,2)if o.type=='LIGHT'else'-')
head=bpy.data.objects['花娘 · 面部连续曲面']
tgt=head
while tgt is not None:
 print('头部上级',tgt.name,tgt.rotation_mode);tgt=tgt.parent
print('面部材质',[(t.name)for t in head.data.materials])
print('活动节点',[(n.name,n.label)for n in head.data.materials[0].node_tree.nodes if n.type in ['VALUE','MIX_SHADER']][-12:])
a=[x for x in s.objects if '虹膜与瞳孔' in x.name]
def center(o):return o.matrix_world@(sum([Vector(p)for p in o.bound_box],Vector((0.,0.,0.)))/8.)
for i in [49,74,87,97,106,117,130,144]:
 s.frame_set(i);bpy.context.view_layer.update()
 print(i,*[vec(center(x))for x in a],'面向',vec(head.matrix_world.to_euler()),'站位',vec(bpy.data.objects['花娘 | 站位'].rotation_euler))
print('根级物体',[(o.name)for o in s.objects if o.parent is None][:34])
print('材质灯光',s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.world.name,s.render.engine)
