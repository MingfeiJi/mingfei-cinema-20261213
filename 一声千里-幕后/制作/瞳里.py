"""《眼里有灯》中的虹桥倒影。以同包的「眨眼.blend」为起点。模型、睫毛、眨眼和头部动作沿用花娘。
从人物内眼角前实拍到她的虹膜。前方建桥、立灯、铺水波。四周灯只在反射中可见。
在本包下运行 Blender --background --factory-startup -t 4 --python-exit-code 1 --python 制作/瞳里.py -- 看样
把「看样」换为「建场」保留工程，换为「成片」另出 72 帧。可选 DEVICE=cpu 或 SAMPLES=32。
"""
from pathlib import Path
import bpy,sys,os,time,math,random
import numpy as np
from mathutils import Vector
from math import sin,cos,pi,sqrt,exp
M=Path(__file__).resolve().parents[1];B=M/'封面'
T=M/'检片'/'瞳里';T.mkdir(exist_ok=True,parents=True)
rng=random.Random(11547);ran=rng.uniform
args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else[]
preview='看样'in args
bpy.ops.wm.open_mainfile(filepath=str(M/'眨眼.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.name='眼里有灯 · 虹桥倒影'
s.frame_start=83;s.frame_end=154;s.use_preview_range=False
s.frame_set(83)
for m in list(s.timeline_markers):s.timeline_markers.remove(m)
for n,t in [(83,'春灯'),(95,'闭眼'),(104,'抬眼'),(125,'倒影过桥'),(145,'月升')]:s.timeline_markers.new(t,frame=n)
s['倒影']='虹膜沿圆周和半径重新取样，继承眼神形态键。外部「灯市」集合只在反光中出现。沿水面看向弯曲的眼球，可以看到桥拱、灯和月亮倒映其中。'
def smooth(x):x=max(0.,min(1.,x));return x*x*(3.-2.*x)
def newgroup(label):
 cl=bpy.data.collections.new(label);s.collection.children.link(cl);return cl
wet=newgroup('角膜特写 · 虹膜与瞳孔')
town=newgroup('灯市 · 反射中的虹桥')
def obj(group,tag,geo):
 ob=bpy.data.objects.new(tag,geo);group.objects.link(ob);return ob
def mat(title):
 m=bpy.data.materials.new(title);m.use_nodes=True
 d=m.node_tree;d.nodes.clear()
 def new(what,x,y,t=''):
  n=d.nodes.new('ShaderNode'+what);n.location=(x,y);n.label=t;return n
 out=new('OutputMaterial',890,0)
 return m,new,d.links.new,out.inputs[0]
def ray(title,rgb,l):
 m,new,link,out=mat(title)
 e=new('Emission',550,0,title);e.inputs[0].default_value=(*rgb,1);e.inputs[1].default_value=l;link(e.outputs[0],out)
 if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
 return m
def reflect_only(o):
 o.visible_camera=False;o.visible_diffuse=False;o.visible_glossy=True
 o.visible_volume_scatter=False;o.visible_shadow=False;o.visible_transmission=False
def geo(label,v,f,mats,ix=None):
 a=bpy.data.meshes.new(label);a.from_pydata(v,[],f)
 for m in mats:a.materials.append(m)
 if ix is not None:a.polygons.foreach_set('material_index',np.asarray(ix,dtype=np.int32))
 a.update();return a
def warm():
 # 造型沿用原表演。摘去开妆描金，主灯改为江上的月色。
 for m in list(bpy.data.materials):
  if not m.use_nodes:continue
  t=m.node_tree;raw=next((n for n in t.nodes if n.label=='上色'),None)
  if raw and raw.inputs[1].links:
   out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
   t.links.new(raw.inputs[1].links[0].from_socket,out.inputs[0])
 for ob in s.objects:
  if '角膜 · 眼神光' in ob.name:ob.hide_render=True
  if ob.type=='LIGHT':
   v=ob.data;v.specular_factor=.0;ob.visible_glossy=False
   v.color,scale={'北窗':((.264,.494,1.),.664),'金边':((1.,.38,.115),1.3),'瞳光':((1.,.61,.31),.43),'丝绢反光':((1.,.56,.322),.773),'衣领反光':((1.,.385,.101),.84),'青瓷边':((.37,.62,1.),.51)}.get(ob.name,((1.,.788,.596),.54))
   v.energy*=scale
 w=s.world.node_tree.nodes['Background'];w.inputs[0].default_value=(.055,.089,.15,1.);w.inputs[1].default_value=.42
 def soft(name,col,org,power,w,h):
  a=bpy.data.lights.new(name,'AREA');a.shape='RECTANGLE';a.size=w;a.size_y=h;a.energy=power;a.color=col
  b=obj(wet,name,a);b.location=org;b.rotation_euler=(Vector((.015,-.08,1.475))-Vector(org)).to_track_quat('-Z','Y').to_euler()
  a.specular_factor=.06;return b
 glow=soft('一盏花灯',(1.,.526,.257),(.401,-.41,1.44),3.34,.205,.274)
 for i,x,y,power in [(83,.41,1.394,1.42),(99,.347,1.433,1.89),(117,.245,1.497,2.96),(137,-.032,1.542,2.23),(154,-.254,1.587,1.14)]:
  glow.location=(x,-.422,y);glow.keyframe_insert('location',frame=i)
  glow.data.energy=power;glow.data.keyframe_insert('energy',frame=i)
 soft('月白 · 上眼睑',(.441,.707,1.),(-.178,-.312,1.639),.695,.146,.069)
def stroma():
 m,new,link,out=mat('花娘 · 琥珀瞳与角膜')
 rgb=new('VertexColor',-449,57,'放射纤维');rgb.layer_name='棕金色素'
 d=new('BsdfDiffuse',-93,29,'虹膜实色');link(rgb.outputs[0],d.inputs[0]);d.inputs['Roughness'].default_value=.63
 e=new('Emission',-87,241,'眼底回光');link(rgb.outputs[0],e.inputs[0]);e.inputs[1].default_value=.22
 add=new('AddShader',253,128);link(d.outputs[0],add.inputs[0]);link(e.outputs[0],add.inputs[1])
 g=new('BsdfAnisotropic',35,-301,'潮湿的角膜');g.inputs['Color'].default_value=(.028,.029,.031,1);g.inputs['Roughness'].default_value=.021
 total=new('AddShader',614,65);link(add.outputs[0],total.inputs[0]);link(g.outputs[0],total.inputs[1]);link(total.outputs[0],out)
 return m
def fibers(x,y):
 def s(a,b,x):
  q=np.clip((x-a)/(b-a),0,1);return q*q*(3.-2.*q)
 t=np.sqrt(x*x+y*y);a=np.arctan2(y,x)
 phi=a+.024*np.sin(a*17.+1.17)*np.sin(4.*t)+.017*np.sin(31.*a-t*2.)
 base=np.zeros_like(a)
 # 随瞳孔舒缩的放射纹，外缘保留深色环。
 for i in range(52):
  k=int(ran(33,331)*(1.188 if i<23 else .5))
  base+=np.cos(phi*k+ran(0,6.283)+t*ran(-14,13))*(.26 if i<12 else .14)
 frill=.55+.031*np.sin(phi*14)+.018*np.sin(phi*37.+2.)+.019*np.sin(phi*8.)
 pupil=.407+.003*np.sin(13*a)+.005*np.cos(37*a)
 darkening=s(.94,.72,t)
 halo=np.exp(-((t-frill)/.021)**2)
 fine=np.clip(1.+base*.41,.205,2.18)
 bias=.83-.46*y
 body=fine*(.59+.31*darkening+.18*np.cos(t*34+np.sin(phi*6)*2))
 body+=halo*(.66+.45*np.sin(phi*43.))
 body*=s(pupil,pupil+.025,t)*s(1.,.844,t)*bias
 inner=np.exp(-((t-pupil-.072)/.061)**2)*(.91+.37*np.cos(phi*27.)+.1*np.cos(phi*106.+4.*t))
 ripple=(.5+.5*np.sin(t*253+5.*np.sin(5*a)+np.cos(a*13.)*2))*s(.66,.83,t)*s(.95,.853,t)
 main=body+inner*.85+ripple*.13
 return np.stack([.002+.009*t+ .047*main,.0017+.006*t+.019*main+.0094*halo,.0019+.003*t+.0113*main+.0011*halo,np.ones_like(t)],axis=-1)
iris=next(o for o in s.objects if '左眼 · 虹膜与瞳孔'in o.name)
def closeup(old):
 source=old.data.shape_keys
 n=840;d=105
 a=np.arange(n)[None,:]*math.tau/n;r=np.linspace(.00028,1.,d+1)[:,None]
 x=r*np.cos(a);z=-r*np.sin(a)
 # 继承眼睛各控制点，按本来的曲率取样，避免把瞳孔贴在平面上。
 def coordinates(k):
  v=np.zeros(2100*3,dtype='f');k.data.foreach_get('co',v)
  v=v.reshape(-1,3);u=(v[:,0]-v[0,0])/.0065605;q=(v[:,2]-v[0,2])/.0065605
  terms=lambda X,Y:np.stack([X*0.+1.,X,Y,X*X,Y*Y,X*Y,X*X*X,Y*Y*Y],axis=-1)
  Q=terms(u,q);coef=np.linalg.lstsq(Q,v[:,1],rcond=None)[0]
  assert np.max(abs(Q@coef-v[:,1]))<.00022
  h=terms(x,z)@coef
  return np.stack([v[0,0]+x*.0065605,h,v[0,2]+z*.0065605],axis=-1).reshape(-1,3)
 base=coordinates(source.key_blocks[0])
 ids=np.arange(n*d);nextpt=ids+1;nextpt[n-1::n]-=n
 polys=np.stack([ids,nextpt,nextpt+n,ids+n],axis=-1)
 me=geo('角膜 · 纤维层',base.tolist(),polys.tolist(),[stroma()])
 me.polygons.foreach_set('use_smooth',np.ones(len(polys),dtype=np.bool_))
 tint=me.color_attributes.new(name='棕金色素',type='FLOAT_COLOR',domain='POINT')
 tint.data.foreach_set('color',fibers(x,z).astype('f').flatten())
 o=obj(wet,'花娘 · 瞳中虹桥',me);o.parent=old.parent;o.matrix_local=old.matrix_local
 for i,k in enumerate(source.key_blocks):
  b=o.shape_key_add(name=k.name,from_mix=False)
  if i:b.data.foreach_set('co',coordinates(k).astype('f').flatten())
 for i in range(83,155):
  s.frame_set(i)
  for k in source.key_blocks[1:]:
   b=me.shape_keys.key_blocks[k.name];b.value=k.value;b.keyframe_insert('value',frame=i)
 old.hide_render=True;old.hide_set(True)
 me.update()
 return o
def fine_detail():
 # 每根副睫毛都跟随睑缘的闭合轨迹，长度、倾角与相邻主睫毛不完全相同。
 a=next(q for q in s.objects if q.name.endswith(' · 睫毛'))
 k=a.data.shape_keys.key_blocks
 count=len(a.data.vertices)
 assert count==2*(115*24+142*18),count
 rng=random.Random(3166)
 def get(p):
  v=np.empty(count*3,dtype=np.float32);p.data.foreach_get('co',v)
  return v.reshape(-1,3)[count//2:count//2+115*24].reshape(115,6,4,3).mean(axis=2)
 base=get(k[0]);closed=get(k['眨眼'])
 hair=[];blink=[];faces=[];strand=[]
 def design(p,j,x,l,theta,root):
  u=np.linspace(0.,1.,9)
  axis=p[j].copy();q=p[j+1].copy()
  points=axis[0]+x*(q[0]-axis[0])
  spine=(axis*(1-x*.74)+q*x*.74)
  spine=spine-spine[0]
  way=points+np.stack([np.interp(u*5,np.arange(6),spine[:,a])for a in range(3)],axis=1)*l
  way[:,0]+=u*(1.-.32*u)*theta+.000026*np.cos(u*5.+j)
  way[:,2]+=(.000028*sin(j*14.59)+.000041*root)+u**2*.000153*sin(j*3.616+root)-.000064
  way[:,1]+=-.000051+.000057*root
  return way
 for j in range(114):
  if j==81:continue
  for root in range(2 if j<81 and j%3 else 1):
   x=rng.uniform(.057,.74) if root==0 else rng.uniform(.62,1.18)
   l=rng.uniform(.56,.963) if root==0 else rng.uniform(.43,.829)
   theta=rng.uniform(-.000411,.000474)
   aa=design(base,j,x,l,theta,root);bb=design(closed,j,x,l,theta,root)
   radius=rng.uniform(.000018,.000052)*(1 if j<81 else .7)
   color=rng.randrange(3)
   for v in range(9):
    pt=Vector(aa[v]);ep=Vector(bb[v]);idx=len(hair)
    d=(Vector(aa[min(8,v+1)])-Vector(aa[max(0,v-1)])).normalized()
    side=d.cross(Vector((1,0,0))).normalized();up=d.cross(side).normalized()
    for z in range(5):
     u=z*math.tau/5
     off=(side*cos(u)+up*sin(u))*radius*(1.-.974*v/8)**.774
     hair.append(pt+off);blink.append(ep+off)
     if v:
      faces.append((idx-5+z,idx-5+(z+1)%5,idx+(z+1)%5,idx+z));strand.append(color)
 def velvet(n,v):
  x,new,link,out=mat(n)
  surf=new('BsdfPrincipled',411,91,'细绒');surf.inputs['Base Color'].default_value=(*v,1)
  surf.inputs['Roughness'].default_value=.482;surf.inputs['Specular IOR Level'].default_value=.24
  link(surf.outputs[0],out);return x
 mesh=geo('睫毛 · 细绒',hair,faces,[velvet('绒毛 · 褐',(.044,.015,.011)),velvet('绒毛 · 乌',(.014,.007,.011)),velvet('绒毛 · 晚霞',(.071,.027,.016))],strand)
 mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=np.bool_))
 lash=obj(wet,'睫毛 · 细绒',mesh);lash.parent=a.parent;lash.matrix_local=a.matrix_local
 lash.shape_key_add(name='原形',from_mix=False);bk=lash.shape_key_add(name='眨眼',from_mix=False)
 bk.data.foreach_set('co',np.array(blink,dtype=np.float32).flatten())
 for step in range(83,155):
  s.frame_set(step);bk.value=k['眨眼'].value;bk.keyframe_insert('value',frame=step)
 for q in [a,lash]+[x for x in s.objects if '泪阜与睑缘'in x.name or '球结膜'in x.name]:
  m=q.modifiers.new('近景 · 细分','SUBSURF');m.levels=m.render_levels=1
 # 下方泪线的高光润泽。色彩延伸至内眼角，保留转身时的透视。
 for matname in ('眼 · 泪线','眼 · 温润巩膜'):
  m=bpy.data.materials[matname]
  n=m.node_tree.nodes;bs=n['Principled BSDF'];link=m.node_tree.links.new
  bs.inputs['Coat Roughness'].default_value=.072
  bs.inputs['Coat Weight'].default_value=.57 if '泪'in matname else .168
  bs.inputs['Roughness'].default_value=.244
  bs.inputs['Subsurface Weight'].default_value=.198;bs.inputs['Subsurface Scale'].default_value=.0005
  v=n.new('ShaderNodeTexCoord');v.location=(-1332,-502)
  f=n.new('ShaderNodeTexNoise');f.location=(-971,-688);f.inputs['Scale'].default_value=1862.
  f.inputs['Detail'].default_value=3.;link(v.outputs['Object'],f.inputs['Vector'])
  b=n.new('ShaderNodeBump');b.location=(-428,-463)
  b.inputs['Strength'].default_value=.14;b.inputs['Distance'].default_value=.000027
  link(f.outputs['Fac'],b.inputs['Height']);link(b.outputs[0],bs.inputs['Normal'])
 # 补上微距可见的肤纹，沿弯曲表面取样。
 sc=bpy.data.objects['花娘 · 面部连续曲面'].data.materials[0]
 n=sc.node_tree.nodes;link=sc.node_tree.links.new;bs=n['Principled BSDF']
 uv=n.new('ShaderNodeTexCoord');uv.location=(-1812,1150)
 def grain(scale,detail,x,y):
  v=n.new('ShaderNodeTexNoise');v.location=(x,y)
  v.inputs['Scale'].default_value=scale;v.inputs['Detail'].default_value=detail
  link(uv.outputs['Object'],v.inputs[0]);return v.outputs['Fac']
 g=grain(4380.,2.7,-1430,1040);g2=grain(610.,3.,-1430,1495)
 t=n.new('ShaderNodeMixRGB');t.blend_type='MULTIPLY';t.inputs[0].default_value=.22;t.location=(-872,1441)
 link(g,t.inputs[1]);link(g2,t.inputs[2])
 bum=n.new('ShaderNodeBump');bum.location=(-340,1375)
 bum.inputs['Strength'].default_value=.225;bum.inputs['Distance'].default_value=.000046
 if bs.inputs['Normal'].links:link(bs.inputs['Normal'].links[0].from_socket,bum.inputs['Normal'])
 link(t.outputs[0],bum.inputs['Height']);link(bum.outputs[0],bs.inputs['Normal'])
 grainmult=n.new('ShaderNodeMixRGB');grainmult.location=(-113,1180);grainmult.blend_type='OVERLAY';grainmult.inputs[0].default_value=.212
 orig=bs.inputs['Base Color'].links[0].from_socket
 link(orig,grainmult.inputs[1]);link(t.outputs[0],grainmult.inputs[2]);link(grainmult.outputs[0],bs.inputs['Base Color'])
 bs.inputs['Subsurface Weight'].default_value=.081
 # 柔光灯不直接映入眼睛，主角是桥、月亮和窗灯。
 for l in s.objects:
  if l.type=='LIGHT':l.visible_glossy=False
def wetline():
 # 一条沿眼睑内缘的弧形泪膜。根部随眨眼上移，沿角膜的接线有微小的灯光。
 rng=random.Random(645)
 surf=next(o for o in s.objects if '泪阜与睑缘'in o.name)
 globe=next(o for o in s.objects if '球结膜'in o.name)
 assert len(surf.data.vertices)==3804 and len(globe.data.vertices)==5742
 a,new,link,out=mat('眼 · 一线水光')
 trans=new('BsdfTransparent',25,176);gloss=new('BsdfAnisotropic',25,-81)
 gloss.inputs['Roughness'].default_value=.065;gloss.inputs['Color'].default_value=(.103,.127,.136,1)
 add=new('AddShader',521,18,'湿润的下眼睑');link(trans.outputs[0],add.inputs[0]);link(gloss.outputs[0],add.inputs[1]);link(add.outputs[0],out)
 k=surf.data.shape_keys.key_blocks
 def ridge(key):
  p=[]
  for t in range(218):
   v=2.1+(.256*t);q=int(v)
   def sample(i):
    return key.data[3084+61*i+q].co.lerp(key.data[3084+61*i+q+1].co,v-q)
   pt=sample(0).lerp(sample(5),.223+.033*sin(v*.819))
   radius=(.127+.038*sin(v*.745)+.012*cos(v*4.21))*.001*(sin(pi*t/218)**.47)
   for j in range(12):
    phi=math.tau*j/12.
    p.append(pt+Vector((0.,radius*1.53*cos(phi),.000142+radius*sin(phi))))
  return p
 f=[]
 for i in range(217):
  for j in range(12):
   p=i*12+j;q=i*12+(j+1)%12
   f.append((p,q,q+12,p+12))
 me=geo('眼 · 反射泪膜',ridge(k[0]),f,[a]);me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=np.bool_))
 water=obj(wet,'眼 · 沿下睑的泪膜',me);water.parent=surf.parent;water.matrix_local=surf.matrix_local;water.visible_shadow=False
 water.shape_key_add(name='原形',from_mix=False);z=water.shape_key_add(name='眨眼',from_mix=False)
 z.data.foreach_set('co',np.array(ridge(k['眨眼']),dtype=np.float32).flatten())
 for step in range(83,155):
  s.frame_set(step);z.value=k['眨眼'].value;z.keyframe_insert('value',frame=step)
 # 从眼角向虹膜自然淡出的细纹，距离角膜越近越细。
 m,new,link,out=mat('巩膜 · 微红')
 bs=new('BsdfPrincipled',25,152);bs.inputs['Base Color'].default_value=(.247,.068,.037,1);bs.inputs['Roughness'].default_value=.39
 t=new('BsdfTransparent',27,-136);u=new('MixShader',460,10)
 u.inputs[0].default_value=.237;link(t.outputs[0],u.inputs[1]);link(bs.outputs[0],u.inputs[2]);link(u.outputs[0],out)
 cloud=[];polys=[]
 def pos(a,b):
  x=max(.1,min(85.89,a*86.));z=max(.4,min(31.7,b*32))
  u,v=int(x),int(z);n=2871+v*87+u
  def at(j):return globe.data.vertices[j].co.lerp(globe.data.vertices[j+1].co,x-u)
  return at(n).lerp(at(n+87),z-v)+Vector((0.,-.000017,0.))
 for side in (-1,1):
  for j in range(13):
   z0=rng.uniform(.28,.83);a=.5+side*rng.uniform(.292,.462)
   dz=rng.uniform(-.154,.154);b=.5+side*rng.uniform(.142,.244);w=rng.uniform(.000011,.000032)
   for p in range(27):
    q=p/26;v=z0+dz*q+.009*cos(j*14.+q*7.)+.004*sin(q*24.+j)+.0021*cos(p*1.43)+.0017*rng.random()
    center=pos(a+(b-a)*q,v)
    delta=Vector((0.,0.,w*(1.-q)**.82));index=len(cloud)
    cloud.extend([center-delta,center+delta])
    if p:polys.append((index-2,index-1,index+1,index))
 a=obj(wet,'巩膜 · 眼角微红',geo('血丝 · 眼角',cloud,polys,[m]));a.parent=globe.parent;a.matrix_local=globe.matrix_local;a.visible_shadow=False
