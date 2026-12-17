"""《一眼汴京》之花娘与桥景。用本包的「封面/瞳里.blend」制作前推与入瞳，共 146 帧。
宏观灯景在眼前布置。倒影里的主灯，只见于角膜的镜面反射。摄影机以反射角为导轨，沿灯芯靠近眼睛。
在这里键入 Blender --background --factory-startup -t 4 --python-exit-code 1 --python 制作/穿桥.py -- 看样
把「看样」改成「建场」写入未占用的场景文件。「成片」保存场景和图像序列。可用环境变量 PICK=1,39,108,146 抽拍。
"""
import bpy,os,sys,time,json,math,random
import numpy as np
from pathlib import Path
from mathutils import Vector,Quaternion
from math import sin,cos,pi,exp,sqrt
M=Path(__file__).resolve().parents[1]
B=M/'封面';D=M/'一眼汴京';D.mkdir(exist_ok=True)
T=M/'检片'/'瞳里';T.mkdir(exist_ok=True,parents=True)
args=sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else[]
preview='看样' in args
bpy.ops.wm.open_mainfile(filepath=str(B/'瞳里.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.name='一眼汴京 · 从倒影到灯市'
s.frame_start=1;s.frame_end=146
C=s.camera;C.data.clip_start=.00012
eye=bpy.data.objects['花娘 · 瞳中虹桥']
other=bpy.data.objects['花娘 · 右眼 · 虹膜与瞳孔']
old=bpy.data.objects['花娘 · 左眼 · 虹膜与瞳孔']
lamp=bpy.data.objects['花火 02']
def step(t):
 t=max(0.,min(1.,t));return t*t*(3.-2.*t)
def fade(t,a,b):return step((t-a)/(b-a))
def mix(a,b,q):return a+(b-a)*q
def frame(i):
 s.frame_set(i);bpy.context.view_layer.update()
def center(ob):
 k=ob.data.shape_keys.key_blocks;p=k[0].data[0].co.copy()
 for key in k[1:]:p+=(key.data[0].co-k[0].data[0].co)*key.value
 return ob.matrix_world@p
def gaze():
 for i in range(1,83):
  frame(i)
  for k in old.data.shape_keys.key_blocks[1:]:
   q=eye.data.shape_keys.key_blocks[k.name];q.value=k.value;q.keyframe_insert('value',frame=i)
  for ob in [bpy.data.objects[x]for x in ('睫毛 · 细绒','眼 · 沿下睑的泪膜')]:
   z=ob.data.shape_keys.key_blocks['眨眼'];z.value=bpy.data.objects['花娘 · 睫毛'].data.shape_keys.key_blocks['眨眼'].value
   z.keyframe_insert('value',frame=i)
def key(i):
 for obj,k in [(C,'location'),(C,'rotation_euler'),(C.data,'lens'),(C.data.dof,'aperture_fstop'),(C.data.dof,'focus_distance')]:
  obj.keyframe_insert(k,frame=i)
def approach():
 # 原摄影机对焦于虹膜。按同一条弧线向后延伸到人物肩颈。
 frame(83)
 r=(C.location-center(eye));q=C.rotation_euler.to_quaternion()
 focus0=C.data.dof.focus_distance
 for i in range(1,83):
  frame(i);n=i-1
  a=center(eye);b=center(other)
  pose=fade(i,1,81);later=fade(i,68,83)
  subject=mix(a.lerp(b,.512),a,fade(i,21,76))
  down=.043*(1.-pose)+.0027
  subject-=Vector((0.,0.,down));subject-=Vector((.016*(1.-pose),0.,0.))
  # 先从花枝旁绕到正面，再沿着视线进去，最后把焦点交给眼皮。
  angle=.687+.146*fade(i,1,33)-.641*fade(i,31,82)
  width=.537*(1.-fade(i,-36,86))+.029
  distance=width*75./36.
  direction=Vector((sin(angle),-cos(angle),.015+.035*pose))
  pos=subject+direction*distance
  rot=(subject-pos).to_track_quat('-Z','Y')@Quaternion((0.,0.,1.),.039*(1.-pose))
  C.location=pos.lerp(a+r,later)
  C.rotation_euler=rot.slerp(q,later).to_euler();C.data.lens=75.
  d=C.data.dof;d.focus_distance=mix((C.location-a.lerp(b,.78*(1.-fade(i,19,57)))).length+.0003,focus0,later)
  d.aperture_fstop=mix(min(72.,max(2.038,.795/width)),125.,later)
  key(i)
def align():
 # 在 89,040 个顶点方向里，选择恰好能把一盏灯送入镜头的反射点。
 frame(144)
 item=eye.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=item.data
 v=np.empty(len(mesh.vertices)*3,dtype=np.float32);nv=np.empty_like(v)
 mesh.vertices.foreach_get('co',v);mesh.vertices.foreach_get('normal',nv)
 x=np.array(eye.matrix_world)
 v=v.reshape(-1,3)@x[:3,:3].T+x[:3,3];nv=nv.reshape(-1,3)@x[:3,:3].T
 ldir=np.asarray(lamp.matrix_world.translation)[None,:]-v;ldir/=np.linalg.norm(ldir,axis=1)[:,None]
 nv/=np.linalg.norm(nv,axis=1)[:,None]
 refl=nv*(np.sum(ldir*nv,axis=1)*2.)[:,None]-ldir
 ideal=Vector((.012,-1.,-.057)).normalized()
 box=np.linalg.norm(refl-np.array(ideal)[None,:],axis=1)
 idx=int(np.argmin(box))
 print('取向',idx,round(float(box[idx]),4),flush=True)
 return idx
def tunnel():
 # 每帧解反射关系。光线从灯笼出发，经角膜来到摄影机，整段保留曲面和光影。
 target=align();table={}
 for i in range(118,147):
  frame(i)
  v=eye.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices[target]
  pt=eye.matrix_world@v.co
  n=(eye.matrix_world.to_3x3()@v.normal).normalized()
  l=(lamp.matrix_world.translation-pt).normalized()
  mirror=(n*(2.*n.dot(l))-l).normalized()
  c=C.location.copy();r=C.rotation_euler.to_quaternion();d=C.data.dof
  t=fade(i,119,146)
  z=fade(i,118,142)
  dist=exp(mix(math.log(.042),math.log(.00236),t**1.61))
  location=pt+mirror*dist
  C.location=c.lerp(location,z)
  targetRot=(-mirror).to_track_quat('-Z','Y')
  C.rotation_euler=r.slerp(targetRot,z).to_euler()
  C.data.lens=75.+34.4*(fade(i,125,146)**1.84)
  d.aperture_fstop=mix(d.aperture_fstop,193.,z)+6240.*t**4.
  d.focus_distance=mix(d.focus_distance,(C.location-pt).length+.00084,z)
  key(i)
  table[i]=dict(lens=C.data.lens,mm=1000.*dist,point=list(pt),normal=list(n),lamp=list(l),camera=list((C.location-pt).normalized()),error=abs(1.-mirror.dot((C.location-pt).normalized())))
 assert all(t['error']<.000001 for n,t in table.items()if n>=142)
 (T/'反射轨迹.json').write_text(json.dumps(table,ensure_ascii=False,indent=1))
def emissive(title,col,power):
 m=bpy.data.materials.new(title);m.use_nodes=True
 t=m.node_tree;t.nodes.clear()
 e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*col,1.);e.inputs[1].default_value=power
 out=t.nodes.new('ShaderNodeOutputMaterial');out.location=(305.,.0);t.links.new(e.outputs[0],out.inputs[0])
 if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
 return m
def shade(near=False):
 layers=94 if near else 22;segments=186 if near else 20;rings=[];faces=[];ix=[];mat=[]
 # 舟灯纸壳内的火色。竹篾压在外缘，灯心沿水面浮起。
 for i in range(14):
  t=i/13.
  rgb=(1.,.0018+.504*t**1.52,.0012+.279*t**1.593)
  mat.append(emissive('灯纸 · %02d'%i,rgb,(8.7+87.4*t)if near else .77+4.11*t))
 mat.extend([emissive('竹篾',(.29,.07,.024),.9),emissive('灯口',(1.,.15,.01),5.1)])
 for i in range(layers+1):
  h=i/layers
  radius=.307+.176*max(.0,math.sin(math.pi*h))**.51+.054*h-.036*cos(math.pi*h)-.028*exp(-((h-.958)/.03)**2)
  z=(h-.484)*1.264
  for j in range(segments):
   phi=j*math.tau/segments
   d=radius*(1.+.0016*cos(phi*16.+h*4.)+.0012*sin(h*118.))
   rings.append((d*cos(phi),d*sin(phi),z))
   if i:
    a=i*segments+j;b=i*segments+(j+1)%segments
    faces.append((a-segments,b-segments,b,a))
    tint=round(13*min(1.,max(.0,1.-h**1.55+.018*sin(17.*h)*sin(phi*7.))))
    if h>=.98 or h<.025:tint=14
    elif h>.972:tint=15
    elif near and j%93==70:tint=14
    ix.append(tint)
 geo=bpy.data.meshes.new('纸桁 · 孔明灯');geo.from_pydata(rings,[],faces)
 for m in mat:geo.materials.append(m)
 if near:
  # 同一只灯从瞳孔里的十余像素放大到半幅，纸面的色阶连贯过渡，灯骨仍单独建模。
  energy=geo.color_attributes.new(name='灯心',type='FLOAT_COLOR',domain='POINT')
  level=np.repeat(np.linspace(0.,1.,layers+1),segments)
  phi=np.tile(np.arange(segments)*math.tau/segments,layers+1)
  t=1.-level**1.723
  variation=1.+.008*np.sin(phi*36.+level*.08)+.01*np.cos(177.*level)+.008*np.sin(19.*phi+67.*level)
  gain=variation*(9.76+95.*t)
  rgb=np.stack([gain,gain*(.005+.52*t**1.54),gain*(.003+.354*t**1.738),np.ones_like(gain)],axis=-1)
  energy.data.foreach_set('color',rgb.astype('f').flatten())
  m=mat[0];v=m.node_tree.nodes.new('ShaderNodeVertexColor');v.layer_name='灯心';v.location=(-220,0)
  e=next(n for n in m.node_tree.nodes if n.type=='EMISSION')
  m.node_tree.links.new(v.outputs[0],e.inputs[0]);e.inputs[1].default_value=1.
  ix=[0 if x<14 else x for x in ix]
  for n in mat[14].node_tree.nodes:
   if n.type=='EMISSION':n.inputs[0].default_value=(.446,.08,.017,1);n.inputs[1].default_value=4.36
 geo.polygons.foreach_set('material_index',np.array(ix,dtype=np.int32));geo.update()
 return geo
def gleam():
 # 在远离特写的一眼保留原有的眼神光。近眼的光则来自周围的灯窗。
 obj=bpy.data.objects['花娘 · 角膜 · 眼神光']
 k=obj.data.shape_keys.key_blocks
 for res in k:
  for v in res.data:
   if v.co.x>0.: v.co=(.032,-.087,.048)
 obj.hide_render=False;obj.visible_shadow=False
 for n in obj.data.materials[0].node_tree.nodes:
  if n.type=='BSDF_PRINCIPLED':n.inputs['Emission Strength'].default_value=1.17
def glisten():
 # 侧面的焰火为抬头前的瞳孔留一对反光。转到桥上时，弧形灯窗移到视野外。
 mat=emissive('绢灯 · 眼底微光',(1.,.854,.582),19.25)
 geo=bpy.data.meshes.new('小灯窗 · 眼神')
 p=[];f=[]
 for i in range(23):
  a=i*math.tau/23.;b=a+math.tau/23.
  base=len(p);p.extend([(0.,0.,0.),(cos(a),sin(a)*.855,0.),(cos(b),sin(b)*.855,0.)]);f.append((base,base+1,base+2))
 geo.from_pydata(p,[],f);geo.materials.append(mat);geo.update()
 collection=bpy.data.collections.new('瞳光 · 侧面小绢窗');s.collection.children.link(collection)
 for j in range(2):
  spot=bpy.data.objects.new('眼前的小绢窗 %s'%(j+1),geo);collection.objects.link(spot)
  spot.visible_camera=False;spot.visible_shadow=False;spot.visible_diffuse=False;spot.visible_transmission=False
  for i in range(1,94):
   frame(i)
   v=eye.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices[(37 if j==0 else 49)*840+555]
   pt=eye.matrix_world@v.co
   normal=(eye.matrix_world.to_3x3()@v.normal).normalized()
   direction=(C.location-pt).normalized()
   incident=(normal*(2*normal.dot(direction))-direction).normalized()
   offset=Vector((.038*sin(i*.061+1.),0.,.023*cos(i*.047)))
   spot.location=pt+incident*.67+offset
   spot.rotation_euler=(-incident).to_track_quat('Z','Y').to_euler()
   w=(.072 if j==0 else .029)*(1.-fade(i,71,92))
   spot.scale=(w,w,w)
   for k in ('scale','location','rotation_euler'):spot.keyframe_insert(k,frame=i)
def rim():
 group=bpy.data.collections.new('面光 · 汴河月');s.collection.children.link(group)
 for name,pos,w,h,power,color in [('月光擦过鬓角',(-.412,.032,1.717),.114,.312,4.28,(.28,.57,1.)),('月下的水面反射',(-.124,-.667,1.57),.54,.471,4.74,(.467,.681,1.)),('发冠背后的暖光',(-.281,.245,1.826),.284,.22,4.78,(1.,.263,.075))]:
  light=bpy.data.lights.new(name,'AREA');light.shape='RECTANGLE';light.size=w;light.size_y=h;light.color=color
  ob=bpy.data.objects.new(name,light);group.objects.link(ob);ob.visible_glossy=False;ob.location=pos
  ob.rotation_euler=(Vector((.04,-.02,1.48))-Vector(pos)).to_track_quat('-Z','Y').to_euler()
  for i,e in ((1,power),(47,power*.7),(85,.01)):
   light.energy=e;light.keyframe_insert('energy',frame=i)
def night():
 rng=random.Random(33229);ran=rng.uniform
 # 给镜面补上同色的天空，越过远岸布景边沿时瞳孔深处仍然是暗蓝。
 backdrop=bpy.data.objects['汴河 · 远处的屋脊与水']
 for v in backdrop.data.vertices[:4]:
  v.co.x*=45.;v.co.z=(v.co.z-1.47)*10.+1.47
 backdrop.data.update()
 tree=s.world.node_tree
 root=next(n for n in tree.nodes if n.type=='OUTPUT_WORLD');old=root.inputs[0].links[0].from_socket
 sky=tree.nodes.new('ShaderNodeBackground');sky.inputs[0].default_value=(.06,.208,.392,1);sky.inputs[1].default_value=1.32;sky.location=(52,-214)
 light=tree.nodes.new('ShaderNodeLightPath');light.location=(-212,-513)
 comb=tree.nodes.new('ShaderNodeMixShader');comb.location=(384,68);root.location=(696,68)
 tree.links.new(light.outputs['Is Glossy Ray'],comb.inputs[0]);tree.links.new(old,comb.inputs[1]);tree.links.new(sky.outputs[0],comb.inputs[2]);tree.links.new(comb.outputs[0],root.inputs[0])
 lamp.data=shade(True)
 mat=eye.data.materials[0]
 for n in mat.node_tree.nodes:
  if n.label=='潮湿的角膜':n.inputs['Roughness'].default_value=.013
 for timeIndex in (83,101,122,139,154):
  frame(timeIndex);lamp.rotation_euler.x+=.271;lamp.keyframe_insert('rotation_euler',frame=timeIndex)
 for i,size in [(83,.073),(118,.073),(136,.08),(146,.085)]:
  lamp.scale=(size,size,size);lamp.keyframe_insert('scale',frame=i)
 for q in s.objects:
  if '青金底'in q.name:q.hide_render=True
 col=bpy.data.collections.new('人间 · 桥后的花灯');s.collection.children.link(col)
 def background(label,mesh):
  ob=bpy.data.objects.new(label,mesh);col.objects.link(ob)
  ob.visible_glossy=False;ob.visible_diffuse=False;ob.visible_shadow=False;ob.visible_transmission=False
  return ob
 # 深色弧幕包围街口，避免占用眼神的反射角。
 paper=shade()
 for j in range(89):
  z=ran(1.091,3.78);x=ran(-2.4,2.7);y=ran(.67,2.86)
  ob=background('漂灯 %02d'%j,paper)
  b=ran(.013,.118);ob.scale=(b,b,b)
  dz=ran(.38,.89);tilt=ran(0.,6.28)
  for i in (1,41,86,146):
   t=(i-1.)/145.
   ob.location=(x+t*.2,y,z+dz*t)
   ob.rotation_euler=(.1*math.cos(t*4.+j),.084*sin(tilt+t*5.),tilt+t)
   ob.keyframe_insert('location',frame=i);ob.keyframe_insert('rotation_euler',frame=i)
 cloud=[emissive('花灯 · ' + str(k),rgb,level) for k,(rgb,level) in enumerate([((.09,.376,.722),.112),((.024,.113,.287),.11),((1.,.393,.142),3.5),((1.,.696,.316),4.7),((.321,.712,1.),2.48),((.42,.069,.023),1.2)])]
 p=[];f=[];ii=[]
 def rect(c,dx,dy,ix):
  a=len(p);p.extend([c-dx+dy,c-dx-dy,c+dx-dy,c+dx+dy]);f.append((a,a+1,a+2,a+3));ii.append(ix)
 def pearl(c,h,v,r,j):
  a=len(p);p.append(c)
  for k in range(20):
   phi=k*math.tau/20.
   p.append(c+h*(r*cos(phi))+v*(r*sin(phi)))
   f.append((a,a+k+1,a+(k+1)%20+1));ii.append(j)
 for j in range(61):
  u=-1.65+j/60*3.63;r=Vector((-sin(u),cos(u),0.))
  h=Vector((cos(u),sin(u),0.));v=Vector((0.,0.,1.))
  rect(r*4.1+v*1.5,h*.147,v*4.,1)
  roof=1.292+.26*sin(u*2.1)+.23*sin(u*8.26)
  rect(r*3.8+v*(roof-.8),h*.139,v*.81,0)
  for k in range(13):
   c=r*ran(3.12,3.68)+h*ran(-.123,.122)+v*ran(.411,roof+.056)
   d=ran(.007,.033)
   pearl(c,h,v,d,rng.choice([2,2,2,3,3,4,5]))
  for k in range(4):
   c=r*3.054+h*(k*.052-.08)+v*(roof-.137+(k-2)*.015)
   pearl(c,h,v,ran(.0051,.024),rng.choice([2,2,3,5]))
  for k in range(3):
   l=j+.33*k
   c=r*2.772+h*(k*.065-.113)+v*(1.593+.24*sin(.31*l))
   pearl(c,h,v,ran(.0042,.020),rng.choice([2,3]))
  for k in range(5):
   c=r*2.268+h*ran(-.103,.109)+v*ran(1.14,3.13)
   pearl(c,h,v,ran(.002,.008),rng.choice([2,3,4]))
 mesh=bpy.data.meshes.new('灯火 · 远岸');mesh.from_pydata(p,[],f)
 for m in cloud:mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',np.array(ii,dtype=np.int32));mesh.update()
 background('灯火 · 远岸',mesh)
def render():
 gaze();approach();night();rim();glisten();gleam();tunnel()
 for t in list(s.timeline_markers):s.timeline_markers.remove(t)
 for i,k in [(1,'月夜回身'),(74,'焦点移向瞳孔'),(95,'合眼'),(105,'循环片头'),(123,'灯市浮现'),(146,'落在纸灯上')]:s.timeline_markers.new(k,frame=i)
 s['放映顺序']='从 105 帧出发，146 帧时接第 21 镜的近灯，再接第 22 镜的全城灯市，回到这个场景的第 1 至 104 帧，下一帧就是片头。'
 s['光路']='第 142 帧后，眼中一盏灯射向角膜的方向，经角膜法线反射后指向镜头。转到摄影机视图看层层靠近。'
 r=s.render;r.filepath='//重拍/入瞳-';r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=40 if preview else 100
 r.use_persistent_data=False;r.use_motion_blur=False
 cy=s.cycles;cy.samples=int(os.getenv('SAMPLES','6'if preview else'32'));cy.adaptive_min_samples=3 if preview else 12
 cy.device='CPU'
 if os.getenv('DEVICE')!='cpu':
  try:
   pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='METAL';pref.get_devices()
   for d in pref.devices:d.use=d.type=='METAL'
   if any(d.use for d in pref.devices):cy.device='GPU'
  except:pass
 frame(124)
 if not preview:
  file=D/'一眼汴京.blend'
  if not file.exists():bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
  if '建场'in args:return
 path=T/('穿桥试镜' if preview else '穿桥');path.mkdir(parents=True,exist_ok=True)
 seq=[146,138,121,1,37,66,79] if preview else list(range(1,147))
 if os.getenv('PICK'):seq=list(map(int,os.getenv('PICK').split(',')))
 for n in seq:
  dest=path/('%04d.png'%n)
  if dest.is_file()and not preview:continue
  tick=time.monotonic();tmp=path/('_%04d.png'%n)
  frame(n);r.filepath=str(tmp)
  bpy.ops.render.render(write_still=True)
  assert tmp.stat().st_size>4000
  tmp.replace(dest);print('穿桥',n,round(time.monotonic()-tick,3),flush=True)
if __name__=='__main__':render()
