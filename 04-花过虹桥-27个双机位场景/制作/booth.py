"""汴京街面道具。贴近镜头的灯笼、绸伞、提篮和花卉均按可换材质的部件搭建。"""
from stage import *
def lightcage(col,p,rad=.177,style=0,hng=.37,root=None,N=0,seed=51,power=1.,fine=True,bulbpower=0.):
 r=random.Random(seed);p=V(p)
 hook=empty('檐下 · 灯座',root,col,p+Z*hng)
 pin=empty('小风 · 摇曳',hook,col,-Z*hng)
 q=Batch('灯罩 · 透纱',lightmat('烛火 · '+str(round(power,2)),strength=power,dye=True),XYZ,pin,col)
 ribs=Batch('灯骨 · 乌竹',paint('灯骨',.42,.25,shine=.058),XYZ,pin,col)
 gold=Batch('彩绘 · 贴金',paint('灯上金漆',.275,.41,metal=.63,shine=.11,emit=.094),XYZ,pin,col)
 tass=Batch('垂穗 · 流苏',paint('朱砂红穗',.39,.21,velvet=.145,emit=.127),XYZ,pin,col)
 colors=[(0xc71c07,0xff5710,0xffdb6c),(0xeb5822,0xffad4d,0xffec9e),(0x9f210d,0xd84609,0xffb428),(0xca914c,0xffd671,0xfff6ce)]
 start,mid,end=[V(hexv(v)) for v in colors[style%4]]
 height=rad*[1.28,1.15,1.67,1.34][style%4]
 cnt=16 if fine else 10
 def shell(a,t):
  k=abs(t)
  return rad*(.552+.45*(max(0.,1.-k**2.28)**.66))*(1.-.016*cos(cnt*a)-.006*cos(156.*t))
 def silk0(u,v):
  a=TAU*u;t=2*v-1.;d=shell(a,t);z=height*t
  w=(1.-abs(t)**1.23)
  c=start.lerp(mid,sm(.013,.429,w)).lerp(end,.86*w**1.78)
  c*=(.66+.53*w**2)*(.946-.068*cos(cnt*a)-.089*cos(t*156.)+.025*sin(a*59+t*4.))
  return (d*cos(a),d*sin(a),z),None,c
 q.grid(silk0,96 if fine else 30,112 if fine else 21,True)
 for j in range(cnt):
  a=TAU*j/cnt
  def line0(u):
   t=u*2.-1.;d=shell(a,t)*1.006
   return d*cos(a),d*sin(a),height*t
  ribs.wire(line0,rad*(.0086 if fine else .013),24 if fine else 10,5 if fine else 4,0x8a391d)
  if fine and j%2==0:
   for side in [-1,1]:
    for l in range(5):
     t0=.703*side
     def point(u,v):
      b=TAU*u;k=l*TAU/5
      f=(.091+.062*cos(b)*v)*cos(k)-.033*sin(k)*sin(b)*v
      g=(.091+.061*cos(b)*v)*sin(k)+.033*cos(k)*sin(b)*v
      b=a+.196+f;d=shell(b,t0+g)*1.014
      return (d*cos(b),d*sin(b),height*(t0+g)),None,0xefba46
     gold.grid(point,8,2,True)
 for s in [-1,1]:
  base=Z*(height*s);n=Z*s
  revolve(ribs,base,[(.001,0),(.621*rad,0),(.649*rad,.046*rad),(.649*rad,.14*rad),(.438*rad,.21*rad),(.443*rad,.277*rad),(.013*rad,.28*rad)],0x301514,36,n)
  if fine:
   for d,r0 in [(.022,.654),(.142,.65),(.247,.448)]:
    rim(gold,base+n*rad*d,rad*r0,.018*rad,0xd1933f,36,5,n)
   for d in [.856,.894]:
    def around(u):
     a=TAU*u;rr=shell(a,d)*1.011
     return (rr*cos(a),rr*sin(a),height*d*s)
    gold.wire(around,rad*.009,74,4,0xf2ca69)
 rod(ribs,Z*(height+.225*rad),Z*hng,.008 if fine else .006,0x512b18,6)
 bottom=Z*(-height-rad*.23)
 rod(ribs,bottom,bottom-Z*rad*.265,rad*.053,0x442018,8)
 gold.glob(bottom-Z*.298*rad,(rad*.116,)*3,13,7,col=0xb47024)
 for j in range(31 if fine else 9):
  a=j*2.39996;d=sqrt(j+1)*(.023 if fine else .052);b=bottom+V((d*cos(a),d*sin(a),-.38))*rad
  w=rad*r.uniform(.61,1.11);bend=r.uniform(.018,.062)
  def tline(t):
   return b+V(((d*.74*cos(a)+bend)*rad*t*t,d*.57*sin(a)*rad*t,-w*t))
  tass.wire(tline,rad*(.019 if fine else .056),6 if fine else 3,4,r.choice((0xbe2a10,0xa91b09,0xeb4513,0xd1641b)))
 vis(q.done());gold.done();ribs.done();tass.done()
 if N:
  alpha=r.uniform(0,TAU);freq=r.uniform(2.82,4.3)
  for f in sorted(set([1,N]+list(range(4,N,6)))):
   t=f/24.
   go(hook,f,angles=(.056*sin(freq*t+alpha),.085*sin(t*freq*.96+alpha)+.022*sin(t*1.74),.07*cos(t*1.33+alpha)))
 if bulbpower:
  b=bulb(col,'灯火 · 映照',(0.,0.,0.),0xff932f,bulbpower,rad*.73)
  b.parent=pin
 return hook
