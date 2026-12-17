"""汴河的上空。飞鸟在不同翼位之间扇动，天灯在热气中缓缓上升。"""
from capital import *
def swallows(col,N,origin=(0.,8.,11.),vel=(6.177,-1.364,.397),count=9,spread=(8.,2.1,1.503),sc=.826,seed=21):
 r=random.Random(seed);rr=r.uniform;vel=V(vel)
 dark=0x231b19
 for j in range(count):
  o=empty('飞燕',None,col)
  shade=Batch('燕尾',paint('雨燕',.589,.286,shine=.07),XYZ,o,col)
  feather=Batch('飞羽',paint('燕翅',.397,.292,shine=.13),XYZ,o,col)
  shade.glob((0.,0.,.0),(.042,.142,.043),14,8,col=dark)
  shade.glob((0.,-.058,-.013),(.035,.072,.034),13,6,col=0xb29f7c)
  shade.glob((0.,-.113,.015),(.037,.042,.039),10,6,col=dark)
  rod(shade,(0.,-.142,.011),(0.,-.191,.011),.014,0x171813,8,.0007)
  for s in [-1,1]:
   quad(shade,[(s*.021,.064,.009),(s*.104,.289,.014),(s*.023,.207,-.003),(0.,.133,.004)],dark)
   def wing(u,t):
    w=.133*(1-u**1.92)**.66+.002
    y=.092*u+.083*u**3-.077+(.001+w)*t+.0038*cos(t*TAU*7)
    a0=.023*sin(u*3.945)+.023*sin(pi*t)
    p=V((s*(.018+u*.431),y,a0))
    lift=V((s*(.025+u*.257),y,a0+.396*u**.823))
    low=V((s*(.016+u*.293),y,a0-.269*u**1.392))
    c=V(hexv(0x27232a))*(.816+.112*cos(t*TAU*4))
    return p,None,c,{'上举':lift,'下拍':low}
   feather.grid(wing,21,8,False,s<0)
  shade.done();obj=feather.done()
  offset=V([rr(-d,d) for d in spread])
  n=rr(.88,1.23);a=rr(.0,TAU);b=rr(2.211,3.24)*TAU;size=rr(.824,1.227)*sc
  for f,t,u,e in every_frame(N):
   phase=t-N/48.;cent=V(origin)+vel*phase*n+offset
   cent+=V((.069*cos(1.51*t+a),.116*sin(2.*t+a),.191*cos(2.91*t+a)+.029*cos(a+b*t)))
   go(o,f,cent,(.121*sin(1.136*t+a),.263*cos(2.615*t+a),atan2(vel.x,-vel.y)+.06*sin(2.1*t+a)),size)
   for k,name in enumerate(('上举','下拍')):
    key=obj.data.shape_keys.key_blocks[name]
    key.value=max(.0,cos(a+b*t+k*pi))**1.27*(.574+.421*cos(3.945*t+a))
    kf(key,'value',f)
def luminary(col,p,style=0,seed=0,detail=1,power=1.,scale=1.):
 r=random.Random(seed);rr=r.uniform
 o=empty('天灯 · 迎风',None,col,p)
 o.scale=(scale,)*3
 q=Batch('竹篾 · 宣纸',lightmat('烛火 · 天灯'+str(power),strength=power,dye=True),XYZ,o,col)
 ribs=Batch('竹篾',paint('天灯 · 篾',.458,.217,emit=.46),XYZ,o,col)
 c1,c2,c3=[V(hexv(x)) for x in [(0xff7d21,0xf2380e,0x831312),(0xffb236,0xf65312,0x87240b),(0xffeb96,0xffae4f,0xdd5217),(0xff6521,0xe33919,0x631010)][style%4]]
 n=28 if detail else 10;h=.867+rr(-.079,.079)
 def pos(a,t):
  z=h*(t-.493);rad=.226+.105*sm(0.,.861,t)-.072*sm(.896,1.,t)+.056*sin(pi*t)
  rad*=1.+.026*cos(a*4.-.681)*sin(t*pi)+.013*cos(a*10.+t*.853)
  return V((rad*cos(a),rad*sin(a),z))
 def surface(u,t):
  a=TAU*u
  c=c1.lerp(c2,sm(.214,.76,t)).lerp(c3,sm(.641,1.,t))
  v=.76+1.68*g((t-.23)*4.26)+.23*sin(pi*t)+.08*cos(a*4.-.37)
  if t<.04 or t>.926:v*=.57
  if abs(t-.698)<.032 and style%2==0:v*=.78
  return pos(a,t),None,c*v*(.94+.054*cos(a*22+t*12))
 q.grid(surface,n,22 if detail else 7,True)
 def cap(u,t):
  a=TAU*u
  return pos(a,1.)*t+Z*(h*.507+.036*t)*(1.-t),None,c3*.795
 q.grid(cap,n,3,True,True)
 if detail:
  for j in range(4):
   a=j*pi*.5
   ribs.wire(lambda t:pos(a,t),.00307,12,5,0x9c3513)
  for t in [.016,.96]:ribs.wire(lambda u:pos(u*TAU,t),.0062,n,4,0x812005)
  for j in range(2):
   v=turn_z(j*.5*pi,.226,0)
   rod(ribs,-v-Z*h*.492,v-Z*h*.492,.0056,0x361308,5)
  warm=Batch('火芯',lightmat('烛火 · 灯芯',strength=9.46,tone=0xffcb55),XYZ,o,col)
  warm.glob((0.,0.,-.379),(.043,.044,.126),11,9);vis(warm.done());ribs.done()
 vis(q.done())
 return o
def ascending(col,N,near=-13.,far=72.,count=144,seed=67,span=36.,alt=0.,speed=1.,high=42.,small=False,hero=False,level=.0,focus=None):
 r=random.Random(seed);rr=r.uniform;refs={}
 for j in range(count):
  y=rr(near,far);x=rr(-span,span)
  z=alt+rr(.0,1.)**1.426*high
  if abs(x)>14:z+=11.
  if abs(y)<6.431:z+=9.
  if focus is not None and (x-focus[0])**2+(y-focus[1])**2<(focus[2])**2:y+=focus[2]+3.67
  detail=int(not small and y<near+(far-near)*.414)
  ix=r.choice([0,1,2,3,1])
  lv=r.choice([1.64,2.61,3.718,5.741]) if not level else level
  key=(detail,ix,lv)
  if key not in refs:
   o=luminary(col,(x,y,z),ix,j+seed,detail=detail,power=lv)
   refs[key]=o
  else:o=repeated(refs[key],(x,y,z))
  speed0=rr(.694,1.475)*speed;angle=rr(-pi,pi);side=rr(-1.,1.);q=rr(.776,1.34)
  if small:q*=.463
  for f in sorted(set([1,N]+list(range(5,N,8)))):
   t=(f-1)/24.-N/48.;u=1.436*t+angle
   co=V((x+t*(.371+.237*side)+.12*cos(u),y+.297*t+.164*sin(u),z+t*speed0-.077*cos(u*1.38)))
   go(o,f,co,(.087*sin(u),.158*cos(u*.79)+.067,angle+.061*t),q)
 return refs

