import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
def center(o):return o.matrix_world@(sum([Vector(p)for p in o.bound_box],Vector((0.,0.,0.)))/8.)
def v(x):return tuple(round(i,3)for i in x)
flower=next(o for o in s.objects if '手持 · 蔷薇' in o.name)
head=bpy.data.objects['花娘 · 面部连续曲面']
a=bpy.data.objects['花娘 | 右腕']
wall=bpy.data.objects['青金底']
print('background',v(wall.location),v(wall.dimensions))
for i in [49,73,81,101,110,124,142]:
 s.frame_set(i);bpy.context.view_layer.update()
 print(i,v(center(flower)),v(a.matrix_world.translation),v(a.location),v(a.rotation_quaternion))
print([(o.name,o.hide_render) for o in s.objects if '头发' in o.name or '花枝' in o.name ])
nodes=head.data.materials[0].node_tree.nodes
for n in nodes:
 if n.label in ('由上向下擦亮','花娘','沿网格贴合','她睁眼的时候，恢复本色','金箔','青黛素胎'):print(n.label,n.name,[(v.name,v.links[0].from_node.name if v.is_linked else '~')for v in n.inputs[:3]])
q=head.data.attributes.get('经纬 · 细分前')
if q:
 for j in [0,1,88,176,342,358,1093,35001]:
  print(j,v(q.data[j].vector),v(head.data.vertices[j].co))
for k in s.objects:
 if k.type=='LIGHT':print(k.name,v(k.data.color))
