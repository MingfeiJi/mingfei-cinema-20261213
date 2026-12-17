"""每一绺头发沿头颅曲面从发际走向绾发处。饰品单独制作，铜簪穿发髻。"""
from loom import *
import random
def hair(p):
 i=p.index;r=p.rng;rr=r.uniform
 p.col=coll(p.name+' | 发髻')
 ebony=[0x24181b,0x201417,0x261e1d,0x1f1515][i]
 low=V(hexv(0x120d10));hi=V(hexv(0x4d3528 if i!=2 else 0x4c3a32))
 hm=mat('青丝 · 束发',rough=.477,spec=.226,dye=True,bump=.000058,scale=1720,velvet=.075)
 mass=p.batch('发式',hm);thread=p.batch('梳理发丝',hm);edge=p.batch('鬓角绒发',hm)
 def haircolor(v):
  return low.lerp(hi,clamp(v))
 # 头部轮廓以耳屏为中心。分缝从发际正中至发髻。
 right=Curve([(0,0,192,193),(.12,22,191,188),(.265,52,179,184),(.405,84,166,195),(.55,102,148,220),(.68,110,130,251),(.84,118,112,292),(.948,128,80,331),(1.058,132,58,364),(1.17,137,34,329),(1.31,133,-14,305),(1.46,122,-40,324),(1.56,121,-49,377),(1.73,102,-38,421),(1.87,84,-48,441),(2.08,0,-68,467)])
 rx,rd,ry=(175,210,209) if i==0 else (179,206,211) if i==1 else (185,207,218) if i==2 else (173,197,211)
 skull=V((0.,9.,267.))
 tilt=[.403,.0,.72,.53][i]
 goal=V((0,-.56,-.83)).normalized() if i!=1 else V((0,-.978,.209)).normalized()
 def surface(s,u,t,add=0):
  x,d,y=right(u*2.08);x*=s
  y+=1.86*sin(131*u+1.46*s)+1.52*sin(71*u-.71*s)+1.3*sin(246*u+.71*s)
  if i==1:
   y-=14*sm(.52,0,u)+3*s;d+=4*g((u-.41)/.17);x+=sm(.41,0,u)*24
  if i==2:
   x*=1.03;y-=12.*sm(.5,0,u);d+=5.2*sm(.53,0,u)
  if i==3:
   x*=1.03;y-=5*sm(.5,0,u);d+=8.
  o=V((x,d-3.5,y));n=V((x/rx,(d-9.)/rd,(y-267)/ry)).normalized()
  a=acos(clamp(n.dot(goal),-.99999,.99999));k=sm(.0,1.,t)*.13+.87*t
  # 在梳缝两侧稍隆起
  v=n*(sin(a*(1.-k))/sin(a))+goal*(sin(a*k)/sin(a))
  spread=(.22+.034*(i==1))*sin(pi*t)*max(.0,1.-u*1.81)*sm(0,.13,u)
  v.x+=s*spread;v.z+=.064*sin(pi*t)*g((u-.33)/.28);v.normalize()
  ridges=(.78*cos(159*u+1.26*sin(t*5+6*u))+.55*cos(261*u+1.47*sin(18*u+6*t))+2.7*cos(44*u+4*t+3*sin(10*u))*sin(5.4*u+.2)+2.*sin(18*u+t*2)+.43*cos(380*u-5*t))
  lift=4.0+3.4*sin(t*6+8*u)+16.*g((u-.164)/.155,(t-.24)/.17) if i==1 else 3.8+4.2*sin(t*7+u*9)
  bump=(ridges+lift-5.6*g(u/.023)+4.5*g((u-.094)/.085))*sin(pi*(t**.67))**.68
  rad=V((rx+bump+add,rd+bump+add,ry+bump+add))
  point=skull+V((v.x*rad.x,v.y*rad.y,v.z*rad.z))
  q=mix(o,point,sm(-.002,.128,t))
  if i!=1 and not u:q.x=0.
  q[1]+=.9*sm(.24,0.,t)*sin(98*u+.47)
  if u<.4:q[0]+=s*2.6*sin(53*u+2.81*t)*sm(.41,.205,u)*sm(.39,0.,t)*sm(0,.086,u)
  q.z+=4.21*sin(68*u+1.1*s)*sm(.231,0.,t)*sm(.412,.219,u)
  return q
 # 扫掠鬓发和后脑
 for s in (-1,1):
  def cap(u,t):
   c=.194+.036*sin(TAU*130*u+sin(8*t)*.7)+.062*sin(149*u+1.2*sin(t*4))+.07*cos(731*u-1.27*t)+.046*cos(83*u)
   return (surface(s,u,t),None,haircolor(c))
  mass.grid(cap,280 if p.fine else 146,64 if p.fine else 34,False,s<0)
  for j in range(890 if p.fine else 124):
   u=(j+r.random())/(890 if p.fine else 124);width=rr(.115,.42);c=rr(.04,.54)
   if i==2 and rr(0,1)<.035:c=rr(.68,1)
   if i==3:c*=.71
   tint=haircolor(c)
   if i==2 and c>.68:tint=V(hexv(0x837b71))*.46
   phase=rr(0,TAU);al=rr(.5,2.2);start=rr(.005,.049);end=rr(.52,.96)
   def lock(t):
    v=mix(start,end,t)
    return surface(s,u+.00176*sin(phase+6*t)*sin(pi*t),v,al+1.6*sin(7*t+phase))
   thread.wire(lock,lambda t:width*(sin(t*pi)**.37),18 if p.fine else 12,3,tint)
  if p.fine:
   for j in range(105):
    u=rr(.009,.88);a=rr(1.8,5.7);w=rr(.108,.271);v0=rr(.049,.33);v1=rr(.68,.97);ph=rr(0,6.28)
    thread.wire(lambda t:surface(s,u+.006*sin(6*t+ph),mix(v0,v1,t),a*sin(pi*t)**.64+1.33*sin(6.*t+ph)),lambda t:w*(sin(pi*t)**.26),22,3,haircolor(rr(.13,.65)))
   # 头缝两侧不规则的短碎发
   for j in range(142):
    u=rr(.002,.38);base=surface(s,u,rr(.026,.054),.64);target=surface(s,u*.958+.039,.176,3.3)
    point=base+V((s*rr(-11.,1.),rr(-5,3),rr(0,16)))
    side=V((s*rr(5,17),rr(4,10),rr(-7,4)))
    edge.line([point,base+side*.28,base+side,target],lambda t:.186*sin(pi*t)**.59,13,3,haircolor(rr(.13,.45)))
  for j in range(154 if p.fine else 37):
   u=rr(.001,.52);a=surface(s,u,.023);b=surface(s,u,.096,1.2)
   c=a+V((s*rr(-6,2),rr(2.,7.),rr(0.,7.)))
   edge.line([c,a+V((-s*3,6,-8)),b],lambda t:.208*sin(t*pi)**.66,7,3,haircolor(rr(.16,.49)))
  # 大小绺交织，在太阳穴和耳后留出软轮廓
  if p.fine:
   for strand in range(11):
    u=rr(.21,.448);v=rr(.042,.157);root=surface(s,u,v,3)
    an=rr(0,TAU);sz=rr(57,165)
    a0=V((s*rr(86,125),rr(124,163),rr(220,292)))
    b0=V((s*rr(99,143),rr(86,129),249.+sz*.49))
    c0=V((s*rr(118,155),rr(42,115),299.+sz))
    for j in range(5):
     w=rr(.093,.217)
     noise=V((s*rr(-2,2),rr(-4,4),rr(-6,9)))
     curve=bezier([root,a0+noise,b0-noise,c0+noise])
     edge.wire(lambda t:curve(t)+V((sin(9.*t+an)*3.47,sin(11.*t+an)*1.6,0)),lambda t:w*(1.-t*t),23,3,haircolor(rr(.07,.47)))
   for j in range(42):
    u=rr(.603,.718);root=surface(s,u,rr(.046,.143),1.3)
    a=V((s*rr(129,159),-54.,361.+rr(-4,14)))
    b=V((s*rr(100,127),rr(-29,-4),414.+rr(-14,18)))
    c=V((s*rr(83,119),rr(-51,11),rr(432,514)))
    edge.line([root,a,b,c],lambda t:.203*(1.-t*t),21,3,haircolor(rr(.067,.42)))
  for j in range(42 if p.fine else 11):
   u=rr(.28,.46);L=rr(46.,138) if i<3 else rr(20,43)
   a=surface(s,u,.097,1.5);w=rr(0,1)
   b=V((s*(118+14*w),149-68*w,268+17*w))
   c=V((s*rr(91.,145.),125-54*w,312+L*.46));d=V((s*rr(110.,153.),109-72*w,305+L))
   edge.line([a,b,c,d],lambda t:.24*(1.-t**3),22,3,haircolor(rr(.056,.48)))
  if p.fine:
   for j in range(114):
    u=rr(.0,1.0);root=surface(s,.714+u*.133,.16,1.87)
    a=V((s*(139-19*u),-54.,357.+rr(-19.,14.)))
    b=V((s*(128.-37*u),rr(-39,-23)-14*u,402.+u*24.+rr(-13,18)))
    c=V((s*(81-29*u+rr(-14,14.)),rr(-61,-32),rr(439,482)))
    edge.line([root,a,b,c],lambda t:.293*(1.-t*t),23,3,haircolor(rr(.071,.46)))
  for j in range(39 if p.fine else 11):
   u=rr(.435,.55);a=surface(s,u,.085,.9);w=rr(0,1)
   b=V((s*143,63-21*w,347+9*w));c=V((s*127,61+21*w,382+w*50));d=V((s*rr(110,155),75+rr(-34,31),rr(441,551) if i<3 else rr(365,411)))
   edge.line([a,b,c,d],lambda t:.24*(1.-t*t),21,3,haircolor(rr(.05,.43)))
 # 独立发髻，由多圈起伏的发绺绾成
 core,rad,rot=[((0,-141,66),(126,83,66),.15),((0,-190,278),(120,65,118),.22),((-10,-133,83),(137,106,95),-.15),((0,-131,83),(88,67,69),-.37)][i]
 center=V(core)
 def coil(u,v,raiseby=0):
  a=TAU*u;b=pi*(v-.5)*.999
  a+=.21*sin(2*b)+rot*.72
  intensity=sin(a*8+b*.35)*2.65+1.87*cos(33*a+2*b)+1.2*cos(a*55+b*3.8)+raiseby+3.1*sin(a*5+b*3.8)
  intensity*=cos(b)**.69
  x=sin(a)*cos(b)*(rad[0]+intensity);d=cos(a)*cos(b)*(rad[1]+intensity);y=sin(b)*(rad[2]+intensity)
  return center+V((x,d*cos(rot)-y*sin(rot),y*cos(rot)+d*sin(rot)+10.3*g(x/29.)*(i==0)))
 mass.grid(lambda u,t:(coil(u,t),None,haircolor(.236+.072*sin(279*u+3*t))),165,59,True,True)
 for j in range(311 if p.fine else 63):
  u=r.random();b=rr(.7,2.55);w=rr(.14,.42)
  thread.wire(lambda t:coil(u,.04+.89*t,b),lambda t:w*sin(pi*t)**.47,17,3,haircolor(rr(.09,.53)))
 # 发绳下被扎拢的发束
 if i!=1:
  mass.glob((0,-109,92),(81,49,53),55,36,col=haircolor(.12))
  for j in range(129 if p.fine else 28):
   u=r.random();v0=rr(.11,.31);v1=rr(.72,1.);a=rr(1.3,6.7);phase=rr(0,6.28)
   thread.wire(lambda t:coil(u+.024*sin(t*6+phase),mix(v0,v1,t),a*sin(t*pi)),lambda t:.236*sin(t*pi)**.55,23,3,haircolor(rr(.145,.569)))
  for s in [-1,1]:
   for j in range(54 if p.fine else 12):
    root=surface(s,rr(.685,.81),.092,1.33);w=r.random()
    a=V((s*(126.+7*w),-58.-15*w,364.+28.*w))
    b=V((s*108.,-39.+rr(-12,12),409.+rr(-2,21)))
    c=V((s*rr(80.,116.),rr(-56,-11),rr(451.,511.)))
    edge.line([root,a,b,c],lambda t:.224*(1.-t*t),21,3,haircolor(rr(.082,.51)))
 mass.done();thread.done();edge.done()
 # 束发绫带与簪
 band=mat(p.name+' · 发带',[0x762625,0x1c2b45,0x2f201c,0x243452][i],.69,.17,velvet=.116,bump=.00032,scale=880)
 bow=p.batch('束发绫带',band)
 def ribbon(u,v):
  a=TAU*u
  z=1.+.009*sin(23*v+1.86*sin(2*a))+.007*cos(17*a)*sin(2.8*v)+.007*cos(v*49.+3.*sin(5.*a))+.006*cos(v*11.-3.*sin(2*a))
  if i==1:return (sin(a)*124*z,-174+22*v+cos(2*a)*4,270+117*cos(a)*z)
  rad=[92,92,116,73][i]
  return (sin(a)*rad*z,-115+cos(a)*(74.+v*1.5)*z+31*v,84+39*v-46.*cos(a)*z+sin(3*a+v)*2.71-10.*sin(a)**2)
 bow.grid(ribbon,128,38,True,True)
 if i!=1:
  for k in range(9):
   f=.082+.098*k
   bow.wire(lambda t:V(ribbon(t,f+.027*cos(t*TAU+f*8)))+V((1.1*sin(TAU*t),1.2*cos(TAU*t),-.6)),.98 if k in [3,5] else .57,82,6)
 bow.done()
 if i!=3:
  pinM=mat('簪 · 金铜',0xd89b52,.245,.52,metal=.86) if i==0 else mat('簪 · 玉',0xc8d8ba if i==1 else 0xefd8b7,.295,.36,coat=.22)
  pin=p.batch('簪',pinM)
  a,b,c=[((-129,-101,99),(140,-132,82),(151,-132,81)),((-142,-180,193),(130,-164,192),(141,-164,192)),((-108,-105,106),(156,-81,89),(168,-80,87))][i]
  pin.line([a,b,c],lambda t:2.8+1.8*t,17,14)
  pin.glob(c,(8.,8.,8.) if i==0 else (19.,7.,7.));pin.done()
