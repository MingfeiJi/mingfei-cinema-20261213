"""《这一枝不卖》人物题签。沿用本包眨眼场景的四种表情，在额头与肩上的金丝之间接一场夜雨。
macOS 用 Blender 后台运行，-- 看样 渲染六个小样，-- 成片 在检片/入夜下生成 72 格。
"""
from pathlib import Path
import os,sys,bpy,math,random,time
from math import sin,cos,exp,pi,sqrt
from mathutils import Vector
M=Path(__file__).resolve().parents[1]
T=M/'检片';T.mkdir(exist_ok=True)
seed=random.Random(62025)
ran=seed.uniform
bpy.ops.wm.open_mainfile(filepath=str(M/'眨眼.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.name='花雨 · 这一枝不卖'
s.frame_start=73;s.frame_end=144;s.frame_set(73);s.use_preview_range=False
for mk in list(s.timeline_markers):s.timeline_markers.remove(mk)
for f,caption in [(73,'金线入眼'),(95,'合眼'),(115,'檐下回望'),(127,'花枝与素胎'),(140,'灯火照红妆')]:s.timeline_markers.new(caption,frame=f)
s['镜头']='眨眼以后，细金线沿颧骨滑到耳后。她捧花走出灯影。枝叶、睫毛、簪子与面部共用原角色。'
col=bpy.data.collections.new('花雨 · 空中与远处');s.collection.children.link(col)
def ease(t):
 t=max(0,min(1,t));return t*t*(3.-2.*t)
def obj(label,data):
 a=bpy.data.objects.new(label,data);col.objects.link(a);return a
def target(light,point):
 light.rotation_euler=(Vector(point)-light.location).to_track_quat('-Z','Y').to_euler()
def mat(name):
 m=bpy.data.materials.new(name);m.use_nodes=True
 return m,m.node_tree.nodes.get('Principled BSDF')
def ray(name,tint,brightness):
 m,bs=mat(name)
 n=m.node_tree.nodes;q=n.new('ShaderNodeEmission')
 q.inputs[0].default_value=(*tint,1.);q.inputs[1].default_value=brightness
 m.node_tree.links.new(q.outputs[0],n.get('Material Output').inputs[0]);n.remove(bs)
 return m
def mesh(label,p,f,materials):
 m=bpy.data.meshes.new(label);m.from_pydata(p,[],f)
 for v in materials:m.materials.append(v)
 m.update()
 return m
def center(o):
 return o.matrix_world@(sum([Vector(p)for p in o.bound_box],Vector((0.,0.,0.)))/8.)
root=bpy.data.objects['花娘 | 站位']
head=bpy.data.objects['花娘 · 面部连续曲面']
flower=next(o for o in s.objects if '手持 · 蔷薇' in o.name)
eyes=[o for o in s.objects if '虹膜与瞳孔'in o.name]
def mask():
 m=head.data.materials[0]
 n=m.node_tree.nodes;link=m.node_tree.links.new
 m.node_tree.animation_data_clear()
 def node(typ,x,y,label):
  q=n.new('ShaderNode'+typ);q.location=(x+5200,y-200);q.label=label
  return q
 def op(typ,a,b,x,y):
  o=node('Math',x,y,'');o.operation=typ
  for j,value in enumerate((a,b)):
   if isinstance(value,(int,float)):o.inputs[j].default_value=value
   else:link(value,o.inputs[j])
  return o.outputs[0]
 def remap(sock,a,b,x,y):
  t=node('MapRange',x,y,'细金界');link(sock,t.inputs[0]);t.interpolation_type='SMOOTHSTEP'
  t.inputs[1].default_value=a;t.inputs[2].default_value=b
  return t.outputs[0]
 xyz=node('TexCoord',0,0,'沿面部的局部坐标')
 xyz.object=head
 sep=node('SeparateXYZ',230,0,'');link(xyz.outputs['Object'],sep.inputs[0])
 fun=node('Value',715,-460,'在鼻梁上掠过')
 for i,v in [(73,-.088),(85,-.072),(96,-.040),(105,-.018),(112,-.005),(119,.008),(124,.019),(131,.050),(140,.085),(144,.12)]:
  fun.outputs[0].default_value=v;fun.outputs[0].keyframe_insert('default_value',frame=i)
 zz=op('SUBTRACT',sep.outputs[2],.049,474,0)
 a=op('ADD',sep.outputs[0],op('MULTIPLY',zz,.179,658,45),826,-22)
 b=op('SINE',op('MULTIPLY',zz,62.,690,260),0.,876,227)
 c=op('ADD',a,op('MULTIPLY',b,.0051,1080,233),1240,0)
 u=op('SUBTRACT',c,fun.outputs[0],1458,0)
 y=remap(u,-.005,.005,1688,30)
 line=op('ABSOLUTE',u,0,1591,-257)
 lig=remap(line,.0010,.00006,1826,-365)
 bound=node('Emission',2062,-223,'箔边');bound.inputs[0].default_value=(1.,.52,.098,1.)
 bound.inputs[1].default_value=2.42
 original=n.get('Mix Shader.003');link(y,original.inputs[0])
 duo=node('MixShader',2299,-174,'绢金交界')
 link(lig,duo.inputs[0]);link(original.outputs[0],duo.inputs[1]);link(bound.outputs[0],duo.inputs[2])
 output=next(x for x in n if x.type=='OUTPUT_MATERIAL'and x.is_active_output)
 link(duo.outputs[0],output.inputs['Surface'])
 n.get('Principled BSDF.002').inputs['Base Color'].default_value=(.004,.026,.037,1)
mask()
def grade():
 wall=bpy.data.objects['青金底']
 m=ray('绛青渐层',(.013,.027,.035),1.)
 n=m.node_tree.nodes;l=m.node_tree.links.new
 g=n.new('ShaderNodeTexCoord')
 math1=n.new('ShaderNodeSeparateXYZ');l(g.outputs['Generated'],math1.inputs[0])
 t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=12.;t.inputs['Detail'].default_value=2.
 l(g.outputs['Generated'],t.inputs[0])
 ramp=n.new('ShaderNodeValToRGB')
 ramp.color_ramp.elements[0].position=.11;ramp.color_ramp.elements[1].position=.87
 ramp.color_ramp.elements[0].color=(.002,.005,.008,1)
 ramp.color_ramp.elements[1].color=(.039,.123,.135,1)
 l(t.outputs[0],ramp.inputs[0]);l(ramp.outputs[0],next(x for x in n if x.type=='EMISSION').inputs[0])
 wall.data.materials.clear();wall.data.materials.append(m)
 world=s.world
 if world.use_nodes:
  for f in world.node_tree.nodes:
   if f.type=='BACKGROUND':f.inputs[1].default_value*=.34
 for name,energy,rgb in [('北窗',27.4,(1,.797,.619)),('丝绢反光',3.11,(.331,.587,.98)),('衣领反光',1.4,(1.,.42,.155)),('金边',42.,(1.,.402,.111)),('青瓷边',31.,(.213,.649,1.)),('瞳光',.59,(1.,.954,.807))]:
  light=bpy.data.objects[name]
  light.animation_data_clear();light.data.animation_data_clear()
  light.data.energy=energy;light.data.color=rgb
 lantern=bpy.data.objects['金边'];lantern.location=(.423,.29,1.851);target(lantern,(0.,0.,1.49))
 lantern.data.size=.32
 if hasattr(lantern.data,'size_y'):lantern.data.size_y=.56
 key=bpy.data.objects['北窗']
 key.location=(-.43,-.562,1.882);target(key,(0.,-.08,1.474));key.data.size=.432
 key.data.energy=13.5
 for t,e in [(73,9.5),(98,12.1),(122,13.6),(144,14.3)]:
  key.data.energy=e;key.data.keyframe_insert('energy',frame=t)
grade()
def dust():
 # 多层灯火。小光源离焦后自然散成亮斑。
 light=[ray('灯芯 · '+str(j),rgb,lum)for j,(rgb,lum)in enumerate([((1.,.266,.044),2.8),((1.,.58,.206),6.),((.122,.741,1.),3.3),((.095,.379,.565),.63),((1.,.629,.229),2.6),((1.,.13,.043),1.64)])]
 p=[];f=[];idx=[]
 def circle(x,y,z,r,j,a=1.,sides=16):
  k=len(p)
  for q in range(sides):
   p.append((x+r*cos(2*pi*q/sides),y,z+r*a*sin(2*pi*q/sides)))
  f.append(tuple(range(k,k+sides)));idx.append(j)
 for j in range(49):
  x=ran(-.41,.41);z=ran(1.05,1.881)
  if abs(x)<.157 and z>1.47:continue
  color=seed.choice([0,1,1,4,0,5]if x>0 else [2,3,3,4,3,3])
  circle(x,ran(.348,.93),z,ran(.002,.022),color,ran(.95,1.18))
 for k in range(410):
  x=ran(-.47,.47);z=ran(.97,1.933)
  if (x/.147)**2+((z-1.478)/.226)**2<.94:continue
  y=ran(.049,.84)
  t=ran(0,2*pi)
  circle(x,y,z,.00018+.0021*seed.random()**2,seed.choice([1,4,3]if x<0 else [1,1,4,0]),1,6)
 ob=obj('檐下远灯',mesh('远景星灯',p,f,light));ob.visible_shadow=False
 for pol,j in zip(ob.data.polygons,idx):pol.material_index=j
dust()
def ornaments():
 cloth=[]
 for i,c in enumerate([(.454,.027,.022),(.791,.106,.092),(.777,.257,.174),(.817,.484,.274)]):
  m,bs=mat('木芙蓉 · '+str(i))
  bs.inputs['Base Color'].default_value=(*c,1.)
  bs.inputs['Roughness'].default_value=.437;bs.inputs['Sheen Weight'].default_value=.236
  bs.inputs['Subsurface Weight'].default_value=.062;bs.inputs['Subsurface Scale'].default_value=.00141
  cloth.append(m)
 bank=[]
 for kind in range(4):
  p=[];f=[]
  for j in range(23):
   v=j/22.;w=(sin(pi*v**1.32)**.585*.717+.025)*(.82+.055*kind)
   for i in range(17):
    u=i/8.-1
    x=u*w+.104*sin(2.8*v+kind)
    z=(v-.5)*1.96+.086*cos(7.3*u+kind)*v**6
    y=-.32*u*u*w+.12*sin(4*v)*u+.173*sin(pi*v)+.12*(kind-1.3)*v*u+.036*sin(18*u+v*3)*v**3
    p.append((x,y,z))
    if i*j:
     k=len(p)-1;f.append((k-18,k-17,k,k-1))
  mm=mesh('花瓣细褶 · '+str(kind+1),p,f,[cloth[kind]])
  for f in mm.polygons:f.use_smooth=True
  bank.append(mm)
 specs=[(-.132,-.284,1.914,.0156,.138),(.163,-.176,1.784,.014,.198),(-.147,-.421,1.527,.021,.205),(.092,-.435,1.735,.019,.246),(.15,.012,1.953,.016,.162),(-.146,-.161,1.821,.012,.168),(.124,-.194,2.104,.012,.201),(-.251,-.417,1.863,.024,.224)]
 for j in range(37):
  side=1 if j%2==0 else -1
  specs.append((side*ran(.092,.274),ran(.104,.75),ran(1.25,2.19),ran(.004,.016),ran(.09,.222)))
 for j,(x,y,z,r,fall)in enumerate(specs):
  ob=obj('飘瓣 · %02d'%j,bank[seed.randrange(4)])
  ob.scale=(r,)*3
  phase=ran(-pi,pi);freq=ran(3.58,5.1)
  for frame in list(range(72,148,4)):
   t=(frame-73.)/24
   xx=x+.024*sin(t*freq+phase)+.023*sin(2.3*t+phase)
   yy=y+.024*cos(t*4.+phase)
   zz=z-fall*t+.009*cos(t*5.3+phase)
   if j in [0,1,3,5,6] and 1.388<zz<1.555:xx=math.copysign(max(abs(xx),.097),xx)
   ob.location=(xx,yy,zz)
   ob.rotation_euler=(1.14*sin(t*3.27+phase)+.27,.65*cos(t*3.71+phase)+1.4*t,phase+.94*t+.69*sin(t*freq))
   ob.keyframe_insert(data_path='rotation_euler',frame=frame);ob.keyframe_insert(data_path='location',frame=frame)
ornaments()
def portrait():
 # 重新定焦到镜头。视线先在手里的花上，合眼后回到观众。
 for globe in [*eyes,bpy.data.objects['花娘 · 角膜 · 眼神光']]:
  keys=globe.data.shape_keys
  assert keys
  keys.animation_data_clear()
  factor=.915 if '右眼' in globe.name else (1.026 if '左眼' in globe.name else .97)
  for f,d,dy in [(73,.053,.552),(83,.186,.65),(91,.262,.707),(97,.412,.49),(101,.565,.204),(105,.72,.03),(109,.749,.006),(118,.842,.002),(120,.959,0.),(129,.925,.018),(138,.853,.015),(144,.855,.014)]:
   for name,amt in [('看向左侧',d*factor),('看向右侧',0.),('垂眸',dy),('仰望',0.)]:
    k=keys.key_blocks[name];k.value=amt;k.keyframe_insert('value',frame=f)
portrait()
def camera():
 cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();d=cam.data
 root.animation_data_clear()
 d.lens=89.;d.sensor_fit='HORIZONTAL';d.sensor_width=36.
 d.dof.use_dof=True;d.dof.aperture_fstop=13.6;d.dof.aperture_blades=9
 for f in range(73,145):
  t=(f-73)/71
  h=ease((t-.028)/.872)
  root.rotation_euler.z=.481-.448*h
  root.keyframe_insert('rotation_euler',frame=f)
  s.frame_set(f);bpy.context.view_layer.update()
  pt=(center(eyes[0])+center(eyes[1]))*.5
  pivot=pt+Vector((-.0063-.013*h,.015,-.059-.014*h))
  span=.255+.064*ease(t)
  st=pivot+Vector((-.024+.068*h,-span*d.lens/36.,.035+.017*h))
  cam.location=st
  target(cam,pivot)
  di=sorted(((center(v)-st).length for v in eyes))
  d.dof.focus_distance=.48*di[0]+.52*di[1]
  cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f);d.dof.keyframe_insert('focus_distance',frame=f)
  if f in (73,98,126,143):print('取景',f,[round(x,3)for x in pt],[round(x,3)for x in center(flower)],flush=True)
camera()
preview='看样'in sys.argv
r=s.render;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=int(os.getenv('SCALE','42' if preview else '100'))
r.fps=24;r.fps_base=1.;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=26
r.use_motion_blur=not preview;r.motion_blur_shutter=.263
r.filepath='//入夜/花雨-';r.use_persistent_data=True
cy=s.cycles;cy.samples=int(os.getenv('SAMPLES','5' if preview else '26'));cy.use_adaptive_sampling=True;cy.adaptive_threshold=.036
cy.adaptive_min_samples=min(cy.samples,3 if preview else 12);cy.max_bounces=4 if not preview else 2;cy.use_animated_seed=False;cy.use_denoising=True
cy.device='CPU'
if os.getenv('DEVICE','metal')=='metal':
 try:
  cfg=bpy.context.preferences.addons['cycles'].preferences
  cfg.compute_device_type='METAL';cfg.get_devices()
  for d in cfg.devices:d.use=d.type=='METAL'
  cy.device='GPU' if any(d.use for d in cfg.devices) else 'CPU'
 except Exception:pass
bpy.context.preferences.filepaths.save_version=0
s.frame_set(122)
folder=M/'封面';folder.mkdir(exist_ok=True)
dest=folder/'花雨.blend'
if not preview and not dest.is_file():bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
out=T/('花样' if preview else '入夜');out.mkdir(exist_ok=True)
seq=[73,90,101,115,123,139]if preview else list(range(73,145))
if os.getenv('PICK'):seq=[int(u)for u in os.getenv('PICK').split(',')]
if '建场' in sys.argv:seq=[]
for f in seq:
 s.frame_set(f)
 temp=out/('_%04d.png'%f);fin=out/('%04d.png'%f)
 if not preview and fin.is_file():continue
 r.filepath=str(temp);t0=time.monotonic()
 bpy.ops.render.render(write_still=True)
 assert temp.is_file() and temp.stat().st_size>21000
 temp.replace(fin)
 print('花雨',f,round(time.monotonic()-t0,2),flush=True)
