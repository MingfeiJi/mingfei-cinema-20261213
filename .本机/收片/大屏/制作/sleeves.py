"""短襦的两段关节、卷起的袖口和绣边。袖口位置与腕关节共用一套采样。"""
from silk import *
anames=('落手','拢花','抬腕','递花')
class Arm:
 def __init__(self,wardrobe,sign):
  self.sign=s=sign;self.g=wardrobe;self.p=wardrobe.p
  self.tag=('左' if s>0 else '右')
  self.armpts=[]
  self.elbows=[(114.,6.,365.),(119.,52.,367.),(127.,80.,358.),(114.,104.,321.)]
  self.ends=[(136.,16.,495.),(75.,174.,411.),(75.,183.,288.),(65.,227.,289.)]
  if s>0:
   self.ends=[(136.,12.,495.),(55.,144.,421.),(33.,166.,348.),(28.,173.,395.)]
   self.elbows=[(114.,3.,365.),(122.,45.,363.),(120.,55.,376.),(115.,61.,372.)]
  for j in range(4):
   x,d,y=self.elbows[j];xe,de,ye=self.ends[j]
   key=Curve([(0.,s*72.,0.,234.),(.066,s*79.,1.22,245.),(.169,s*87.,2.+.13*d,266.),(.36,s*(.58*x+38),.62*d,326.),
              (.535,x*s,d,y),(.664,s*(.763*x+.237*xe+2.),.758*d+.242*de,.758*y+.242*ye+4.8),(.91,s*(.197*x+.803*xe),.2*d+.8*de,.2*y+.8*ye),(1.,s*xe,de,ye)])
   self.armpts.append(key)
  self.splines=[]
  self.rad=Curve([(0.,.55,.46),(.031,10.,10.),(.073,17.,18.),(.116,20.8,25.),(.152,22.,28.),(.275,27.,32.),(.43,30.,33.),(.54,31.,37.),(.65,34.,40.),(.739,36.,41.),(.802,35.,39.),(.846,29.,33.),(.881,22.,24.),(.896,18.6,20.),(.932,18.,17.),(.954,17.,16.),(.966,15.74,14.),(.993,14.,12.),(1.,12.,11.3)])
  self.armobj=[]
  self.colors=V(hexv(wardrobe.coats[wardrobe.i]))
 def axis(self,j,t):
  c=self.armpts[j];core=V(c(t));th=(V(c(t+.002))-V(c(t-.002))).normalized()
  st=V((1.,0.,0.))
  e=(st-th*th.dot(st)).normalized()
  f=th.cross(e).normalized()
  return core,e,f,th
 def surface(self,j,t,a,out=.0):
  c,e,f,th=self.axis(j,t);w,d=self.rad(t)
  # 袖山的经线与肘内侧折痕，袖底顺重力垂落
  fly=sm(.52,.79,t)*sm(.92,.839,t)
  swing=sm(.535,.82,t)*sm(.965,.82,t)
  angle=a+.24*sin(4.*t)+.19*cos(t*2.5)*sin(a*2)
  fold=(1.04*sin(7*angle+t*7.2)+.75*sin(13.*angle-4*t)+.23*cos(19*angle+t*9.5))*(.52+1.43*fly)
  fold+=2.33*g((t-.551)/.151)*sin(74.*t+3.*cos(a))*sm(-.29,1.,cos(a))*(1. if j else .57)
  fold+=.55*g((t-.901)/.057)*sin(t*278.+1.41*a)
  fold*=sm(.00,.162,t)*sm(.908,.876,t)
  r=out+fold
  l=V((0.,0.,1.))
  directional=1.-abs(l.dot(th))
  radial=e*sin(a)+f*cos(a);h=max(.0,radial.z)
  v=c+e*((w+r)*sin(a))+f*((d+r)*cos(a))
  v.z+=directional*(2.8+13.*swing)*(1.+.9*h)*sm(.94,.849,t)*sm(.35,.722,t)
  return v
 def collect(self,q,fn,n,m,closed=True,reverse=True,cc=None):
  def route(u,t):
   p=[fn(j,u,t) for j in range(4)]
   return (p[0],None,cc(u,t) if cc else None,dict(zip(anames[1:],p[1:])))
  q.grid(route,n,m,closed,reverse)
 def add(self,b,sub=0):
  obj=b.done(sub)
  if obj:self.armobj.append(obj)
 def draw(self):
  g=self.g;p=self.p;s=self.sign;fine=p.fine
  tag=self.tag
  q=g.batch('襦袖 · '+tag,g.outer)
  def color(u,t):
   a=TAU*u
   return self.colors*(.82+.096*cos(6.*a+3.*t)+.038*sin(15*a+5.*t)+.063*cos(37.*a+.46*sin(t*12))+.11*sm(.39,.14,t))
  self.collect(q,lambda j,u,t:self.surface(j,.903*t,TAU*u),78 if fine else 41,101 if fine else 43,cc=color)
  self.add(q,1 if fine else 0)
  q=g.batch('袖缘 · '+tag,g.collar);roll=g.batch('内袖 · '+tag,g.trim)
  seam=g.batch('袖绣 · '+tag,g.yarn);fil=g.batch('袖绣线 · '+tag,g.yarn)
  def band(j,u,t):return self.surface(j,.884+t*.087,u*TAU,.87+sin(pi*t)**.31+.44*cos(t*7.)+.15*sin(u*TAU*11))
  def inner(j,u,t):return self.surface(j,.957+.035*t,u*TAU,.16+.43*sin(pi*t)+.62*exp(-((t-.827)/.18)**2))
  self.collect(q,band,56,14);self.collect(roll,inner,56,11)
  self.collect(roll,lambda j,u,t:mix(inner(j,u,1.),self.surface(j,.968,u*TAU,-9.),t),52,4)
  self.add(q);self.add(roll)
  def braid(offset,tone,dia=.37):
   def strand(j,u,t):
    a=TAU*u;theta=t*TAU
    pt=band(j,u,offset);c,e,f,v=self.axis(j,.884+offset*.087)
    return pt+dia*((sin(a)*e+cos(a)*f)*cos(theta)+v*sin(theta))
   self.collect(seam,strand,62,6,cc=lambda u,t:tone)
  for t0,w,tone in [(.02,.48,0x611e17),(.136,.24,0xf0b363),(.856,.24,0xdb9a4c),(.986,.34,0x692d1c)]:
   braid(t0,tone,w)
  if fine and self.g.i!=3:
   for at in [.0,.25,.5,.75]:
    for m in range(6):
     a=m*TAU/6
     def petals(j,u,t):
      angle=u*TAU;dx=.033*cos(a);dy=.18*sin(a)
      k=at+dx*(.6+.64*t)-.010*sin(a)*cos(angle)*sin(pi*t)**.51
      b=.5+dy*(.6+.64*t)+.057*cos(a)*cos(angle)*sin(pi*t)**.51
      return self.surface(j,.884+b*.087,k*TAU,2.19+.41*sin(angle)*sin(pi*t))
     self.collect(fil,petals,7,7,cc=lambda u,t:0xf9d9a6)
   for t in [0.,.25,.5,.75]:
    self.collect(fil,lambda j,u,w:self.surface(j,.884+(.5+.06*cos(TAU*u)*sin(w*pi))*.087,(t+.012*sin(TAU*u)*sin(w*pi))*TAU,2.36+.62*cos(w*pi)),9,6,cc=lambda u,t:0xe7a14f)
  self.add(seam);self.add(fil)
  return self
 def mount(self,j):
  # 掌骨沿前臂延长。掌面朝里，取花时食指一侧在上。
  c,e,f,v=self.axis(j,1.)
  reach=[(.09,.07,1.),(-.62,.81,.04),(-.89,.217,-.45),(-.726,.586,-.377)][j]
  palmdir=[(-1.,-.115,.08),(-.34,-.44,-.79),(-.37,-.9,-.12),(-.63,-.81,.15)][j]
  if self.sign>0 and j>0:
   reach=[None,(-.69,.74,.12),(-.75,.64,-.26),(-.74,.531,.25)][j]
   palmdir=[None,(-.4,-.47,-.79),(-.56,-.69,-.43),(-.219,-.496,-.89)][j]
  def aim(a):return V((a[0]*self.sign,a[1],a[2])).normalized()
  hand=aim(reach);palm=aim(palmdir)
  x=palm.cross(hand).normalized();d=hand.cross(x).normalized()
  if self.sign>0:x=-x
  def into(q):return (q.x,-q.y,-q.z)
  # 手指用局部三轴，镜像只作用在横轴，不影响手部关节。
  mat0=Matrix([into(x*(-1 if self.sign>0 else 1)),into(d),into(hand)]).transposed()
  return V(self.g.co(*c)),mat0.to_quaternion()
 def pose(self,d,twist=0,flair=0):
  w=[1.-sum(d),*d]
  for ob in self.armobj:
   if ob.data.shape_keys:
    for k,t in zip(anames[1:],d):ob.data.shape_keys.key_blocks[k].value=t
  if not hasattr(self,'wrist'):return
  a=self.wrist;a.location=V((0,0,0));rot=None;acc=0.
  for j,q in enumerate(w):
   if q<=.00001:continue
   x,r=self.mount(j);a.location+=q*x
   rot=r if rot is None else rot.slerp(r,q/(acc+q))
   acc+=q
  a.rotation_mode='QUATERNION'
  a.rotation_quaternion=rot@Quaternion((0,0,1),twist)@Quaternion((1,0,0),flair)
def arms(wardrobe,flowers=True):
 p=wardrobe.p;wardrobe.arms={}
 for sign in [-1,1]:
  a=Arm(wardrobe,sign);a.draw();wardrobe.arms[sign]=a
  if os.getenv('NOHANDS') is None:
   from fingers import hands
   hands(a,flowers)
  pose=[float(os.getenv(k+('R' if sign<0 else 'L'),0.)) for k in ('GATHER','RAISE','GIVE')]
  a.pose(pose)