def canopy(col,c,r=1.27,high=2.68,style=0,ang=(0.,0.,0.),fine=True,pole=True,parent=None):
 v=empty('绸伞 · 遮日',parent,col,c);v.rotation_euler=ang
 ribs=Batch('伞骨 · 上油的竹',paint('竹子',.413,.289,shine=.063),XYZ,v,col)
 paper=Batch('绸伞 · 经线',silk(paint('油纸',.541,.224,shine=.04,velvet=.083,emit=.127),1,341,.22,.00022),XYZ,v,col)
 accent=Batch('绸伞 · 丝绦',paint('朱漆伞饰',.39,.31,emit=.026),XYZ,v,col)
 n=36 if fine else 24
 base=V(hexv([0xbc5a2a,0xcd943e,0xb64c32,0xf2c787,0x285459,0xbc812f,0x7e2521][style]))
 def shade(angle,t):
  b=cos(angle*n)
  rr=r*(t+.001)*(1.-.0053*t*(1.-b))
  w=r*(.104*t+.286*t**1.86+.002*(1.-b)*t)
  return V((cos(angle)*rr,sin(angle)*rr,-w))
 def sheet(u,t):
  aa=u*TAU;s=.943-.076*cos(aa*n)+.037*sin(71*u+4*t)+.022*cos(211*u-15.*t)
  c=base*s
  if t>.94 or .852<=t<.866 or t<.133:
   c=c.lerp(V(hexv(0x56221b)),.52)
  if abs(t-.918)<.012:c=c.lerp(V(hexv(0xd79b54)),.74)
  return shade(aa,t),None,c
 paper.grid(sheet,n*(5 if fine else 2),71 if fine else 24,True)
 for j in range(n):
  aa=TAU*j/n
  b=shade(aa,.605)-Z*.012
  ribs.wire(lambda t:shade(aa,t)-Z*.012,r*.00511,14 if fine else 7,5,0x7f4726)
  rod(ribs,-Z*r*.445,b,r*.00418,0xa36a33,5,caps=False)
  if fine:
   rod(ribs,b-Z*.01,b+Z*.006,.0074,0x562014,6)
   rod(accent,shade(aa,.98),shade(aa,1.023),r*.0064,0x6c271d,6)
   if j%3==1:
    for k in range(5):
     def blossom0(u,t):
      a=k*TAU/5.;b=u*TAU;w=.013*sin(b)*t;l=.025+.023*cos(b)*t
      q=shade(aa+.085+w*cos(a)+l*sin(a),.801+w*sin(a)-l*cos(a))
      return q+Z*.002,None,0xe4ac58
     accent.grid(blossom0,8,2,True)
 for t in [.156,.598,.762,.925,.978,1.]:
  accent.wire(lambda u:shade(TAU*u,t)+Z*(.002 if t<.94 else -.005),r*(.0021 if t<.94 else .0049),n*4,5,0x722d15 if t>.94 else 0x9d5723)
 if pole:rod(ribs,Z*(-high),Z*.044,r*.023,0x532615,18)
 for z in [-r*.446,-r*.036,.045]:
  rod(ribs,Z*(z-.038),Z*(z+.017),.035*r,0x542d16,17)
  rim(accent,Z*(z+.016),.037*r,.004*r,0xbb8648,20,6)
 ribs.done();paper.done();accent.done();return v
