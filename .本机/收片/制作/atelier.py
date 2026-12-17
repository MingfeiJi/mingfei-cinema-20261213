from pathlib import Path
import os,sys,math,bpy,time,random
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from countenance import Person
from loom import *
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
sc=scene.cycles
sc.samples=int(os.getenv('SAMPLES','6'))
sc.use_denoising=True;sc.max_bounces=4;sc.glossy_bounces=2;sc.transparent_max_bounces=8;sc.diffuse_bounces=2
sc.use_adaptive_sampling=True;scene.render.use_persistent_data=True
if os.getenv('GPU','0')=='1':
 dev=bpy.context.preferences.addons['cycles'].preferences
 dev.compute_device_type='METAL';dev.get_devices()
 for u in dev.devices:u.use=(u.type=='METAL')
 if any(u.use for u in dev.devices):sc.device='GPU'
scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.render.resolution_x=int(os.getenv('W',900));scene.render.resolution_y=int(os.getenv('H',900))
scene.render.fps=24
scene.world=bpy.data.worlds.new('绢灰')
scene.world.use_nodes=True
t=scene.world.node_tree;bg=t.nodes.get('Background')
bg.inputs[0].default_value=(.68,.75,.86,1.)
bg.inputs[1].default_value=.46
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-.47
cid=int(os.getenv('ROLE','0'));person=Person(cid,fine=os.getenv('FINE','1')=='1')
person.build()
from coiffe import hair
hair(person)
from petals import gems
gems(person)
from silk import Tailor
outfit=Tailor(person)
if os.getenv("DRESS","1")!="0":outfit.dress()
if os.getenv("DRESS","1")=="1":
 from sleeves import arms
 arms(outfit,os.getenv("FLOWER","1")=="1")



for ob in bpy.data.objects:
 if ob.type=='MESH' and ob.data.shape_keys:
  for label,env in [('含笑','SMILE'),('眨眼','BLINK'),('呼吸','SIGH'),('垂眸','LOWER'),('看向左侧','LEFT'),('看向右侧','RIGHT'),('仰望','UP')]:
   k=ob.data.shape_keys.key_blocks.get(label)
   if k:k.value=float(os.getenv(env,'0.'))
if os.getenv("CLAY"):
 clay=mat('石膏',0xddd4c6,.62,.24)
 for ob in bpy.data.objects:
  if ob.type=='MESH':ob.data.materials[0]=clay
studio=coll('摄影棚')
def at(o,p):
 o.rotation_euler=(V(p)-o.location).to_track_quat('-Z','Y').to_euler()
def lum(name,loc,look,r,watts,col):
 light=bpy.data.lights.new(name,'AREA');light.energy=watts;light.shape='DISK';light.size=r;light.color=col
 obj=bpy.data.objects.new(name,light);studio.objects.link(obj);obj.location=loc;at(obj,look);return obj
level=person.eyeLevel
at0=(0,0,level)
lum('主光 · 宣纸',(-.65,-.92,level+.66),at0,1.,29.,(1.,.84,.729))
lum('反光板',(.83,-.68,level+.08),at0,1.5,10.,(.774,.858,1.))
lum('发丝光',(.39,.18,level+.56),at0,.47,17.,(1.,.76,.52))
lum('眼神光',(-.10,-.64,level+.155),at0,.126,.70,(.96,1.,1.))
camD=bpy.data.cameras.new('肖像 | 110mm');camera=bpy.data.objects.new('定妆机位',camD);studio.objects.link(camera)
camD.type='ORTHO';camD.ortho_scale=float(os.getenv('SCALE','.384'))
scene.camera=camera
mesh=bpy.data.meshes.new('背景')
mesh.from_pydata([(-2,0,-2),(2,0,-2),(2,0,2),(-2,0,2)],[],[(0,1,2,3)])
paper=bpy.data.objects.new('天幕',mesh);studio.objects.link(paper);paper.location=(0,.83,level)
paper.data.materials.append(mat('远山灰',0x978677,.98,.0))
paper.visible_shadow=False
def shoot(angle):
 camera.location=(float(os.getenv("SIDE","0.")),-1.36,level+float(os.getenv('OFFSET','-.024')))
 at(camera,(camera.location.x,0,camera.location.z))
 person.root.rotation_euler.z=radians(angle)
 scene.render.filepath=str(H/'测试'/(os.getenv('STEM','v')+str(angle)+'.png'))
 bpy.ops.render.render(write_still=True)


print('Built',len(bpy.data.objects),'meshes',sum(len(o.polygons) for o in bpy.data.meshes),'GPU',sc.device,flush=True)
for a in os.getenv('ANGLES','0,43,90').split(','):shoot(int(a))
