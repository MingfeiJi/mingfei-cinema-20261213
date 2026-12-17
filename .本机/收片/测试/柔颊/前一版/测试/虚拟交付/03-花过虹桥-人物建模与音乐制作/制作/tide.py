"""汴水。波列和回流直接改变网格高度，近景桨叶的水花与入水点同步。"""
from stage import *
import random
def watertone(night=False,close=False,warm=False):
 tag='月影' if night else '日影'
 name='汴水 · '+tag+(' · 近' if close else '')+(' · 晚' if warm else '')
 if name in bpy.data.materials:return bpy.data.materials[name]
 tone=0x0c2831 if night else 0x245259 if not warm else 0x1e4851
 m=mat(name,tone,.164 if not close else .124,.534,coat=.348)
 n=m.node_tree.nodes;L=m.node_tree.links.new
 bs=n['Principled BSDF'];bs.inputs['IOR'].default_value=1.344
 bs.inputs['Coat Roughness'].default_value=.083 if close else .118
 def node(a,x,y):
  v=n.new('ShaderNode'+a);v.location=(x,y);return v
 tc=node('TexCoord',-1311,0)
 scale=node('VectorMath',-1077,41);scale.operation='MULTIPLY';scale.inputs[1].default_value=(1.18,3.18,1.54) if close else (1.13,2.814,1.1);L(tc.outputs['Object'],scale.inputs[0])
 # 细风纹是对粗波的叠加，W 缓动，使小高光也在水上游走。
 noises=[]
 for j,fr in enumerate([7.41 if close else 2.33,35.6 if close else 12.41]):
  nz=node('TexNoise',-851+j*207,331-j*354)
  nz.noise_dimensions='4D';nz.inputs['Scale'].default_value=fr;nz.inputs['Detail'].default_value=2.76 if not j else 1.82;nz.inputs['Roughness'].default_value=.54
  L(scale.outputs[0],nz.inputs['Vector'])
  for f in [1,globalsc().frame_end]:
   nz.inputs['W'].default_value=.172+j*13.41+f*(.0117 if j else .00844)
   kf(nz.inputs['W'],'default_value',f)
  noises.append(nz)
 mix0=node('MixRGB',-382,-71);mix0.inputs[0].default_value=.278;L(noises[0].outputs[0],mix0.inputs[1]);L(noises[1].outputs[0],mix0.inputs[2])
 bn=node('Bump',-104,-23);bn.inputs['Strength'].default_value=.29 if close else .511;bn.inputs['Distance'].default_value=.0086 if close else .0394
 L(mix0.outputs[0],bn.inputs['Height']);L(bn.outputs[0],bs.inputs['Normal']);L(bn.outputs[0],bs.inputs['Coat Normal'])
 ramp=node('ShaderNodeValToRGB'.replace('ShaderNode',''),-178,371);c=V(hexv(tone))
 ramp.color_ramp.elements[0].position=.181;ramp.color_ramp.elements[0].color=(*(.58*c),1.)
 ramp.color_ramp.elements[1].position=.881;ramp.color_ramp.elements[1].color=(*(1.27*c),1.)
 L(noises[0].outputs[0],ramp.inputs[0]);L(ramp.outputs[0],bs.inputs['Base Color'])
 return m
def flow(col,N,night=False,close=False,center=(0.,0.,0.),width=38.,length=146.,warm=False,angle=.0,density=1.,seed=3):
 q=Batch('波列 · 水面',watertone(night,close,warm),XYZ,None,col)
 # 用解析形式生成三个深水波列，每列分别存正弦和余弦的位移。表面不产生跳帧。
 w=width;h=length
 nx,ny=(int(142*density),int(164*density)) if close else (int(162*density),int(306*density))
 x,y=np.meshgrid(np.linspace(-.5*w,.5*w,nx+1),np.linspace(-.5*h,.5*h,ny+1))
 if not close:
  y*=.46+.54*np.abs(y/(h*.5))**.974
 xx=x*cos(angle)-y*sin(angle)+center[0];yy=x*sin(angle)+y*cos(angle)+center[1];zz=np.zeros_like(xx)+center[2]
 q.x=list(zip(xx.flatten(),yy.flatten(),zz.flatten()))
 for k in range(ny):
  off=(nx+1)*k
  q.faces.extend((i,i+1,i+nx+2,i+nx+1) for i in range(off,off+nx))
 obj=q.done();orig=obj.shape_key_add(name='水平面')
 co=np.array(q.x,'f');xx=xx.ravel();yy=yy.ravel()
 for k,(theta,wave,amp,shift) in enumerate([(1.319,3.437,.019,.41),(1.975,1.36,.014,1.38),(.77,1.91,.0091,3.256)]):
  if close:wave*=.186;amp*=.198
  phase=(xx*cos(theta)+yy*sin(theta))*TAU/wave+shift+.6*np.cos(.71*xx+.49*yy+k)
  for j in range(2):
   key=obj.shape_key_add(name=['南风','岸边回流','交叉水纹'][k]+('乙' if j else '甲'),from_mix=False)
   key.slider_min=-1.
   p=co.copy();p[:,2]+=(amp*np.sin(phase+j*pi*.5)).astype('f')
   key.data.foreach_set('co',p.flatten())
   for f in sorted(set(range(1,N+1,3))|{N}):
    key.value=cos(j*pi*.5+(f-1)/24.*sqrt(9.81*TAU/wave)*(.574 if close else .919));kf(key,'value',f)
 return obj