def weavebox(col,p,r=.214,h=.168,handle=False,seed=3,fine=True,parent=None):
 R=random.Random(seed);rr=R.uniform
 root=empty('箩筐 · 编织',parent,col,p)
 plant=Batch('篾条 · 经纬',paint('竹篾',.58,.245,shine=.038,bump=.00023,scale=1220),XYZ,root,col)
 rod0=Batch('篾条 · 口沿',paint('竹骨',.493,.233,bump=.00018,scale=1004),XYZ,root,col)
 body=Batch('竹筐 · 内层',mat('竹编内侧',0x603318,.84,.09,bump=.00063,scale=349),XYZ,root,col)
 count=52 if fine else 32;rows=23 if fine else 14
 def rad(t):return r*(.731+.276*t+.083*sin(pi*t))
 def pos(a,t,off=0):
  R=rad(t)+off
  return V((R*cos(a),R*sin(a),h*t))
 def basket(u,t):return pos(TAU*u,t,-.0027)
 body.grid(basket,56,12,True)
 rod(body,(0,0,0),(0,0,h*.05),r*.743,None,38)
 for i in range(count):
  a=TAU*i/count;c=V(hexv(R.choice((0x9a5c2d,0xa16531,0xae733c,0x925528))))
  def thread(u,t):
   b=a+(u-.5)*.036
   return pos(b,t,.00061*cos(pi*rows*t)),None,c*(.8+.18*sin(t*rows*pi)+.23*sin(u*pi))
  plant.grid(thread,3,22 if fine else 9)
 for j in range(rows):
  c=V(hexv(R.choice((0x995c2a,0xb27a44,0xc08c53,0x9d6937,0xb37640))))
  def weft(u,w):
   b=TAU*u
   t=(j+.068+.92*w)/rows
   bias=cos(count*.5*b+j*pi)
   return pos(b,t,.00194*bias+.00067*sin(pi*w)),None,c*(.819+.241*sin(pi*w)+.142*bias+.049*cos(12*b))
  plant.grid(weft,count*(4 if fine else 2),4 if fine else 2,True)
 for t0,d,c in [(0.,.007,0x6e391a),(.046,.004,0xab6931),(.917,.003,0x6c391a),(.969,.004,0x6a411d),(1.,.0062,0xb37942),(1.03,.0035,0x8c4f22)]:
  rim(rod0,(0,0,h*t0),rad(t0),d,c,64,6)
 if handle:
  for k in range(4):
   def bail(t):
    a=t*pi
    return (cos(a)*r*(1.+.013*k),.005*k-.007,h*.83+r*1.38*sin(a))
   rod0.wire(bail,.0041,44,7,0xb37b43 if k<2 else 0x8d552b)
  for sign in [-1,1]:
   for j in range(4):
    cc=V((r*sign,0,h*(.786+.024*j)))
    rod0.wire(lambda t:cc+X*.014*sin(t*TAU)+Y*.016*cos(t*TAU),.0021,21,5,0x6b3017)
 for b in [plant,rod0,body]:b.done()
 return root
