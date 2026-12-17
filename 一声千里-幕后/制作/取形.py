"""三视图与白瓷模型的三维镜头。后半段相机运动到与金线开妆第一格完全一致的位置。
取出近眼、鼻底与下巴三处真实建模点，导出每一帧中的二维投影，供讲解片引线跟随。
"""
from pathlib import Path
import sys,os,bpy,math,time,json,numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
M=Path(__file__).resolve().parent.parent
A=Path(os.getenv('STAGE',M.parent/'03-花过虹桥-人物建模与音乐制作'))
def smooth(u):
 u=min(1,max(0,u));return u*u*u*(10+u*(6*u-15))
def shot(preview):
 bpy.ops.wm.open_mainfile(filepath=str(A/'Blender/花娘-金线开妆.blend'),load_ui=False,use_scripts=False)
 s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update()
 s.name='花娘 · 取形';s.frame_start=1;s.frame_end=114
 for a in list(s.timeline_markers):s.timeline_markers.remove(a)
 for f,label in [(1,'正面'),(41,'斜侧'),(86,'正侧'),(114,'接金线开妆')]:
  s.timeline_markers.new(label,frame=f)
 for thing in [*bpy.data.objects,*bpy.data.cameras,*bpy.data.shape_keys]:
  if thing.animation_data:thing.animation_data_clear()
 root=bpy.data.objects['花娘 | 站位'];head=bpy.data.objects['花娘 · 面部连续曲面']
 cam=s.camera;d=cam.data
 dest=(cam.location.copy(),cam.rotation_euler.copy(),d.dof.focus_distance,root.rotation_euler.z,d.dof.aperture_fstop)
 s['镜头说明']='先看三种角度下的眼高、鼻底、下颌，接到金线开妆第一格。'
 assert abs(dest[3]-math.radians(91))<.002
 r=s.render;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=42 if preview else 100;r.fps=24
 r.image_settings.file_format='PNG';r.image_settings.compression=29
 # 素胎时载入恒定瓷料。镜头后半段不需要材质分界线穿过瞳孔。
 for mat in bpy.data.materials:
  if not mat.name.startswith('眼 · 虹膜放射') or not mat.node_tree:continue
  tree=mat.node_tree
  clay=next(v for v in tree.nodes if v.label=='素胎')
  out=next(v for v in tree.nodes if v.type=='OUTPUT_MATERIAL')
  tree.links.new(clay.outputs[0],out.inputs['Surface'])
  print('素瓷',mat.name,flush=True)
 r.use_persistent_data=False;r.filepath='//取形/镜头-'
 r.use_motion_blur=not preview;r.motion_blur_shutter=.33
 cy=s.cycles;cy.samples=5 if preview else int(os.getenv('SAMPLES','17'))
 cy.use_adaptive_sampling=True;cy.adaptive_min_samples=3 if preview else 8;cy.adaptive_threshold=.048;cy.use_animated_seed=False;cy.use_denoising=True
 cy.max_bounces=3
 if os.getenv('DEVICE','metal')=='cpu':cy.device='CPU'
 else:
  try:
   cfg=bpy.context.preferences.addons['cycles'].preferences
   cfg.compute_device_type='METAL';cfg.get_devices()
   for item in cfg.devices:item.use=(item.type=='METAL')
   cy.device='GPU' if any(it.use for it in cfg.devices) else 'CPU'
  except Exception:cy.device='CPU'
 for f in range(1,115):
  u=(f-1)/113
  rot=math.radians(36)*smooth((f-10)/35)+(dest[3]-math.radians(36))*smooth((f-49)/38)
  root.rotation_euler.z=rot;root.keyframe_insert('rotation_euler',frame=f)
  w=smooth((f-85)/29)
  st=Vector((-.001+.004*math.sin(rot),-1.169+.074*u,1.550-.033*u))
  target=Vector((-.008+.021*math.sin(rot),0.,1.503+.019*u))
  cam.location=st.lerp(dest[0],w)
  orient=(target-st).to_track_quat('-Z','Y')
  cam.rotation_euler=orient.slerp(dest[1].to_quaternion(),w).to_euler('XYZ')
  cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
  d.dof.focus_distance=((target-st).length-.098+.049*math.sin(rot))*(1-w)+dest[2]*w
  d.dof.aperture_fstop=16+(dest[4]-16)*w
  d.dof.keyframe_insert('focus_distance',frame=f);d.dof.keyframe_insert('aperture_fstop',frame=f)
 # 窗光从右上方擦过颧骨。接下一镜时回到原布光。
 main=bpy.data.objects['北窗'];fill=bpy.data.objects['丝绢反光']
 rim=bpy.data.objects['青瓷边']
 seeds=[main.location.copy(),main.rotation_euler.copy(),main.data.energy,main.data.size,main.data.size_y,fill.data.energy,rim.data.energy]
 for f in range(1,115):
  phase=f/114.;blend=smooth((f-80)/34.)
  loc=Vector((.819-.372*phase,-.43-.286*phase,1.92+.259*phase))
  destq=(Vector((.0,-.043,1.479))-loc).to_track_quat('-Z','Y')
  main.location=loc.lerp(seeds[0],blend)
  main.rotation_euler=destq.slerp(seeds[1].to_quaternion(),blend).to_euler('XYZ')
  main.keyframe_insert('location',frame=f);main.keyframe_insert('rotation_euler',frame=f)
  for light,field,a,b in [(main,'energy',18.92,seeds[2]),(main,'size',.315,seeds[3]),(main,'size_y',.721,seeds[4]),(fill,'energy',1.57,seeds[5]),(rim,'energy',20.1,seeds[6])]:
   setattr(light.data,field,a*(1-blend)+b*blend);light.data.keyframe_insert(field,frame=f)
 iris=next(o for o in s.objects if '右眼 · 虹膜与瞳孔' in o.name)
 eye=sum([Vector(v) for v in iris.bound_box],Vector())/8
 def nearcenter(h):
  query=.048+(319-h)*.000524
  return min((x.co for x in head.data.vertices if x.co.y<-.073 and abs(x.co.x)<.0015),key=lambda v:abs(v.z-query)+.23*abs(v.x)).copy()
 nose=nearcenter(411);chin=nearcenter(527)
 print('局部点',list(eye),list(nose),list(chin),cy.device,flush=True)
 def proj(ob,xyz):
  x,y,z=world_to_camera_view(s,cam,ob.matrix_world@xyz)
  return [round(x*1080,3),round((1-y)*1920,3)]
 points=[]
 for f in range(1,115):
  s.frame_set(f);bpy.context.view_layer.update()
  points.append([proj(iris,eye),proj(head,nose),proj(head,chin)])
  if f in [1,42,87,114]:print('核对',f,points[-1],flush=True)
 q=M/'检片'/'试点.json' if preview else M/'制作'/'取形坐标.json'
 q.parent.mkdir(parents=True,exist_ok=True)
 q.write_text(json.dumps(points,ensure_ascii=False,indent=0))
 s.frame_set(41)
 return s
def draw():
 preview='看样'in sys.argv
 s=shot(preview)
 where=M/os.getenv('CLAY_SAFE','')
 if not preview and not(where/'取形.blend').exists():
  bpy.ops.wm.save_as_mainfile(filepath=str(where/'取形.blend'),compress=True,relative_remap=False)
 if '建场'in sys.argv:return
 home=where/('检片/取形' if preview else '取形');home.mkdir(parents=True,exist_ok=True)
 seq=[1,42,69,87,95,107,114] if preview else range(1,115)
 if os.getenv('PICK'):seq=[int(t)for t in os.getenv('PICK').split(',')]
 for f in seq:
  out=home/('%04d.png'%f)
  if out.is_file() and not preview:continue
  st=time.monotonic()
  temp=out.with_name('_'+out.name)
  s.frame_set(f);s.render.filepath=str(temp)
  bpy.ops.render.render(write_still=True)
  assert temp.stat().st_size>8000
  temp.replace(out)
  print('取形',f,round(time.monotonic()-st,2),flush=True)
if __name__=='__main__':draw()
