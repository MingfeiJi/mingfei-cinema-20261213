"""摄影机、物理光源、焦点与出片设置。"""
from loom import *
import random
from countenance import Person
from coiffe import hair
from petals import gems,blossom,leaf
from silk import Tailor
from sleeves import arms
def globalsc():
 return bpy.context.scene
def use_gpu(scene,enable=True):
 if enable:
  try:
   dev=bpy.context.preferences.addons['cycles'].preferences
   dev.compute_device_type='METAL';dev.get_devices()
   for u in dev.devices:u.use=(u.type=='METAL')
   if any(u.use for u in dev.devices):
    scene.cycles.device='GPU';return True
  except Exception as exc:print('METAL initialization',str(exc),flush=True)
 scene.cycles.device='CPU';return False
def setup(name='花过虹桥',samples=10,res=(1920,1080),fps=24):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 scene=globalsc();scene.name=name;rd=scene.render
 rd.engine='CYCLES';sc=scene.cycles
 sc.samples=int(os.getenv('SAMPLES',samples));sc.use_denoising=True
 sc.max_bounces=3;sc.glossy_bounces=1;sc.transparent_max_bounces=7;sc.diffuse_bounces=1;sc.transmission_bounces=2
 sc.use_adaptive_sampling=True;sc.adaptive_threshold=.062;sc.adaptive_min_samples=3
 sc.caustics_reflective=False;sc.caustics_refractive=False;sc.sample_clamp_indirect=4.
 sc.preview_samples=12;sc.use_preview_denoising=True
 rd.use_persistent_data=False
 rd.image_settings.file_format='PNG';rd.image_settings.color_mode='RGB';rd.image_settings.color_depth='8';rd.image_settings.compression=8
 rd.resolution_percentage=100;rd.resolution_x=int(os.getenv('W',res[0]));rd.resolution_y=int(os.getenv('H',res[1]));rd.fps=fps
 rd.filepath='//成像/'+name+'-'
 if hasattr(rd,'use_motion_blur'):rd.use_motion_blur=False
 use_gpu(scene,os.getenv("GPU","0")=="1")
 scene.world=bpy.data.worlds.new('天光');scene.world.use_nodes=True
 scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=0
 bpy.context.preferences.filepaths.save_version=0
 return scene
def env(color,strength):
 bg=globalsc().world.node_tree.nodes['Background']
 bg.inputs[0].default_value=(*hexv(color),1.);bg.inputs[1].default_value=strength
def at(obj,target,roll=0):
 q=(V(target)-obj.location).to_track_quat('-Z','Y')
 if roll:q=q@Quaternion((0,0,1),radians(roll))
 obj.rotation_euler=q.to_euler('XYZ',obj.rotation_euler);return obj
def area(col,title,loc,target,size,energy,color,second=0.):
 src=bpy.data.lights.new(title,'AREA');src.energy=energy;src.size=size
 src.shape='DISK'
 if second>0:
  src.shape='RECTANGLE';src.size_y=second
 src.color=hexv(color)
 obj=bpy.data.objects.new(title,src);col.objects.link(obj);obj.location=loc;at(obj,target);return obj
def sun(col,title,loc,energy,color,angle):
 src=bpy.data.lights.new(title,'SUN');src.energy=energy;src.angle=radians(angle);src.color=hexv(color)
 obj=bpy.data.objects.new(title,src);col.objects.link(obj);obj.location=loc;at(obj,(0,0,0));return obj
def bulb(col,name,loc,color,strength,radius=.25):
 src=bpy.data.lights.new(name,'POINT');src.energy=strength;src.color=hexv(color);src.shadow_soft_size=radius
 obj=bpy.data.objects.new(name,src);obj.location=loc;col.objects.link(obj);return obj
def emissive(name,color,power=1.):
 if name in bpy.data.materials:return bpy.data.materials.get(name)
 m=mat(name,color,.55,.2)
 m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(*hexv(color),1)
 m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=power
 m.cycles.emission_sampling='NONE'
 return m
