"""摄影棚中的木构、纸灯、瓷器、绢伞与空气。
尺寸以米计。小花和织物的内部构造部分以毫米计。"""
from lens import *
from score import cuts
from mathutils import Euler
from petals import basis
def XYZ(*co):return co
def mm(x,y,z):return (x*.001,y*.001,z*.001)
def ramp(a,b,x):return clamp((x-a)/(b-a))
def easing(x):return .5-.5*cos(pi*clamp(x))
def step(x):return x*x*x*(10.+x*(-15.+6.*x)) if 0<x<1 else clamp(x)
def bell(a,b,c,d,t):return sm(a,b,t)*sm(d,c,t)
def blink(t,*times):return sum(bell(q-.10,q-.012,q+.027,q+.152,t) for q in times)
X=V((1.,0.,0.));Y=V((0.,1.,0.));Z=V((0.,0.,1.))
def vec(co):return co.copy() if type(co) is V else V(co)
def turn_z(theta,x,y):return V((cos(theta)*x-sin(theta)*y,sin(theta)*x+cos(theta)*y,0.))
def grain(m,color=0x472219,axis=0,scale=1.):
 if m.get('grain'):return m
 m['grain']=True;t=m.node_tree;n=t.nodes;L=t.links.new;bs=n['Principled BSDF']
 uv=n.new('ShaderNodeTexCoord');uv.location=(-1140,140)
 d=n.new('ShaderNodeVectorMath');d.operation='MULTIPLY';d.location=(-948,140)
 s=[53.*scale,53.*scale,53.*scale];s[axis]=4.33*scale
 d.inputs[1].default_value=s;L(uv.outputs['Object'],d.inputs[0])
 nz=n.new('ShaderNodeTexNoise');nz.location=(-714,110)
 for k,a in [('Scale',1.21),('Detail',4.2),('Roughness',.57),('Distortion',.77)]:nz.inputs[k].default_value=a
 L(d.outputs[0],nz.inputs[0]);c=V(hexv(color))
 ar=n.new('ShaderNodeValToRGB');ar.location=(-530,280);v=ar.color_ramp
 for p,r in [(v.elements[0],.32),(v.elements[1],.68)]:p.position=r;p.color=(*[q*(.37 if r==.32 else 1.69) for q in c],1)
 L(nz.outputs[0],ar.inputs[0]);L(ar.outputs[0],bs.inputs['Base Color'])
 bn=n.new('ShaderNodeBump');bn.location=(-50,-160);bn.inputs['Strength'].default_value=.33;bn.inputs['Distance'].default_value=.0016/scale
 L(nz.outputs[0],bn.inputs['Height']);L(bn.outputs[0],bs.inputs['Normal']);return m
def silk(m,axis=1,scale=563,amount=.174,dist=.00012):
 if m.get('reb'):return m
 m['reb']=True
 t=m.node_tree;n=t.nodes;L=t.links.new;bs=n['Principled BSDF']
 uv=n.new('ShaderNodeTexCoord');uv.location=(-1405,-277)
 prod=n.new('ShaderNodeMath');prod.operation='MULTIPLY';prod.location=(-515,-227)
 for j,ax in enumerate([0,axis]):
  w=n.new('ShaderNodeTexWave');w.location=(-1096+j*265,-334)
  w.wave_type='BANDS';w.bands_direction='XYZ'[ax]
  w.inputs['Scale'].default_value=scale*(1.18 if j else 1.);w.inputs['Distortion'].default_value=.94;w.inputs['Detail Scale'].default_value=.019
  L(uv.outputs['Object'],w.inputs['Vector']);L(w.outputs['Fac'],prod.inputs[j])
 bn=n.new('ShaderNodeBump');bn.location=(-83,-228);bn.inputs['Strength'].default_value=amount;bn.inputs['Distance'].default_value=dist
 L(prod.outputs[0],bn.inputs['Height']);L(bn.outputs[0],bs.inputs['Normal'])
 return m