class Flora:
 def __init__(self,col,parent=None,quality=.36):
  self.col=col;self.rig=parent;self.cache={};self.quality=quality
  self.patch=paint('花摊 · 花瓣',.49,.27,velvet=.094,emit=.047,bump=.000068,scale=1150)
  self.anther=paint('花摊 · 花萼',.525,.25,shine=.047,emit=.071)
  self.fol=paint('花摊 · 叶片',.531,.31,shine=.03,bump=.00012,scale=812,emit=.021)
 def bloom(self,base,direction,r=.043,style=0,seed=1):
  # 同一摊位按品种共享花型，每根枝条有独立的位置和朝向。
  index=(style,seed%2)
  if index not in self.cache:
   q=Batch('一朵 · 花瓣',self.patch,mm,self.rig,self.col)
   b=Batch('一朵 · 花丝',self.anther,mm,self.rig,self.col)
   d=Batch('一朵 · 茎叶',self.fol,mm,self.rig,self.col)
   blossom(q,b,(0.,0.,0.),(0.,0.,1.),38,136+3*style+seed%2,style,self.quality)
   d.wire(lambda t:(8.*sin(t*2.34),5.*t,-.114-220*t),lambda t:1.73+.44*t,12,7,0x496234)
   for k in range(5):
    a=k*2.33+.36;h=-19.-6*k;start=(0,0,h)
    leaf(d,start,(69*cos(a),69*sin(a),h-17+24*cos(4.8*a)),(.58*cos(a),.58*sin(a),.86),14+k*1.31,34+k,self.quality*.88)
   x=[q.done(),b.done(),d.done()];self.cache[index]=x
  else:x=[item(v,(0,0,0)) for v in self.cache[index]]
  rot=Z.rotation_difference(V(direction).normalized())@Quaternion(Z,seed*2.3987)
  for v in x:v.location=base;v.scale=(r/.038,)*3;v.rotation_mode='QUATERNION';v.rotation_quaternion=rot
  return x
 def arrange(self,p,r=.214,h=.168,tones=(0,2,3),seed=193,density=1.,handle=False,basket=True):
  rng=random.Random(seed);rr=rng.uniform
  P=V(p);amount=int(26*(r/.214)**1.31*density)
  if basket:weavebox(self.col,p,r,h,handle,seed,fine=self.quality>=.32,parent=self.rig)
  for j in range(amount):
   t=((j+.4)/amount)**.56;a=j*2.39996+seed*.001
   d=r*t*1.07;u=X*cos(a)+Y*sin(a)
   origin=P+u*d+Z*(h+r*(.786-.47*t*t+rr(-.13,.12)))
   normal=u*(.73*t+rr(.0,.25))+V((rr(-.46,.06),rr(-.67,.17),rr(.53,1.04)))
   self.bloom(origin,normal,rr(.035,.059),rng.choice(tones),seed+j)
def worktable(col,pos=(0.,-.639,.0),w=2.42,d=.636,h=.82,parent=None,cloth=True):
 obj=empty('桌案',parent,col,pos)
 m=grain(mat('摊档 · 枣木',0x62351a,.43,.252,coat=.128),0x69391e)
 q=Batch('木案',m,XYZ,obj,col)
 frame=Batch('桌脚与横撑',paint('桌脚',.49,.29,bump=.001,scale=102),XYZ,obj,col)
 for j in range(5):panel(q,(0.,d*((j+.5)/5.-.5),h-.023),(w,d*.2-.0015,.047))
 for k in [-1,1]:
  for s in [-1,1]:
   panel(frame,(s*(w*.5-.111),k*(d*.5-.081),(h-.02)*.5),(.077,.077,h-.036),0x532919)
  panel(frame,(0.,k*(d*.5-.081),h-.128),(w-.158,.038,.184),0x532919)
  panel(frame,(0.,k*(d*.5-.081),.221),(w-.181,.027,.065),0x3f2014)
 finish(q,True,.0036);finish(frame,True,.0031)
 if cloth:
  b=Batch('桌沿垂幔',silk(paint('靛青垂幔',.62,.2,velvet=.062),2,451),XYZ,obj,col)
  def piece(u,v):
   x=w*(u-.5);z=h+.005-(1.-v)*.437;y=-d*.5-.008+.007*sin(x*24+v*4.)+.013*sin(x*12.+.4*cos(v*6.))+.007*sin(x*31.-v*2.)-.025*(1.-v)
   z+=.021*sin(x*6.8)*sm(.9,.47,v)
   if v>.969:y+=.292*sm(.969,1.,v)
   a=V(hexv(0x173e41));s=.831+.083*sin(17*x+2*v)+.09*cos(51*x-v)+.075*sin(73*x+v*3)+.12*v
   c=a*s
   if .060<v<.094 or .113<v<.13 or .91<v<.934:c=V(hexv(0xc89953))*s
   return (x,y,z),None,c
  b.grid(piece,196,85);b.done()
 return obj

