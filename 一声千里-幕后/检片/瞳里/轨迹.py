import bpy,numpy as np
from pathlib import Path
from mathutils import Vector
M=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(M/'封面/瞳里.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
o=bpy.data.objects['花娘 · 瞳中虹桥'];lamp=bpy.data.objects['花火 02']
print('灯',lamp.matrix_world.translation)
face=bpy.data.objects['花娘 · 面部连续曲面']
print('眼线',[ (t.name,len(t.data.vertices),len(t.data.materials)) for t in s.objects if '瞳孔'in t.name])
for i in (1,33,56,76,83,95,105,119,127,136,146):
 s.frame_set(i);bpy.context.view_layer.update()
 eye=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 t=o.matrix_world@eye.data.vertices[0].co
 N=-(o.matrix_world.to_3x3().normalized()@eye.data.vertices[0].normal)
 print(i,'眼',*[round(x,4)for x in t],'法',*[round(x,3)for x in N],'表情',*[round(x.value,2)for x in face.data.shape_keys.key_blocks[1:5]],'灯',*[round(x,3)for x in lamp.matrix_world.translation])
print('可见',[o.name for o in s.objects if o.visible_camera and o.type=='MESH' and not o.hide_render and '花娘'not in o.name][:10])
print('眼神',[(k.name,k.value) for k in o.data.shape_keys.key_blocks])
print('相机',s.camera.name,s.camera.parent)