def reflected_town():
 ink=ray('黛瓦',(.032,.017,.012),.45)
 cool=ray('远山',(.043,.105,.17),.81)
 indigo=ray('过夜的汴水',(.06,.208,.392),1.32)
 rouge=ray('朱漆',(.76,.124,.018),2.34)
 edge=ray('瓦上金', (1.,.566,.117),13.8)
 white=ray('灯白',(1.,.73,.394),37.)
 pale=ray('月白',(.74,.852,1.),34.)
 brass=ray('檐下暖光',(1.,.25,.035),5.4)
 vermilion=ray('灯纱',(1.,.136,.016),9.)
 sun=ray('火心',(1.,.508,.131),27.)
 colors=[ink,cool,indigo,rouge,edge,white,pale,brass,vermilion,sun]
 # 场景正对花娘，反射中横跨虹膜，近灯与远灯升空速度各异。
 def shape(label):
  V=[];F=[];ix=[]
  def quad(a,b,c,d,i):
   start=len(V);V.extend([a,b,c,d]);F.append((start,start+1,start+2,start+3));ix.append(i)
  def line(x1,x2,z1,z2,w,i=0,y=-1.9):
   h=w*.5/math.hypot(z2-z1,x2-x1);x=h*(z2-z1);z=h*(x1-x2)
   quad((x1-x,y,z1-z),(x2-x,y,z2-z),(x2+x,y,z2+z),(x1+x,y,z1+z),i)
  def plate(x,z,w,h,i=0,y=-1.85):line(x-w*.5,x+w*.5,z,z,h,i,y)
  def disc(x,z,r,i,y=-1.86):
   for h in range(48):
    a=h*pi/24;b=a+pi/24;mid=(a+b)*.5
    quad((x,y,z),(x+r*cos(a),y,z+r*sin(a)),(x+r*cos(mid),y,z+r*sin(mid)),(x+r*cos(b),y,z+r*sin(b)),i)
  def take():
   ob=obj(town,label,geo(label,V,F,colors,ix));reflect_only(ob);return ob
  return quad,line,plate,disc,take
 _,line,rect,disk,take=shape('汴河 · 远处的屋脊与水')
 rect(0.,2.1,12.,8.,2,-2.77);rect(0.,.58,12.,1.27,1,-2.674)
 disk(.58,2.177,.219,6,-2.43)
 for j in range(97):
  x=ran(-2.58,2.91);z=ran(1.77,3.12)
  if (x-.55)**2+(z-2.17)**2>.056:disk(x,z,ran(.003,.015),rng.choice((5,6,9)),-2.52)
 for j in range(37):
  x=-3.21+j*.18;w=ran(.09,.251)
  z=ran(1.274,1.76)+(.38 if j in [7,29]else .014)
  rect(x,z-.36,w,.72,0,-2.3)
  for k in range(4):rect(x+w*(-.384+k*.246),z-.059,w*.138,ran(.019,.083),rng.choice((5,8,7,4,0)),-2.272)
  platez=z+.028
  for side in (-1,1):
   line(x, x+.39*w*side,platez+.048,platez+.016,.055,0,-2.287)
   line(x+.39*w*side,x+.76*w*side,platez+.016,platez+.032,.05,0,-2.28)
   line(x,x+.48*w*side,platez+.074,platez+.043,.009,4,-2.275)
   line(x+.48*w*side,x+.76*w*side,platez+.043,platez+.063,.011,4,-2.274)
 for k in range(261):
  x=rng.choice([-.64,.38,1.13,-1.26])+ran(-.42,.42)
  z=ran(-.46,1.23)
  rect(x,z,ran(.013,.231),ran(.005,.0215),rng.choice((1,1,1,1,2,2,2,4,7,9,0)),-2.02)
 take()
 _,line,rect,disk,take=shape('虹桥 · 金栏朱柱')
 arc=lambda x:1.426-.336*(x/1.136)**2
 for j in range(57):
  a=(j-28.5)*.041;b=a+.041
  line(a,b,arc(a),arc(b),.175,0,-1.735)
  line(a,b,arc(a),arc(b),.105,3,-1.728)
  for depth,th,m in [(-.092,.014,4),(.054,.021,4),(.089,.021,3),(.144,.017,9)]:
   line(a,b,arc(a)+depth,arc(b)+depth,th,m,-1.685)
  if j%2==1:
   line(a,a,arc(a)+.046,arc(a)+.159,.019,3,-1.67)
   disk(a,arc(a)+.174,.0163,5,-1.668)
  if j%8==4:
   line(a,a,arc(a)+.052,arc(a)+.31,.015,0,-1.658)
   line(a-.058,a+.058,arc(a)+.29,arc(a)+.29,.018,4,-1.65)
   disk(a-.044,arc(a)+.243,.034,8,-1.64);disk(a-.044,arc(a)+.24,.019,5,-1.63)
   disk(a+.042,arc(a)+.242,.033,8,-1.64);disk(a+.042,arc(a)+.239,.017,5,-1.63)
 take()
 q,_,_,_,take=shape('宫灯 · 灯芯与灯纱')
 rings=[(-.657,.242),(-.582,.261),(-.543,.281),(-.485,.355),(-.238,.478),(-.014,.518),(.199,.486),(.395,.421),(.518,.333),(.551,.258),(.6,.237)]
 for i,((za,ra),(zb,rb)) in enumerate(zip(rings,rings[1:])):
  for j in range(24):
   a=j*math.tau/24;b=a+math.tau/24
   def pt(v,z,r):return (r*cos(v),r*sin(v),z)
   hue=[0,4,8,8,9,9,8,8,4,0][i] if j%4 else [0,4,3,7,8,8,7,3,4,0][i]
   q(pt(a,za,ra),pt(a,zb,rb),pt(b,zb,rb),pt(b,za,ra),hue)
 q((-.026,0.,-.67),(.026,0.,-.67),(.027,0.,-.91),(-.028,0.,-.91),7)
 first=take()
 for j in range(41):
  if j==0:lamp=first
  else:lamp=obj(town,'花火 %02d'%j,first.data)
  reflect_only(lamp)
  if j<3:
   x,y,z,size,rise=[(-.382,-.819,1.337,.164,.545),(.347,-1.165,1.526,.127,.312),(-.063,-.547,1.314,.076,.29)][j]
  else:
   x,y,z,size,rise=ran(-2.,2.),ran(-2.1,-1.4),ran(1.328,2.5),ran(.016,.085),ran(.17,.51)
  lamp.scale=(size,size,size)
  for n in (83,101,122,139,154):
   k=(n-83.)/71
   lamp.location=(x+k*.081+.031*sin(4.*k+j),y,z+k*rise)
   lamp.rotation_euler=(.124*cos(k+j),.226*sin(k*3+j),k*.426+j)
   lamp.keyframe_insert('location',frame=n);lamp.keyframe_insert('rotation_euler',frame=n)
 # 两扇窗的位置远离瞳孔中心。倒影跟随真实角膜表面。
 _,line,rect,disk,take=shape('窗 · 眼神光')
 for i in range(2):
  for j in range(2):rect(-.631+i*.074,1.825+j*.081,.055,.068,6,-1.35)
 disk(-.819,1.796,.031,5,-1.35)
 take()