def splash(col,N,coord,seed=182,n=43,strength=.3,emit=.01,offset=0.0,start=0.,stop=None,parent=None):
 # 坐标系跟随桨叶/船头，水平速度与重力位移分开。
 rng=random.Random(seed);rr=rng.uniform
 m=mat('水滴 · 逆光',0xc1deca,.12,.478,coat=.471)
 if not m.get('splash'):
  bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Transmission Weight'].default_value=.396
  bs.inputs['Emission Color'].default_value=(*hexv(0xf8da9d),1.);bs.inputs['Emission Strength'].default_value=emit;m['splash']=True
 end=N/24 if stop is None else stop
 def get(x):return V(coord(x)) if callable(coord) else V(coord)
 for j in range(n):
  b=rr(start,end);d=rr(.31,.81)*sqrt(strength)
  p=get(b)
  w=rr(.006,.033)*strength;angle=rr(0,TAU)
  q=Batch('溅起 · 水珠',m,XYZ,parent,col);q.glob((0.,0.,0.),(w,w,w*rr(1.2,2.3)),7,5);o=q.done()
  velocity=V((cos(angle),sin(angle),0))*rr(.491,1.711)*strength
  tm=(b+offset)*24.+1
  for f in [max(1,int(tm)-2),max(1,int(tm))]:go(o,f,p,resize=.0001)
  for s in range(7):
   u=s/6.;v=d*u
   pos=p+velocity*v+Z*(.5*9.81*d*d*u*(1.-u))
   go(o,tm+d*24.*u,pos,(u*1.3,angle,.0),.012+.911*sin(pi*u)**.238)
  go(o,tm+d*24.+1.,p+velocity*d-Z*.016,resize=.0001)
def bowwave(col,p,N,length=7.43,width=1.622,root=None,night=False,seed=49):
 # 波前从艏柱散到两舷，碎屑沿船身向后运动。
 r=random.Random(seed);rr=r.uniform
 sea=paint('碎浪 · 透白',.296,.34,shine=.079,emit=.052)
 trail=empty('航迹',root,col,p)
 flakes=Batch('艏浪',sea,XYZ,trail,col)
 for sign in [-1,1]:
  def path(s,q):
   x=width*(.156+1.18*sin(min(1.,s*2.17)*1.39)**.764+.48*s)+q*(.18+.49*s)
   z=.013+.036*sin(pi*s)*(.716-.43*q)+.031*sin(14.4*s+q*3.15)*q
   return V((sign*x,length*s-.03,z))
  # 真实连续的艏涌，白色只出现在陡峭的峰顶，波背映出天空。
  curl=Batch('从船头向后展开的波脊',watertone(night,False,True),XYZ,trail,col)
  def crest(u,t):
   s=u;w=t*2.-.77
   p=path(s,w)
   f=.963-.611*s
   k=174*s+2.86*t+.63*sin(s*62.+t)
   p.z=f*(.14*g(2.77*w)+.039*g(5.*(w-.89))-.054+.028*sin(k*.418)*cos(23*t))
   p.x+=sign*(.038*cos(s*83+1.85*t)+.013*sin(36*t+s*162.))
   amp=.038*f
   return p,None,None,{'回涌':p+V((0.,amp*1.4*sin(k),amp*cos(k))),'散开':p+V((.023*cos(k),.027*cos(k),.044*f*sin(k)))}
  curl.grid(crest,199,29,False,sign>0)
  co=curl.done()
  for j,key in enumerate(list(co.data.shape_keys.key_blocks)[1:]):
   key.slider_min=-1.
   for fr in sorted(set(range(1,N,2))|{N}):
    key.value=sin(fr*.536+j*pi*.5);kf(key,'value',fr)
  for j in range(2193):
   a=rr(0.,1.);b=rr(-.97,.97);v=path(a,b)
   size=rr(.005,.041)*(.33+.7*(1.-a))
   v.z+=.058*g(b*4.21)*(.93-.62*a)
   tone=V(hexv(r.choice([0xa9c6b3,0xb6ae82,0x8da194,0xe8ead2])))*(.271 if night else rr(.231,.68))
   def foam(u,t):
    q=(2*t-1.)
    k=V((sign*((u-.5)*1.36*sqrt(max(.0,1.001-q*q))+.41*q)*size,1.477*q*size,.66*size*max(0.,sin(pi*t))*sin(u*pi)))
    loc=v+k;off=loc+V((.024*cos(a*70+q),0.,.065*sin(b*61.+a*38)))
    off2=loc+V((.024*sin(a*34+q),0.,.047*cos(b*67+a*38.)))
    return loc,None,tone,{'花碎':off,'浪退':off2}
   flakes.grid(foam,2,3)
 o=flakes.done()
 for j,key in enumerate(list(o.data.shape_keys.key_blocks)[1:]):
  key.slider_min=-1.
  for fr in sorted(set(range(1,N,3))|{N}):
   key.value=sin(fr*.247+j*pi*.5);kf(key,'value',fr)
 return trail