def paint(name,base=.48,s=.22,metal=0,shine=0,velvet=0,bump=0,scale=470,emit=0):
 return mat(name,rough=base,spec=s,dye=True,metal=metal,coat=shine,velvet=velvet,bump=bump,scale=scale,unlit=emit)
def curve(fn,n=10):return [fn(j/n) for j in range(n+1)]
def revolve(q,c,profile,tone=None,n=48,axis=Z,twist=None,flip=False,a0=0.,a1=TAU):
 # 轮廓沿局部 z 轴排列，半径在前。
 p=V(c);w=V(axis).normalized();u=Y.cross(w) if abs(w.y)<.91 else w.cross(X);u.normalize();v=w.cross(u)
 closed=abs(a1-a0-TAU)<.00001
 last=None
 for i,pair in enumerate(profile):
  r,z=pair[:2];new=[]
  for j in range(n+int(not closed)):
   a=a0+(a1-a0)*j/n
   d=(u*cos(a)+v*sin(a))
   pp=p+w*z+d*r
   if twist:pp=twist(pp,i,a,r,z,d)
   cc=tone(i,a) if callable(tone) else tone
   new.append(q.pt(pp,None,cc))
  if last:q.join(last,new,closed,flip)
  last=new
def rim(q,center,R,d,c=None,k=44,m=7,axis=Z):
 revolve(q,center,[(R+d*cos(a*TAU/m),d*sin(a*TAU/m)) for a in range(m+1)],c,k,axis)
def rod(q,a,b,r,c=None,m=9,upper=None,caps=True):
 a,b=V(a),V(b);h=(b-a).length
 if h<1e-6:return
 u=upper if upper!=None else r
 pts=[(r,0.),(u,h)]
 if caps:pts=[(.001*r,0),(r*.984,0),(r,.0001*h),(u,.9999*h),(u*.984,h),(.0005*u,h)]
 revolve(q,a,pts,c,m,b-a)
def slab(q,a,b,d,w,c=None,vertical=Z):
 # x方向为梁长, y,z为实际宽高
 a,b=V(a),V(b);n=(b-a).normalized();v=V(vertical)
 if abs(v.dot(n))>.999:v=X if abs(n.x)<.94 else Y
 y=v.cross(n).normalized()*d*.5;z=n.cross(y).normalized()*w*.5
 cube(q,(a+b)*.5,(b-a)*.5,y,z,c)
def cube(q,c,x,y,z,tone=None):
 c=V(c);xx=V((x,0,0)) if type(x) in (int,float) else V(x)
 yy=V((0,y,0)) if type(y) in (int,float) else V(y)
 zz=V((0,0,z)) if type(z) in (int,float) else V(z)
 base=len(q.x)
 for a in [-zz,zz]:
  for b in [-xx-yy,xx-yy,xx+yy,-xx+yy]:q.pt(c+a+b,None,tone)
 for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
  q.faces.append(tuple(base+i for i in face))
def panel(q,c,size,tone=None,theta=0.,r=None):
 x,y,z=size
 if r!=None:cube(q,c,r@(X*(x*.5)),r@(Y*(y*.5)),r@(Z*(z*.5)),tone)
 elif not theta:cube(q,c,x*.5,y*.5,z*.5,tone)
 else:cube(q,c,turn_z(theta,x*.5,0),turn_z(theta,0,y*.5),z*.5,tone)
def finish(q,flat=False,bevel=0.,seg=2):
 o=q.done()
 if not o:return None
 if flat:o.data.polygons.foreach_set('use_smooth',np.zeros(len(o.data.polygons),bool))
 if bevel:
  b=o.modifiers.new('边缘磨损','BEVEL');b.width=bevel;b.segments=seg;b.limit_method='ANGLE';b.harden_normals=True
  b.use_clamp_overlap=False
  if hasattr(b,'miter_outer'):b.miter_outer='MITER_ARC'
  n=o.modifiers.new('面法线','WEIGHTED_NORMAL');n.keep_sharp=True
 return o