def camera(o):
 c=s.camera;c.animation_data_clear();c.data.animation_data_clear()
 dof=c.data.dof;c.data.lens=75.;c.data.sensor_fit='HORIZONTAL';c.data.sensor_width=36.
 c.data.clip_start=.0018;c.data.clip_end=80.
 dof.use_dof=True;dof.focus_object=None;dof.aperture_fstop=157.;dof.aperture_blades=9
 pt0=o.data.vertices[0].co.copy()
 for i in range(83,155):
  s.frame_set(i);bpy.context.view_layer.update()
  pt=pt0.copy()
  for k in o.data.shape_keys.key_blocks[1:]:
   pt+=(k.data[0].co-pt0)*k.value
  p=o.matrix_world@pt
  g=(i-83)/71.;press=smooth(g/.42);move=smooth((g-.402)/.61)
  span=.0303-press*.0108+move*.0103
  dist=span*c.data.lens/36.
  look=p+Vector((-.001+.0014*move,0.,-span*(.091+.056*move)))
  angle=.191-.192*smooth(g)
  c.location=look+Vector((sin(angle),-cos(angle),.052-.149*smooth(g)))*dist
  c.rotation_euler=(look-c.location).to_track_quat('-Z','Y').to_euler()
  dof.focus_distance=(c.location-p).length+.000236
  dof.aperture_fstop=125.+78.*press-70.*move
  for ob,keys in [(c,['location','rotation_euler']),(dof,['focus_distance','aperture_fstop'])]:
   for key in keys:ob.keyframe_insert(key,frame=i)
