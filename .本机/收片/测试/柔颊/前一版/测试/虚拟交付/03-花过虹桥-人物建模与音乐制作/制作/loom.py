"""汴河 · 曲面工具。局部坐标 x 向画面右，d 朝镜头，v 朝下。转成 Blender 后一单位是一米。"""
import bpy, math, os, json, sys, array, time
import numpy as np
from mathutils import Vector as V, Quaternion, Matrix
from pathlib import Path
from math import sin,cos,sqrt,atan2,asin,acos,pi,exp,radians,floor
H=Path(__file__).resolve().parent.parent
P=H/'设定'
TAU=2*pi
def clamp(v,a=0.,b=1.):return max(a,min(b,v))
def sm(a,b,v):
 t=clamp((v-a)/(b-a));return t*t*(3.-2.*t)
def g(x,y=0.):return exp(-x*x-y*y)
def mix(a,b,t):return a*(1-t)+b*t
class Curve:
 def __init__(self,keys):
  from bisect import bisect_right
  self.bs=bisect_right
  self.t=[k[0] for k in keys]
  self.keys=keys
  self.co=[]
  for i in range(len(keys)-1):
   a,b,c,d=keys[max(0,i-1)],keys[i],keys[i+1],keys[min(len(keys)-1,i+2)]
   h=c[0]-b[0]
   self.co.append([(b[k], c[k], (c[k]-a[k])*h/(c[0]-a[0]),(d[k]-b[k])*h/(d[0]-b[0])) for k in range(1,len(a))])
 def __call__(self,t):
  if t<=self.t[0]:return self.keys[0][1:]
  if t>=self.t[-1]:return self.keys[-1][1:]
  i=self.bs(self.t,t)-1;x=(t-self.t[i])/(self.t[i+1]-self.t[i]);a=x*x*(3.-2.*x);b=x*(1.-x)*(1.-x);c=x*x*(x-1.)
  return [L+(R-L)*a+M*b+N*c for L,R,M,N in self.co[i]]
def hexv(x):
 if type(x)==int:
  return tuple((i/255/12.92 if i/255 <.04045 else ((i/255+.055)/1.055)**2.4) for i in [(x>>16)&255,(x>>8)&255,x&255])
 return tuple(x[:3])
def coll(name):
 c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c);return c
def empty(name,par,col,location=(0,0,0)):
 ob=bpy.data.objects.new(name,None);col.objects.link(ob);ob.parent=par;ob.empty_display_size=.028;ob.location=location;return ob
def ref(key):
 file=next(P.glob(f'{key:02d}-*.png'));img=bpy.data.images.load(str(file),check_existing=True)
 if not img.packed_file:img.pack()
 return img