def vis(o,shadow=False,diffuse=False,glossy=True,only=False):
 if o is None:return
 o.visible_shadow=shadow;o.visible_diffuse=diffuse;o.visible_glossy=glossy and not only
 o.visible_transmission=not only;o.visible_volume_scatter=False
 return o
def lightmat(name,tone=0xffffff,strength=1,dye=False,image=None):
 if name in bpy.data.materials:return bpy.data.materials[name]
 m=mat(name,tone);tree=m.node_tree;L=tree.links.new;n=tree.nodes
 out=n['Material Output'];n.remove(n['Principled BSDF'])
 em=n.new('ShaderNodeEmission');em.inputs[0].default_value=(*hexv(tone),1);em.inputs[1].default_value=strength
 em.location=(265,10);L(em.outputs[0],out.inputs[0]);m.cycles.emission_sampling='NONE'
 if dye:
  vc=n.new('ShaderNodeVertexColor');vc.layer_name='釉色'
  vc.location=(-30,18);L(vc.outputs[0],em.inputs[0])
 if image:
  tx=n.new('ShaderNodeTexImage');tx.image=ref(image);tx.extension='EXTEND';tx.interpolation='Cubic'
  tx.location=(-145,6);L(tx.outputs[0],em.inputs[0])
 return m
def item(q,origin,rot=None,scale=None):
 o=q.copy();o.data=q.data;o.animation_data_clear()
 q.users_collection[0].objects.link(o)
 if scale:o.scale=(scale,)*3 if type(scale) in [float,int] else scale
 o.location=origin
 if rot!=None:o.rotation_euler=rot
 return o
def rooted(q,p):q.parent=p;return q
def go(o,fr,loc=None,angles=None,resize=None):
 if loc!=None:o.location=loc;kf(o,'location',fr)
 if angles!=None:o.rotation_euler=angles;kf(o,'rotation_euler',fr)
 if resize!=None:o.scale=resize if hasattr(resize,'__len__') else (resize,)*3;kf(o,'scale',fr)
 return o
def petalform(q,style=0,s=.019):
 c=[(0x842923,0xe74d31,0xffb892),(0xc28059,0xfbd6a7,0xfff4c9),(0x7a0b24,0xe32d3c,0xff9981),(0xaf3b3d,0xff9077,0xffd8b0)][style]
 a,b,d=[V(hexv(x)) for x in c]
 def blade(u,v):
  x=(u-.5)*2.;w=.635*(.11+sin(v**1.45*pi)**.52)
  y=(v-.5)*2.
  p=V((x*w+.118*y,y-.13*x*x*v+.032*cos(9*x)+.022*cos(16*x-y),.19*x*x+.31*y**2-.135*x+.134*x*y+.038*sin(9*x)*v*v+.091*cos(4*y)*x))
  c=a.lerp(b,sm(.01,.72,v)).lerp(d,.712*sm(.43,1.01,v)+.13*x*x)*(.99+.071*sin(32*x+y*1.3)+.026*cos(62*x))
  return p*s,None,c
 q.grid(blade,14,13)
def drifting(col,framecount,seed=914,bounds=((-1,-1,0),(1,1,2.2)),count=72,direction=(.094,.015,.063),hue=0xffc461,wind=0.,sc=.001,glow=4.,petals=False,base=None):
 rng=random.Random(seed);rr=rng.uniform
 pts=empty('风 · 落英' if petals else '风 · 金色微尘',base,col)
 refs=[];moves=[]
 f=framecount/24.
 for j in range(count):
  k=rng.randint(0,3) if petals else 0
  if k>=len(refs):k=len(refs)
  if k==len(refs):
   if petals:
    q=Batch('海棠 · 落瓣',paint('绢花散瓣',.44,.26,velvet=.09,emit=.081),XYZ,pts,col);petalform(q,k,1.)
    o=q.done()
   else:
    q=Batch('浮光',lightmat('金粉'+str(hue)+'x'+str(glow),hue,glow),XYZ,pts,col)
    q.glob((0,0,0),(1.,1.,1.),6,4);o=vis(q.done())
   refs.append(o)
  else:o=item(refs[k],(0.,0.,0.))
  x,y,z=[rr(a,b) for a,b in zip(*bounds)];speed=rr(.48,1.23)
  offset=rr(-pi,pi);a=rr(-pi,pi);s=sc*rr(.48,1.38)
  v=V(direction)*speed;w=rr(1.41,3.11)
  for fr in sorted(set([1,framecount]+list(range(7,framecount,8)))):
   t=(fr-1)/24.-.5*f
   u=V((x,y,z))+v*t+(V((sin(t*w+offset),.68*cos(.96*t*w+offset),cos(1.34*t*w+offset)))*wind)
   rot=(offset+t*w,a-.77*t*w,t*2.33+offset) if petals else None
   shimmer=1. if petals else .59+.44*sin(a+t*2.14)+.12*cos(t*7.12+a)
   go(o,fr,u,rot,max(.07,shimmer)*s)
  moves.append(o)
 return pts,moves