def build():
 warm();fine_detail();wetline();model=closeup(iris);reflected_town();camera(model)
 r=s.render;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=45 if preview else 100
 r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=34
 r.filepath='//试拍/虹桥倒影-';r.use_persistent_data=False;r.use_motion_blur=False
 r.fps=24;s.view_settings.exposure=-.328
 cy=s.cycles;cy.samples=int(os.getenv('SAMPLES','7' if preview else '28'))
 cy.use_adaptive_sampling=True;cy.adaptive_min_samples=4 if preview else 14
 cy.adaptive_threshold=.03;cy.use_animated_seed=False;cy.max_bounces=3;cy.glossy_bounces=2;cy.use_denoising=True;cy.sample_clamp_indirect=12.
 cy.device='CPU'
 if os.getenv('DEVICE')!='cpu':
  try:
   prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='METAL';prefs.get_devices()
   for dev in prefs.devices:dev.use=dev.type=='METAL'
   if any(dev.use for dev in prefs.devices):cy.device='GPU'
  except Exception:pass
 s.frame_set(125);bpy.context.view_layer.update()
 print('建场通过',len(s.objects),'设备',cy.device,'角膜',len(model.data.vertices),'灯市',len(town.objects),flush=True)
 return s
def take():
 build()
 if not preview:
  path=B/'瞳里.blend'
  if not path.exists():bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
  if '建场'in args:return
 output=(T/'小样')if preview else (T/'底片');output.mkdir(exist_ok=True,parents=True)
 seq=[120,144,85,94,106,135] if preview else list(range(83,155))
 if os.getenv('PICK'):seq=list(map(int,os.getenv('PICK').split(',')))
 for f in seq:
  path=output/('%04d.png'%f)
  if path.exists() and not preview:continue
  tick=time.monotonic();tmp=output/('_%04d.png'%f)
  s.frame_set(f);s.render.filepath=str(tmp);bpy.ops.render.render(write_still=True)
  assert tmp.stat().st_size>8000
  tmp.replace(path);print('瞳里',f,round(time.monotonic()-tick,3),flush=True)
if __name__=='__main__':take()