def camera(col,label='主摄影机'):
 c=bpy.data.cameras.new(label);o=bpy.data.objects.new(label,c);col.objects.link(o)
 globalsc().camera=o;c.clip_start=.016;c.clip_end=1800.;c.sensor_width=36.;c.sensor_fit='HORIZONTAL'
 c.dof.aperture_blades=9;c.dof.aperture_ratio=1.
 return o
def setcam(cam,where,target,lens,focus=None,fstop=0.,roll=0):
 cam.location=where;at(cam,target,roll)
 c=cam.data;c.lens=lens
 if fstop:
  c.dof.use_dof=True;c.dof.aperture_fstop=fstop
  f=target if focus is None else focus
  if type(f) in (int,float):fd=float(f)
  else:fd=(V(f)-V(where)).dot((V(target)-V(where)).normalized())
  c.dof.focus_distance=max(.04,fd)
 else:c.dof.use_dof=False
def kf(obj,key,fr):
 obj.keyframe_insert(data_path=key,frame=fr)
def camkey(cam,fr):
 for key in ('location','rotation_euler'):kf(cam,key,fr)
 kf(cam.data,'lens',fr)
 if cam.data.dof.use_dof:
  kf(cam.data.dof,'focus_distance',fr);kf(cam.data.dof,'aperture_fstop',fr)
def actor(idx=0,bouquet=True,loc=(0,0,0),fine=True,sing=False):
 p=Person(idx,loc,fine)
 p.performing=sing
 p.build();hair(p);gems(p)
 w=Tailor(p);w.dress();arms(w,bouquet)
 p.gown=w
 p.slots={}
 for o in bpy.data.objects:
  if o.type!='MESH' or not o.data.shape_keys:continue
  parent=o.parent
  while parent and parent!=p.root:parent=parent.parent
  if not parent:continue
  for v in o.data.shape_keys.key_blocks:
   if v.name!='原形':p.slots.setdefault(v.name,[]).append(v)
 return p
def eyeall(p,side=-1):
 M=(p.root.matrix_basis@p.rig.matrix_basis@p.head.matrix_basis)
 return M@V(p.co(side*60.,184.,319.))
def register(p,vals,fr=None):
 for k,w in vals.items():
  for block in p.slots.get(k,[]):
   block.value=clamp(w)
   if fr is not None:kf(block,'value',fr)
def pose(p,t,face=(0,0,0),gaze=(0,0),blink=0.,joy=.2,brow=.12,openmouth=0.,turn=0,bend=0,tilt=0,gesture=(0,0,0),support=(0,0,0),twist=0.,flair=0.,wind=.0,fr=None,style=0):
 yaw,pitch,roll=face;gx,gy=gaze
 p.head.rotation_euler=(radians(pitch),radians(roll),radians(yaw))
 p.rig.rotation_euler=(radians(bend),radians(tilt),radians(turn))
 p.rig.location.z=p.eyeLevel-.353+.00157*sin(2.*t+.41)
 expr={'眨眼':blink,'垂眸':-gy,'仰望':gy,'看向左侧':-gx,'看向右侧':gx,'含笑':joy,'抬眉':brow,'呼吸':.364+.288*sin(3.174*t),'启唇':openmouth,'风向右':wind,'风向左':-wind}
 register(p,expr,fr)
 for j,item in enumerate(p.pendants):
  item.rotation_euler=(radians(-pitch-3.7*sin(t*6.5+.48*j)-bend),radians(-roll+7.3*sin(4.374*t+.74*j)+3.*wind-tilt),radians(yaw*.17))
  if fr!=None:kf(item,'rotation_euler',fr)
 for sg,act in [(-1,gesture),(1,support)]:
  a=p.gown.arms[sg]
  a.pose(act,twist if sg<0 else -.034,flair if sg<0 else .041)
  if fr!=None:
   for obj in a.armobj:
    if obj.data.shape_keys:
     for key in list(obj.data.shape_keys.key_blocks)[1:]:kf(key,'value',fr)
   kf(a.wrist,'location',fr);kf(a.wrist,'rotation_quaternion',fr)
 if fr!=None:
  for ob in (p.head,p.rig):
   kf(ob,'rotation_euler',fr);kf(ob,'location',fr)
