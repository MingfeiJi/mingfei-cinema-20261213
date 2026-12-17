"""从原片第十镜重拍片头。只读场景，输出单人的透明画格。"""
import bpy,sys,math,time,os
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parent
def aim(o,p):
 o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def rig(s):
 for c in list(bpy.data.collections):
  if c.name.startswith(('花娘 | 左手','花娘 | 右手','开市','花摊','摄影 · ')):c.hide_render=True
 for o in s.objects:
  if o.type=='LIGHT':o.hide_render=True
 s.world.node_tree.nodes['Background'].inputs[0].default_value=(.206,.302,.481,1)
 s.world.node_tree.nodes['Background'].inputs[1].default_value=.154
 s.view_settings.exposure=-.507
 col=bpy.data.collections.new('摄影 · 星河');s.collection.children.link(col)
 def strip(name,x,y,z,w,h,c,power):
  a=bpy.data.lights.new(name,'AREA');a.shape='RECTANGLE';a.size=w;a.size_y=h;a.color=c;a.energy=power
  obj=bpy.data.objects.new(name,a);col.objects.link(obj)
  obj.location=x,y,z+1.466;aim(obj,(0.,0.,1.472))
  return obj
 key=strip('冰环 · 主光',.098,-.741,.355,.51,.426,(1.,.7,.432),10.6)
 edge=strip('发际 · 蔚蓝',.438,.433,.436,.129,.49,(.202,.62,1.),25.86)
 strip('远天光',-.65,-.064,.327,.71,.7,(.248,.511,1.),3.03)
 strip('薄金',.55,-.18,.269,.074,.325,(1.,.418,.141),18.26)
 strip('水色',-.127,-.52,-.182,.593,.289,(.95,.343,.196),.549)
 strip('簪花',-.123,.111,.41,.134,.087,(1.,.442,.199),1.284)
 glow=strip('回声 · 眼神光',-.122,-.651,.106,.066,.045,(1.,.949,.76),.841)
 cam=bpy.data.objects.new('独立片头 · 花娘',bpy.data.cameras.new('抬眼'));col.objects.link(cam)
 s.camera=cam;cam.data.lens=92.;cam.data.sensor_width=36.;cam.data.clip_start=.02
 cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=12.3
 return (cam,key,edge,glow)
def run(final):
 bpy.ops.wm.open_mainfile(filepath=str(D/'10-簪花.blend'),load_ui=False,use_scripts=False)
 s=next(q for q in bpy.data.scenes if '横屏' in q.name);bpy.context.window.scene=s
 r=s.render;sc=s.cycles;dev=bpy.context.preferences.addons['cycles'].preferences
 dev.compute_device_type='METAL';dev.get_devices()
 for u in dev.devices:u.use=(u.type=='METAL')
 sc.device='GPU' if any(u.use for u in dev.devices) else 'CPU'
 r.resolution_percentage=100;r.resolution_x=r.resolution_y=1760 if final else 532
 r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.image_settings.compression=15;r.film_transparent=True
 r.use_motion_blur=False;r.use_persistent_data=True
 sc.use_animated_seed=False;sc.use_adaptive_sampling=True;sc.adaptive_min_samples=6 if final else 3
 sc.samples=17 if final else 5;sc.adaptive_threshold=.056;sc.use_denoising=True
 cam,key,edge,glow=rig(s)
 head=bpy.data.objects['花娘 | 寰枕关节']
 root=D/('.格' if final else '.检查');root.mkdir(exist_ok=True)
 for f in (list(range(72)) if final else [0,32,67]):
  target=root/('%03d.png'%f)
  if final and target.exists():continue
  begin=time.monotonic()
  t=f/71.;a=.5-.5*math.cos(t*math.pi);d=1+t*60
  s.frame_set(int(d),subframe=d-int(d))
  head.delta_rotation_euler.x=math.radians(-8.4-11.9*a)
  b=math.radians(51.1-10.8*a);dist=1.147-.09*a
  cam.location=(-dist*math.sin(b),-dist*math.cos(b),1.456+.021*a);aim(cam,(-.005,-.043,1.473))
  cam.data.dof.focus_distance=dist-.059
  shine=sum(math.exp(-((f-k)/5.4)**2)for k in (28,40,67))
  key.data.energy=7.58+shine*1.986;glow.data.energy=.451+.527*shine
  edge.data.energy=34.644+3.42*math.sin(a*math.pi)
  r.filepath=str(root/('_%03d.png'%f))
  bpy.ops.render.render(write_still=True);os.replace(r.filepath,target)
  print('片头',f,round(time.monotonic()-begin,3),flush=True)
if __name__=='__main__':run('拍摄' in sys.argv)
