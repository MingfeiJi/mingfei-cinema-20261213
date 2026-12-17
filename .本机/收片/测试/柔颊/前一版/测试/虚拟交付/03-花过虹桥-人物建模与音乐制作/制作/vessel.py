"""艏向为局部 -Y。黄篷商船、平码头货船与带灯的画舫。"""
from wind import *
from tide import *
def beamcol(c,f=1.):return V(hexv(c))*f
def hull_width(y):
 t=abs(y/6.38);return 1.753*(1.-.168*t*t-.653*t**5.2)
def deck(y):
 return 1.052+.028*(y/6.4)**2+.452*abs(y/6.4)**4.71
def port(y,s=1,z=0):
 return V((s*hull_width(y),y,deck(y)+z))
class Junk:
 def __init__(self,col,p=(0.,0.,0.),yaw=.0,scale=1.,detail=2,seed=112,night=False,parent=None):
  self.root=empty('汴船 · 起伏',parent,col,p);self.root.rotation_euler.z=yaw;self.root.scale=(scale,)*3
  self.col=col;self.q=detail;self.night=night;self.seed=seed
  self.r=random.Random(seed);self.n=globalsc().frame_end
  self.word=self.r.choice([0x60341e,0x482415,0x4d2716,0x45271b])
  self.red=self.r.choice([0x782515,0x8b3923,0xa04321,0x693321])
  self.cover=self.r.choice([0xb37e43,0xa7814d,0xb67835,0xa57136,0x92704a])
  self.planks=Batch('船舷 · 搭接杉板',paint('桐油船板',.424,.28,shine=.078,bump=.0023,scale=76),XYZ,self.root,col)
  self.trim=Batch('篷架 · 竹骨',paint('细竹',.522,.236,shine=.061,bump=.001,scale=241),XYZ,self.root,col)
  self.rods=Batch('木制立柱与竹条',paint('枣木立柱',.432,.27,bump=.0022,scale=101),XYZ,self.root,col)
  self.beams=Batch('木制船帮',paint('护栏 · 木',.426,.29,shine=.138,bump=.003,scale=59),XYZ,self.root,col)
  self.ochre=Batch('竹篷 · 竹编',paint('黄篷 · 油毡',.488,.21,shine=.053,velvet=.037,bump=.001,scale=327),XYZ,self.root,col)
  self.gilt=Batch('铜钉与金漆',paint('黄铜 · 船灯',.28,.429,metal=.643),XYZ,self.root,col)
  self.ties=Batch('缆绳与绳结',paint('麻缆',.712,.161,bump=.0034,scale=384),XYZ,self.root,col)
  self.cargo=Batch('船货 · 扎包与木箱',paint('货物 · 麻袋',.583,.163,bump=.0023,scale=268),XYZ,self.root,col)
  self.bales=Batch('陶罐 · 货包',paint('货物 · 罐',.33,.264,shine=.193),XYZ,self.root,col)
  self.lights=Batch('灯火',lightmat('舷灯 · 远处'+str(night),strength=6.72 if night else 2.,dye=True),XYZ,self.root,col)
 def hull(self):
  q=self.q;tc=self.r;h=self.planks
  levels=[(-.384,.41),(-.267,.57),(-.108,.68),(.099,.787),(.274,.847),(.446,.897),(.606,.936),(.76,.963),(.9,.986),(1.,1.)]
  if not q:levels=levels[::3]
  for s in [-1.,1.]:
   for j in range(len(levels)-1):
    a,u=levels[j];b,v=levels[j+1]
    tone=beamcol(self.word,tc.uniform(.721,1.361)*(1.-.46*sm(.57,.0,b)))
    if j>=len(levels)-3:tone=beamcol(self.red,tc.uniform(.73,1.272))
    def strip(x,t):
     y=(x*2.-1.)*6.32
     z=deck(y)*mix(a,b,t);w=hull_width(y)*mix(u,v,t)
     return (s*w,y,z),None,tone*(.71+.338*sm(0.,.22,t)+.084*sin(52*x+.67*j)+.043*cos(13*t+x*8.))
    h.grid(strip,57 if q else 22,3 if q else 1,False,s<0)
    if q:
     def seam(t):
      y=(t*2.-1.)*6.32
      return s*(hull_width(y)*v+.005),y,deck(y)*b
     self.rods.wire(seam,.013 if j%4 else .026,39,4,0x32190e)
   for h0,rad,c in [(-.116,.048,0x20190d),(.046,.083,0x622716),(.127,.024,0xe1a952)]:
    self.rods.wire(lambda u:port((u*2-1.)*6.36,s,h0),rad,42 if q else 17,8 if q else 5,c)
   if q:
    for k in range(16):
     y=-5.95+k*.792
     a=port(y,s,-.579);a.x*=.93
     b=port(y,s,.14)
     slab(self.beams,a,b,.048,.064,0x341b0d,Y)
     if q==2:
      for d in [-.129,-.341]:
       pos=b+Z*d+X*(s*.034)
       self.gilt.glob(pos,(.014,.023,.023),7,5,col=0xae7333)
   for a,b in [(-5.96,-3.86),(-3.79,1.12),(1.18,5.87)]:
    if not q and a<0:continue
    for z,sz,c in [(.293,.026,0x623620),(.526,.052,self.red),(.587,.012,0xe0a450)]:
     self.rods.wire(lambda t:port(mix(a,b,t),s,z),sz,14 if q else 6,6,c)
    for k in range(max(3,round(b-a)+1)):
     y=mix(a,b,k/(max(3,round(b-a)+1)-1))
     p=port(y,s)
     rod(self.rods,p,p+Z*.641,.039,0x552a13,8,caps=False)
     self.gilt.glob(p+Z*.638,(.054,.054,.053),8,6,col=0xbf8c47)
  for s in [-1.,1.]:
   b=V((0.,s*6.32,deck(s*6.32)))
   q0=.46
   for j in range(5):
    z=b.z*(j*.2+.1)
    panel(self.beams,(0.,b.y,z),(.71+.24*j/5,.232,b.z*.201),self.red if j>2 else self.word)
   panel(self.beams,b+Z*.095,(1.171,.22,.109),0x5c2616)
   panel(self.beams,b+Z*.151,(1.197,.24,.029),0xd8a74e)
   if q:
    # 朱漆艏板、系泊铜环和两边的包边
    fore=V((.0,s*6.453,0.))
    for k in range(1,6):
     z0=deck(6.32)*k/5
     panel(self.beams,fore+Z*z0,(.719+.048*k,.042,.019 if k<5 else .048),0x35190c)
    for k in [-1,1]:
     slab(self.beams,fore+X*.286*k,fore+X*.469*k+Z*1.49,.044,.104,0x633921,Y)
     slab(self.beams,fore+X*.33*k+s*Y*.004,fore+X*.493*k+Z*1.49+s*Y*.004,.014,.032,0xc98e42,Y)
     for z0 in [.279,.539,.72,1.014,1.262,1.447]:
      self.gilt.glob(fore+Z*z0+X*k*(.244+.109*z0)+s*Y*.025,(.026,.023,.026),9,5,col=0xc79b56)
    cp=fore+Z*1.221
    rod(self.rods,cp,cp+s*Y*.037,.207,0x3c2616,24)
    rim(self.gilt,cp+s*Y*.04,.185,.013,0xd7af62,27,6,Y)
    rod(self.gilt,cp+s*Y*.032,cp+s*Y*.137,.066,0xa57b40,16,.092)
    rim(self.gilt,cp+s*Y*.096-Z*.138,.153,.029,0xae8e52,26,7,Y)
    if q>=2:
     for sg in [-1,1]:
      def wreath(t):
       a=t*TAU*1.913;v=.043+.111*t
       return cp+V((sg*(.273+v*cos(a)),s*.031,v*sin(a)))
      self.gilt.wire(wreath,.011,57,5,0xe2b065)
     for k in range(7):
      z0=.727+k*.05
      self.ties.line([fore+V((-.421,s*.029,z0)),fore+V((-.128,s*.121,z0-.06)),fore+V((.398,s*.052,z0+.023))],.019,18,6,0x805625)
  n=18 if q else 5
  for k in range(n):
   color=beamcol(0x8a552e,tc.uniform(.667,1.23))
   def floor(u,t):
    a=2.*(k+u)/n-1.;y=12.57*(t-.5)
    return (a*hull_width(y),y,deck(y)+.014),None,color*(1.-.33*(u<.02))
   self.planks.grid(floor,4 if q else 1,33 if q else 12)
  if q==2:
   for j in range(3):
    def tied(u):
     d=u*TAU*(6-j);w=.138+j*.071+.028*sin(d*2.06)
     return (-.463+w*cos(d),-4.87+w*sin(d),1.22+.044*u+.036*j+.03*sin(4*u))
    self.ties.wire(tied,.022,127,5,0x9f713c)
   for s in [-1,1]:
    a=port(-4.524,s,.28)
    for j in range(11):
     center=a+X*(.118*s)+Z*(j-.676)*.01
     self.ties.wire(lambda t:center+Y*(.143*sin(t*TAU))+Z*(.244*cos(t*TAU))+X*.036*sin(4*t*pi+j*.528),.0149,24,6,0x996330)
 def hut(self):
  y0=.61;y1=4.945
  def p0(a,y,d=.0):
   return V(((1.346+d)*cos(a),y,deck(y)+.537+(1.06+d)*sin(a)))
  for s in [-1.,1.]:
   slab(self.beams,(s*1.24,y0,1.325),(s*1.24,y1,1.431),.121,.517,self.word)
   for j in range(7):
    y=mix(y0,y1,j/6)
    rod(self.rods,(s*1.31,y,1.03),p0(0 if s>0 else pi,y),.068,0x522817,9,caps=False)
  sides=4 if self.q else 2
  for j in range(sides):
   tone=beamcol(self.cover,self.r.uniform(.786,1.084))
   def surface(u,v):
    a=pi*u;y=mix(y0,y1,(j+v)/sides)
    return p0(a,y,.012*cos(21.*a+1.43*j)*sin(pi*v)),None,tone*(.96+.123*cos(45*a)+.041*cos(115*a+v*4.)+.093*sin(27*v))
   self.ochre.grid(surface,72 if self.q else 15,28 if self.q else 5)
  for j in range(13 if self.q else 5):
   y=mix(y0,y1,j/(12 if self.q else 4))
   self.trim.wire(lambda t:p0(pi*t,y,.018),.045 if j%3==0 else .018,19 if self.q else 13,7,0x643415)
   if self.q and j%3==0:self.trim.wire(lambda t:p0(pi*t,y+.005,.05),.015,21,5,0xce9050)
  if self.q==2:
   for j in range(23):
    a=j*pi/22.
    self.trim.wire(lambda t:p0(a,mix(y0,y1,t),.019),.012,13,4,0xcf9556 if j%2 else 0x94602d)
   for j in range(6):
    y=mix(y0,y1,.057+j*.169)
    for s in [-1,1]:
     a=p0(.042 if s>0 else pi-.042,y,.051)
     rod(self.ties,a,a-Z*.617,.018,0x9c6738,7,caps=False)
  # 篷下有收起的卷帘和隔窗
  for j in [-1,1]:
   x=j*.817
   for n in range(5):
    xx=x+(n-2)*.073
    rod(self.rods,(xx,y0+.052,1.061),(xx,y0+.052,2.097),.031,self.word,7,caps=False)
   panel(self.beams,(x,y0+.124,1.591),(.45,.031,.921),0x512216)
   if self.night:
    panel(self.lights,(x,y0+.071,1.777),(.31,.049,.432),0xff8024)
    if self.q:lightcage(self.col,(j*1.317,y0-.19,2.034),.132,0,.391,self.root,power=3.96,fine=False)
  rod(self.trim,(-.91,y0,2.191),(.91,y0,2.191),.133,0xbe965b,19)
 def goods(self):
  r=self.r
  def trunk(x,y,z,w,d,h,tone):
   center=V((x,y,z+h*.5))
   panel(self.cargo,center,(w,d,h),tone)
   for s in [-1,1]:
    for k in [-1,1]:
     panel(self.beams,center+V((s*(w*.5-.024),k*d*.5,0.)),(.055,.049,h+.032),0x603116)
     panel(self.beams,center+V((0.,s*(d*.5+.009),k*(h*.5-.032))),(w,.024,.064),0x814421)
    if self.q==2:
     panel(self.beams,center+V((s*.311*w,.0,h*.5+.004)),(.042,d,.026),0x401f14)
     panel(self.beams,center+V((s*.31*w,-.5*d-.023,0)),(.033,.027,h),0x512511)
     for k in [-1,1]:self.gilt.glob(center+V((s*.31*w,-.5*d-.04,(h*.5-.032)*k)),(.014,.008,.014),7,4,col=0xd3983d)
  def bale(x,y,z,w,h,tone):
   center=V((x,y,z))
   revolve(self.bales,center,[(.01,0),(.81*w,.012),(.948*w,.055),(w,.101),(.994*w,h*.63),(.987*w,h-.056),(.871*w,h-.022),(.574*w,h),(.317*w,h-.013),(.014,h-.011)],tone,19)
   for j in range(4):
    rim(self.ties,center+Z*h*(.146+.22*j),w,.011,0x94602f,18,4)
   if self.q==2:
    for j in range(7):
     a=j*pi/7.;v=X*cos(a)+Y*sin(a)
     self.ties.line([center+v*w+Z*.048,center+v*w+Z*h*1.31,center-v*w+Z*h*1.31,center-v*w+Z*.048],.012,17,4,0x7d461f)
  def crock(x,y,z,w,h):
   c=V((x,y,z));tone=r.choice([0x3d2416,0x403e2b,0x783a22,0x7e6942,0x444c35])
   revolve(self.bales,c,[(.014,0),(.71*w,.0),(.77*w,.036),(w,h*.6),(.954*w,h*.746),(.691*w,h*.841),(.54*w,h*.869),(.521*w,h*.943),(.61*w,h*.987),(.031,h)],tone,22 if self.q else 11)
   rod(self.rods,c+Z*(h-.048),c+Z*(h+.012),.621*w,0x742317,14)
   for j in range(3):rim(self.ties,c+Z*(h-.01-.011*j),w*.625,.006,0xb58541,19,4)
  for y in [-2.618,-1.871,-.932,-.165]:
   for x in [-1.028,-.312,.401,1.1]:
    if abs(y+1.0)<.311 and abs(x)<.8:continue
    if x<-.88 and y< -1.8:continue
    z=deck(y)+.036
    k=r.random()
    if k<.35:bale(x,y,z,.273,.427,0xbc8a56)
    elif k<.68:crock(x,y,z,.241,.527)
    else:
     trunk(x,y,z,.616,.694,.519,r.choice([0x9e5326,0xb78953,0x95542f,0xc28349]))
     if abs(x)>.4:trunk(x,y,z+.551,.584,.606,.32,r.choice([0x682d18,0x783917,0xbe7041]))
  if self.q:
   for j in range(6):crock(-.52+.393*j,-3.29,deck(-3.29)+.026,.172,.314)
 def sail(self,flag=True):
  # 绞盘围绕铰接点落桅，顶索的两端跟随桅顶和固定在前舷的绞盘。
  hinge=V((0.,-1.021,2.528))
  for s in [-1,1]:
   rod(self.rods,(s*.289,-1.,1.043),(s*.178,-1.03,2.713),.086,0x5d3315,12)
   rod(self.rods,(s*.656,-.783,1.084),(s*.188,-1.03,2.351),.043,0x382116,9)
   rim(self.gilt,(s*.263,-1.03,2.528),.072,.023,0xc39858,18,6,X)
  rod(self.rods,hinge-X*.302,hinge+X*.302,.071,0x31221a,17)
  self.mast=m=empty('落桅 · 横轴',self.root,self.col,hinge)
  pole=Batch('矮桅 · 松木',paint('桅木',.46,.27,bump=.0012,scale=86),XYZ,m,self.col)
  line=Batch('绳套',paint('麻缆'),XYZ,m,self.col)
  rod(pole,(0,0,-.619),(0,0,7.764),.141,0x7b431b,17,.071)
  for i,z in enumerate([-.396,.137,.56,2.401,4.631,6.087,7.386,7.669]):
   radius=.16-.0092*z
   rod(pole,(0,0,z-.066),(0,0,z+.066),radius,0x3a2318 if i%2 else 0xbf8336,15)
   if self.q==2:
    for k in range(5):rim(line,(0,0,z-.079+k*.031),radius,.016,0x9e7242,17,5)
  rod(pole,(-2.11,.0,4.556),(2.11,.0,4.556),.067,0x4c2d15,13)
  for j in [-1,1]:
   line.line([(j*1.99,.0,4.556),(1.316*j,.047,5.476),(.0,.0,6.614)],.017,16,5,0xab8953)
  if flag:
   q=Batch('红绸船旗',paint('船旗绸缎',.436,.32,velvet=.115,emit=.081),XYZ,m,self.col)
   def pt(u,t,k):
    # 红旗顺风飘，压低桅杆后展开在船侧。
    a=u*8.416-t*1.237+k
    p=V((.043+2.192*u,.46*u+.39*sin(a)*u,6.448+.783*t+.49*u-.34*u*t+.163*u*sin(a*1.047)+.061*sin(t*9+u)))
    p.x+=u*u*(.15*cos(t*TAU)-.177)
    return p
   def cloth(u,t):
    c=V(hexv(0xb31e0c))*(1.+.146*cos(t*6.-6*u)+.043*sin(t*64.))
    if t>.949 or t<.077 or u>.963:c=V(hexv(0xe7a74e))
    return pt(u,t,.0),None,c,{'前摆':pt(u,t,1.644),'后摆':pt(u,t,-1.644)}
   q.grid(cloth,48,21)
   b=q.done()
   for j,key in enumerate(list(b.data.shape_keys.key_blocks)[1:]):
    for f in sorted(set(range(1,self.n,3))|{self.n}):
     key.value=.429+.411*sin(4.27*f/24.+pi*j);kf(key,'value',f)
  pole.done();line.done()
  self.rig=[]
  for s in [-1,1]:
   start=port(-3.882,s,.619);mid=empty('控索',self.root,self.col,start)
   q=Batch('桅索',paint('麻缆'),XYZ,mid,self.col);rod(q,(0,0,0),(0,0,1.),.018,0x8a6433,6,caps=False);q.done()
   self.rig.append((mid,start))
  return m
 def moveMast(self,fr,angle):
  go(self.mast,fr,angles=(-radians(angle),0,0.))
  p=self.mast.location+self.mast.rotation_euler.to_matrix()@(Z*6.095)
  for m,b in self.rig:
   direction=p-b;m.scale.z=direction.length
   m.rotation_euler=direction.to_track_quat('Z','X').to_euler('XYZ',m.rotation_euler)
   kf(m,'rotation_euler',fr);kf(m,'scale',fr)
 def draw(self,mast=False,load=True,awake=False):
  self.hull();self.hut()
  if load:self.goods()
  if mast:self.sail()
  if self.q and self.night:
   for s in [-1,1]:
    p=port(-4.888,s)
    rod(self.trim,p,p+Z*1.451,.043,0x744226,8)
    rod(self.trim,p+Z*1.351,p+Z*1.351+Y*.468,.026,0x441710,7)
    lightcage(self.col,p+Z*.919+Y*.361,.154,0,.435,self.root,power=5.66,fine=False,bulbpower=7.5)
  if not self.q:
   for s in [-1,1]:self.lights.glob(port(.64,s,1.131),(.138,.138,.219),9,6,col=0xffab2a)
  for b in [self.planks,self.trim,self.rods,self.ochre,self.gilt,self.ties,self.bales]:b.done()
  vis(self.lights.done())
  for b in [self.beams,self.cargo]:finish(b,True,.009 if self.q>=2 else 0)
  if awake:bowwave(self.col,(0.,-6.29,.02),self.n,8.41,1.47,self.root,self.night,seed=self.seed)
  return self
