from pathlib import Path
import bpy,os,sys,json,math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
M=Path(__file__).resolve().parents[1]
s=bpy.context.scene
assert s.frame_start==73 and s.frame_end==144 and s.render.fps==24
assert s.render.resolution_percentage==100 and s.render.resolution_x==1080 and s.render.resolution_y==1920
def packed(image):return image.packed_file is not None and image.packed_file.size>0
deps=[i for i in bpy.data.images if i.source in ('FILE','TILED','MOVIE','SEQUENCE')and i.filepath and not packed(i)]
assert not len(deps) and not len(bpy.data.libraries),[i.name for i in deps]
head=bpy.data.objects['花娘 · 面部连续曲面'];keys=head.data.shape_keys.key_blocks
assert bpy.data.objects['花娘 · 唇内 · 口腔'].get('颏侧收口')
lens=s.camera.data
assert lens.dof.use_dof and s.render.use_motion_blur
mat=head.data.materials[0];curve=next(n for n in mat.node_tree.nodes if n.label=='在鼻梁上掠过')
irises=[z for z in s.objects if '虹膜与瞳孔'in z.name]
def center(o):return o.matrix_world@(sum([Vector(p)for p in o.bound_box],Vector((0.,0.,0.)))/8.)
def xy(v):
 p=world_to_camera_view(s,s.camera,v)
 return [round(1080*p.x,2),round(1920*(1-p.y),2)]
rows=[]
for j in range(73,145):
 s.frame_set(j);bpy.context.view_layer.update()
 xx=sorted(xy(center(q))for q in irises)
 assert len(xx)==2 and all(50<a<1020 and 240<b<1250 for a,b in xx)
 rows.append([j,round(keys['眨眼'].value,4),round(curve.outputs[0].default_value,6),xx])
assert min(q[1] for q in rows)<.16 and max(q[1]for q in rows)>.85
assert all(b[2]>=a[2] for a,b in zip(rows,rows[1:]))
p=[x for x in s.objects if x.name.startswith('飘瓣 · ')]
assert len(p)==45
stamp={'场景':'花雨.blend','独立画格':len(rows),'尺寸':[1080,1920],'焦距毫米':float(lens.lens),'飘瓣':len(p),'人脸基础顶点数':len(head.data.vertices),'外部贴图数':0,'脸部横切位置单位':'米','双眼位置':'图像左上角为原点，单位为像素','字段':['帧号','眨眼','金线位置','两眼投影'],'实测':rows}
(M/'检片/花雨复开.json').write_text(json.dumps(stamp,ensure_ascii=False,indent=1))
print('封面场景已核',len(rows),rows[0],rows[-1],flush=True)