def mat(name,color=0xffffff,rough=.5,spec=.28,src=None,skin=False,dual=False,dye=False,gain=1.,metal=0,bump=0,scale=1050,coat=0,velvet=0,unlit=0):
 if name in bpy.data.materials:return bpy.data.materials[name]
 m=bpy.data.materials.new(name);m.use_nodes=True
 m.diffuse_color=(*hexv(color),1);m['ink']=list(hexv(color));m['source']=int(src or 0);m['gain']=float(gain);m['kind']=2 if skin else 1 if dye else 3 if metal>.2 else 4 if coat else 5 if velvet else 0
 t=m.node_tree;n=t.nodes;L=t.links.new;bs=n.get('Principled BSDF');bs.location=(300,260);n.get('Material Output').location=(610,260)
 def new(nt,x,y):
  node=n.new('ShaderNode'+nt);node.location=(x,y);return node
 for k,val in [('Roughness',rough),('Metallic',metal),('Specular IOR Level',spec),('Coat Weight',coat),('Coat Roughness',.144),('Sheen Weight',velvet)]:bs.inputs[k].default_value=val
 bs.inputs['Base Color'].default_value=(*hexv(color),1)
 if skin:
  bs.inputs['Subsurface Weight'].default_value=.105;bs.inputs['Subsurface Scale'].default_value=.0021
  bs.inputs['Subsurface Radius'].default_value=(1.,.46,.24)
 def tex(uv,y):
  inp=new('UVMap',-1100,y);inp.uv_map=uv
  a=new('TexImage',-886,y);a.image=ref(src);a.interpolation='Cubic';a.extension='EXTEND';L(inp.outputs['UV'],a.inputs['Vector']);return a.outputs['Color']
 def mul(l,r,v,mode='MULTIPLY',x=-210,y=280):
  node=new('MixRGB',x,y);node.blend_type=mode
  for elem,val in zip(node.inputs,[v,l,r]):
   if isinstance(val,bpy.types.NodeSocket):L(val,elem)
   else:elem.default_value=val
  return node.outputs[0]
 out=None
 if src:
  out=tex('正面',480)
  if dual:
   val=new('Attribute',-579,610);val.attribute_name='转面'
   out=mul(out,tex('侧面',193),val.outputs['Fac'],'MIX',-410,401)
 if dye:
  c=new('VertexColor',-561,-50);c.layer_name='釉色'
  out=mul(out,c.outputs[0],1.,x=-164,y=373) if out else c.outputs[0]
 if out:
  if gain!=1.:out=mul(out,(gain,gain,gain,1),1.,x=28,y=404)
  L(out,bs.inputs['Base Color'])
  if unlit:
   L(out,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=unlit
 if bump:
  xyz=new('TexCoord',-1000,-285)
  noise=new('TexNoise',-747,-285);noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=3.5;noise.inputs['Roughness'].default_value=.62
  L(xyz.outputs['Object'],noise.inputs['Vector'])
  bn=new('Bump',-15,-123);bn.inputs['Strength'].default_value=.26;bn.inputs['Distance'].default_value=bump
  L(noise.outputs['Fac'],bn.inputs['Height']);L(bn.outputs['Normal'],bs.inputs['Normal'])
 return m
def attr(mesh,name,d,kind='FLOAT',key='value'):
 v=mesh.attributes.new(name,kind,'POINT')
 v.data.foreach_set(key,np.asarray(d,dtype='float32').reshape(-1))
class Batch:
 def __init__(self,name,m,world,parent,col):
  self.name=name;self.mat=m;self.world=world;self.par=parent;self.col=col;self.x=[];self.faces=[];self.uv=[];self.colour=[];self.keys={}
 def pt(self,co,uv=None,c=None,keys=None):
  idx=len(self.x);self.x.append(self.world(*co))
  if uv is not None:self.uv.append(uv)
  if c is not None:self.colour.append((*hexv(c),1))
  if keys:
   for k,v in keys.items():self.keys.setdefault(k,{})[idx]=self.world(*v)
  return idx
 def join(self,a,b,closed=False,reverse=False):
  z=len(a)
  for i in range(z if closed else z-1):
   j=(i+1)%z;f=(a[i],a[j],b[j],b[i])
   self.faces.append(f[::-1] if reverse else f)
 def grid(self,fn,n,m,closed=False,reverse=False):
  prev=None
  for j in range(m+1):
   row=[]
   for i in range(n+(not closed)):
    res=fn(i/n,j/m)
    row.append(self.pt(*res) if hasattr(res[0],'__len__') else self.pt(res))
   if prev:self.join(prev,row,closed,reverse)
   prev=row
 def glob(self,pos,rad,n=32,m=20,ang=0,col=None,uv=None):
  def point(t,s):
   a=TAU*t;p=(s-.5)*(pi-.0004)
   x=rad[0]*sin(a)*cos(p);v=rad[2]*sin(p);d=rad[1]*cos(a)*cos(p)
   p=(pos[0]+x*cos(ang)-v*sin(ang),pos[1]+d,pos[2]+v*cos(ang)+x*sin(ang))
   return (p,uv(p) if uv else None,col)
  self.grid(point,n,m,True,True)
 def wire(self,fn,size,n=18,k=6,c=None,kf=None):
  prev=None;normal=None
  for j in range(n+1):
   t=j/n;p=V(fn(t));r=size(t) if callable(size) else size
   tangent=(V(fn(min(1,t+.002)))-V(fn(max(0.,t-.002)))).normalized()
   if normal is None:normal=V((0.,1.,0.)) if abs(tangent.y)<.89 else V((1.,0.,0.))
   side=tangent.cross(normal).normalized();normal=side.cross(tangent).normalized()
   a=normal*max(.001,r);b=side*max(.001,r)
   row=[]
   for i in range(k):
    u=TAU*i/k;dv=a*cos(u)+b*sin(u);q=p+dv
    keys={key:V(f(t))+dv for key,f in kf.items()} if kf else None
    row.append(self.pt(q,None,c(t) if callable(c) else c,keys))
   if prev:self.join(prev,row,True)
   prev=row
 def line(self,pts,size,n=20,k=6,c=None):
  self.wire(bezier(pts),size,n,k,c)
 def done(self,sub=0):
  if not self.x:return None
  me=bpy.data.meshes.new(self.name)
  me.from_pydata(self.x,[],self.faces);me.update();me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool))
  ob=bpy.data.objects.new(self.name,me);self.col.objects.link(ob);ob.parent=self.par;me.materials.append(self.mat)
  if self.uv:
   assert len(self.uv)==len(self.x),(self.name,len(self.uv),len(self.x))
   uv=np.array(self.uv,dtype=np.float32);idx=np.empty(len(me.loops),dtype=np.int32);me.loops.foreach_get('vertex_index',idx)
   for i,label in enumerate(['正面','侧面'] if uv.shape[1]>=5 else ['正面']):
    l=me.uv_layers.new(name=label);l.data.foreach_set('uv',uv[idx,2*i:2*i+2].flatten())
   if uv.shape[1]>=5:attr(me,'转面',uv[:,4])
  if self.colour:
   assert len(self.colour)==len(self.x),(self.name,len(self.x),len(self.colour))
   l=me.color_attributes.new(name='釉色',type='FLOAT_COLOR',domain='POINT')
   l.data.foreach_set('color',np.array(self.colour,dtype='float32').flatten())
  if self.keys:
   ob.shape_key_add(name='原形')
   for k,d in self.keys.items():
    v=ob.shape_key_add(name=k,from_mix=False);v.value=0.
    for i,co in d.items():v.data[i].co=co
  if sub:
   z=ob.modifiers.new('圆润轮廓','SUBSURF');z.render_levels=z.levels=sub
  return ob
def bezier(pts):
 a=[V(p) for p in pts]
 def fn(t):
  u=1-t
  if len(a)==2:return u*a[0]+t*a[-1]
  if len(a)==3:return a[0]*(u*u)+a[1]*(2*t*u)+a[2]*(t*t)
  return a[0]*(u**3)+a[1]*(3*u*u*t)+a[2]*(3*t*t*u)+a[3]*(t**3)
 return fn