def sampan(col,p,theta=0.,night=False,seed=21,sc=.77,lit=True):
 # 小型渡船，竹篙和油纸篷。可以在画幅远端复用。
 root=empty('乌篷 · 渡客',None,col,p);root.rotation_euler.z=theta;root.scale=(sc,)*3
 b=Batch('小舟',paint('渡船 · 旧木',.517,.242),XYZ,root,col)
 light=Batch('小舟 · 火光',lightmat('水上人家 '+str(night),strength=6.1 if night else 1.31,dye=True),XYZ,root,col)
 for s in [-1,1]:
  def surface(u,v):
   y=2.*u-1.;r=(1.-.904*y**4)*(.37+.54*v**.61)
   return (s*r,y*3.43,v*.831-.246+.233*y**4),None,V(hexv(0x67341a))*(.813+.166*cos(21*v)+.09*sin(u*4.))
  b.grid(surface,19,8,False,s<0)
  b.wire(lambda u:surface(u,1.)[0],.046,19,5,0x9c592a)
  b.wire(lambda u:V((s*(1.-.904*(2*u-1)**4)*.908,(2*u-1)*3.43,.277+.233*(2*u-1)**4)),.019,19,5,0x311d12)
 def planks(u,v):
  y=2*v-1
  return ((2*u-1)*(.846-.741*y**4),y*3.39,.373+.231*y**4),None,0x713f1e
 b.grid(planks,6,22)
 c=[0x92522a,0x9b813e,0x30424a,0x643822,0xbd7b3c][seed%5]
 def hut(u,v):
  a=u*pi;return (.82*cos(a),-.39+2.4*v,.476+.97*sin(a)),None,c
 b.grid(hut,12,4)
 for j in range(6):b.wire(lambda u:hut(u,j/5)[0],.041,12,5,0x412615)
 rod(b,(-.841,-1.94,.407),(.913,-2.34,2.112),.025,0x623d22,6)
 rod(b,(-.814,-.34,.45),(-.81,-.34,2.051),.032,0x5b2911,6)
 if lit:
  light.glob((-.82,-.318,1.73),(.139,.146,.26),8,5,col=0xff7b16)
  if night:light.glob((.68,-.51,.984),(.13,.14,.201),8,5,col=0xffb943)
 b.done();vis(light.done())
 return root