def shotsetup(i):
 x=cuts[i];S=setup('花过虹桥 · '+x['slug'],x['samples'])
 S.frame_start=1;S.frame_end=x['frames']
 S.timeline_markers.new(x['cue'],frame=1)
 S['帧号偏移']=x['start'];S['美术']=x['stage']
 c=coll('主摄影机 · '+x['slug']);cam=camera(c)
 return S,x['frames'],c,cam
def record(S,i,test=None):
 x=cuts[i]
 if os.getenv('PUBLISH'):os.environ['SAVE']=x['scene']
 if os.getenv('TEST'):
  if os.getenv('TEST')=='T':test=[1,round(.22*x['frames']),round(.5*x['frames']),round(.77*x['frames']),x['frames']]
  else:test=[1,round(x['frames']*.5),x['frames']]
 inspect(S,'S%02d-'%i,test or [1])
def every_frame(N):
 for f in range(1,N+1):
  u=(f-1)/(N-1);t=(f-1)/24
  yield f,t,u,.28*u+.72*easing(u)
def anyshot(program):
 arg=sys.argv[sys.argv.index('--')+1]
 for num in arg.split(','):program(int(num))

def misting(groups,depth,colour,strength=1.,floor=0.0,limit=.874):
 # 气氛透视。指数曲线跟相机距离关联，既保留门前暗部也让屋脊退入薄雾。
 for group in groups:
  for ob in group.all_objects:
   if ob.type!='MESH':continue
   for m in ob.data.materials:
    if not m or not m.use_nodes or m.get('haze'):continue
    if m.name.startswith(('远天','远市','金粉','晴空','风幡','烛火','檐下灯色')):continue
    m['haze']=True
    nt=m.node_tree;nodes=nt.nodes;L=nt.links.new;out=nodes['Material Output']
    old=out.inputs['Surface'].links[0];previous=old.from_socket;nt.links.remove(old)
    base=out.location.copy();out.location.x+=810.
    def node(a,k,d):
     u=nodes.new('ShaderNode'+a);u.location=(base.x+k,base.y+d);return u
    def math(a,b,c,x,y):
     u=node('Math',x,y);u.operation=a
     for j,v in enumerate([b,c]):
      if isinstance(v,bpy.types.NodeSocket):L(v,u.inputs[j])
      else:u.inputs[j].default_value=v
     return u.outputs[0]
    cam=node('CameraData',-124,-492)
    x=math('SUBTRACT',cam.outputs['View Distance'],floor,51,-532)
    z=math('MULTIPLY',x,-1./depth,224,-531)
    exp0=math('EXPONENT',z,1.,394,-521)
    f=math('SUBTRACT',1.,exp0,569,-524)
    val=math('MINIMUM',f,limit,563,-318)
    v=node('Emission',190,-197)
    v.inputs[0].default_value=(*hexv(colour),1.);v.inputs[1].default_value=strength
    cm=node('MixShader',624,10)
    L(val,cm.inputs[0]);L(previous,cm.inputs[1]);L(v.outputs[0],cm.inputs[2]);L(cm.outputs[0],out.inputs[0])
    m.cycles.emission_sampling='NONE'