def palette(preset='琥珀',level=1.48):
 # 面部主光、银幕同侧暖反光与肩后轮廓光
 col=coll('摄影 · '+preset);c=(0,0,level)
 if preset=='茶烟':
  env(0xb6cadf,.411)
  area(col,'柔光',(-.74,-1.19,level+.69),c,1.3,33.,0xffe6cf)
  area(col,'银板',(.78,-.83,level+.22),c,1.38,12.,0xb6dbff)
  area(col,'分离光',(.413,.391,level+.41),c,.316,16.,0xffce92,.62)
  area(col,'眉眼光',(-.26,-.68,level+.097),c,.217,.69,0xe4f5ff)
 elif preset=='日暮':
  env(0x93b7d6,.37)
  area(col,'绢伞反光',(.69,-.91,level+.36),c,.92,19.,0xffdea8)
  area(col,'晴空',(-1.44,-.93,level+.66),c,1.38,9.,0x8bc8ff)
  area(col,'落日',(-.76,.49,level+.41),c,.41,39.,0xff9a48,.64)
  area(col,'眼中江面',(.16,-.78,level+.311),c,.167,1.12,0xffdab5)
  area(col,'红墙',(-1.13,.17,level-.43),c,1.11,8.,0xfa5130)
 elif preset=='月夜':
  env(0x6b87c7,.145)
  area(col,'近灯',(.73,-.46,level+.21),c,.596,21.,0xffae5e)
  area(col,'暮蓝',(-.53,-.96,level+.61),c,1.02,8.,0x7594de)
  area(col,'窗外灯火',(-.76,.78,level+.3),c,.47,52.,0xff7434)
  area(col,'抬眼',(.34,-.46,level+.14),c,.097,.52,0xffddb1)
  area(col,'背月',(.344,.647,level+.7),c,.32,8.,0x90c0ff)
 else:
  env(0x8dabc7,.28)
  area(col,'窗纱',(.69,-1.16,level+.49),c,.89,25.,0xffdbb7)
  area(col,'影调',(-1.2,-.37,level+.23),c,1.63,10.,0x9bc8ff)
  area(col,'晨光',(-.58,.402,level+.674),c,.338,34.,0xffb56e,.57)
  area(col,'河面光斑',(.07,-.88,level+.188),c,.169,1.,0xffe7c7)
 return col
def publish(path,scene=None):
 scene=scene or globalsc()
 scene.frame_set(1)
 for o in bpy.context.selected_objects:o.select_set(False)
 bpy.context.view_layer.objects.active=scene.camera
 for screen in bpy.data.screens:
  for a in screen.areas:
   if a.type=='VIEW_3D':
    a.spaces.active.region_3d.view_perspective='CAMERA'
    a.spaces.active.overlay.show_overlays=False
    a.spaces.active.shading.color_type='MATERIAL'
    a.spaces.active.shading.light='STUDIO'
    a.spaces.active.shading.show_cavity=True
 for img in bpy.data.images:
  if img.type=='IMAGE' and img.source=='FILE' and not img.packed_file:
   img.pack()
  if img.packed_file and img.filepath:
   img.filepath='//../设定/'+Path(img.filepath).name
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
 print('SAVE',str(path),flush=True)
def render(scene,fr,path):
 t=time.monotonic();scene.frame_set(fr);scene.render.filepath=str(path)
 bpy.ops.render.render(write_still=True)
 print('RENDER',fr,path,round(time.monotonic()-t,3),flush=True)
def inspect(scene,slug,frames=None):
 if os.getenv('SAVE'):publish(H/os.getenv('SAVE'),scene)
 if os.getenv('FRAMES')=='-':return
 if os.getenv('FRAMES'):frames=[int(a) for a in os.getenv('FRAMES').split(',')]
 if not frames:frames=[1]
 if os.getenv('PREVIEW'):
  scene.render.resolution_percentage=int(os.getenv('PREVIEW'))
  scene.cycles.samples=int(os.getenv('TEST_SPP','4'))
 for fr in frames:
  render(scene,fr,H/'测试'/(os.getenv('STEM',slug)+'%04d.png'%fr))