def ripple(col,N,center,rad=1.,speed=.87,delay=.0,strength=.07,parent=None,glow=0.,steps=4,seed=8):
 # 点水后沿水平面扩散的圆波。到达岸边之前逐渐消失。
 m=paint('水上环纹'+str(glow),.163,.57,shine=.394,emit=glow)
 for j in range(steps):
  q=Batch('涟漪 · 第'+str(j+1)+'环',m,XYZ,parent,col)
  def ring(u,t):
   a=TAU*u;r=1.+.119*(t-.5)+.01*sin(9*a+2*j)
   h=.5+.46*cos(17*a+2.61*j)*cos(51*a+3.21*j)
   z=-.064+.095*max(0.,sin(t*pi))**.46
   c=V(hexv(0xe3b066 if glow>.1 else 0x91ae97))*(.18+.713*h)
   return (r*cos(a),r*sin(a),z),None,c
  q.grid(ring,154,9,True,True)
  o=q.done()
  for f,t,u,e in every_frame(N):
   dt=t-delay-.194*j
   alpha=sm(.0,.119,dt)*sm(1.76,1.04,dt)
   s=max(.0001,rad*dt*speed)
   go(o,f,V(center)+Z*(-.006-.057*(1.-alpha)),resize=(s,s,strength*alpha+1e-4))
def lensgold(col,N,center=(0,0,0),width=5.,length=24.,n=571,seed=47,d=1.,power=3.,tone=0xffcc77):
 # 稀疏的水面日光。随波面法线，亮点只出现一小会儿。
 r=random.Random(seed);rr=r.uniform
 q=Batch('反照 · 片金',lightmat('水光 · '+str(tone)+'x'+str(power),strength=power,dye=True),XYZ,None,col)
 for j in range(n):
  y=rr(-.5,.5)*length;x=r.gauss(.0,width*.27)*(.46+.54*abs(y/length))
  origin=V(center)+V((x,y,.0));size=rr(.008,.077)*d
  a=rr(0,TAU);offset=V((rr(-.037,.037)*d,rr(-.059,.059)*d,.048*d))
  uv=V((cos(a),sin(a),.0))
  tint=V(hexv(tone))*rr(.18,1.91)
  def gleam(u,t):
   theta=TAU*u
   p=origin+V((size*1.54*cos(theta)*t,size*.387*sin(theta)*t,.001*d))
   return p,None,tint*(1.21-.93*t*t),{'光线左摆':p+offset*sin(a),'光线右摆':p+offset*cos(a)}
  q.grid(gleam,6,1,True)
 o=vis(q.done())
 for j,key in enumerate(list(o.data.shape_keys.key_blocks)[1:]):
  key.slider_min=-1.
  for f in sorted(set(range(1,N,2))|{N}):
   key.value=sin(f*.184+1.41*j);kf(key,'value',f)
 return o

