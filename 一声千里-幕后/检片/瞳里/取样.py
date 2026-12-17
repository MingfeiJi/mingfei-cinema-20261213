import bpy,sys,math
from pathlib import Path
from mathutils import Vector
M=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(M/'眨眼.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
def f(v):return tuple(round(k,6)for k in v)
def center(o):return o.matrix_world@(sum([Vector(p)for p in o.bound_box],Vector((0.,0.,0.)))/8.)
for i in (93,103,117,144,162):
 s.frame_set(i);bpy.context.view_layer.update()
 for ob in [x for x in s.objects if '虹膜与瞳孔'in x.name]:
  print(i,ob.name,f(center(ob)),f(ob.dimensions),[round(x.value,3)for x in ob.data.shape_keys.key_blocks])
face=bpy.data.objects['花娘 · 面部连续曲面']
print('脸',face.name,'几何',len(face.data.vertices),'眼睑',[(k.name,k.value)for k in face.data.shape_keys.key_blocks[:5]])
print('节点',[(n.name, n.type, n.label,[x.from_node.name for x in n.inputs[0].links])for n in face.data.materials[0].node_tree.nodes if n.type in ('OUTPUT_MATERIAL','MIX_SHADER')])
iris=next(x for x in s.objects if '虹膜与瞳孔'in x.name)
print('相对',iris.parent,iris.matrix_local,iris.matrix_world)
print('材质',iris.data.materials[0].name,[(n.name,n.type)for n in iris.data.materials[0].node_tree.nodes])
print('虹膜',len(iris.data.vertices),len(iris.data.polygons),[(m.type,m.name)for m in iris.modifiers])
for k in (0,1,10,20,21,50,99,100,110,400,851,1000,2000,2025,2050,2099):
 v=iris.data.vertices[k];print(k,f(v.co),f(v.normal))
for ob in s.objects:
 if ob.type=='LIGHT':print('灯',ob.name,f(ob.location),ob.data.energy,round(ob.data.size,4))
print('相机',s.camera.data.lens,'景深',s.camera.data.dof.aperture_fstop)
print('背景',[(n.type,n.name)for n in s.world.node_tree.nodes])
print('色彩',s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure)
