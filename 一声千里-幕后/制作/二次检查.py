import bpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
z=next(root.glob('03-花过虹桥*'))
for name in ['花娘-转身赠花','花娘-金线开妆']:
 bpy.ops.wm.open_mainfile(filepath=str(z/'Blender'/(name+'.blend')),load_ui=False,use_scripts=False)
 s=bpy.context.scene
 print('取景',s.name,s.camera.name,len(s.objects),s.frame_start,s.frame_end,r:=s.render.resolution_x,s.render.resolution_y,s.cycles.samples)
 for f in [1,(s.frame_end-1)//2,s.frame_end]:
  s.frame_set(f);print('相机',s.camera.data.type,s.camera.data.lens,list(s.camera.location),s.camera.data.dof.use_dof)
 if not '开妆' in name:continue
 for p in s.objects:
  if p.type=='MESH' and not p.hide_render:
   print('对象',p.name,len(p.data.vertices),len(p.data.polygons),[(m.type,getattr(m,'render_levels',0)) for m in p.modifiers],len(p.data.uv_layers),[m.name for m in p.data.materials if m][:2])
