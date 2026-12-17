"""商埠、两岸的屋舍、塔影与货船。"""
from crossing import *
def repeated(source,loc,angle=0.,size=1.,parent=None):
 def copyall(src,par):
  o=item(src,src.location)
  o.parent=par
  for child in list(src.children):copyall(child,o)
  return o
 o=copyall(source,parent)
 o.location=loc
 o.rotation_euler.z=angle
 o.scale=size if hasattr(size,'__len__') else (size,)*3
 return o
def spire(col,p,night=False,stories=7,radius=5.418,yaw=.174,seed=247):
 r=random.Random(seed)
 root=empty('塔 · 飞檐',None,col,p);root.rotation_euler.z=yaw
 ash=Batch('白石台基',paint('塔 · 砖石',.652,.19),XYZ,root,col)
 pillar=Batch('木柱',paint('塔 · 柱与廊'),XYZ,root,col)
 tile=Batch('深青琉璃瓦',paint('塔 · 青琉璃',.32,.353,shine=.22,metal=.127),XYZ,root,col)
 gold=Batch('铜刹与垂铃',paint('塔 · 缨络',.27,.311,metal=.494,emit=.16),XYZ,root,col)
 light=Batch('纸窗',lightmat('檐下灯色 · 塔'+str(night),strength=4.456 if night else .265,dye=True),XYZ,root,col)
 u=radius
 n=8;h=.471*u
 def turn(a):return X*cos(a)+Y*sin(a)
 revolve(ash,(0.,0.,0.),[(1.176*u,0.),(1.148*u,.165*u),(1.082*u,.249*u),(.916*u,.319*u),(.917*u,.504*u)],0x695747,n)
 z=.332*u
 for l in range(stories):
  rr=u*(.94-.039*l)
  h0=h*(1.351 if l==0 else 1.-.033*l)
  for j in range(n):
   a0=TAU*j/n;a1=TAU*(j+1)/n;x=turn(a0);x1=turn(a1)
   v=turn((a0+a1)*.5)
   A=x*rr*.627+Z*z;B=x1*rr*.627+Z*z
   C=x*rr*.812+Z*z;D=x1*rr*.812+Z*z
   slab(pillar,A+Z*(h0*.516),B+Z*(h0*.516),.29,h0*1.03,0x923016)
   for k in [0,1,2]:
    m=A.lerp(B,(k+.5)/3.)+Z*h0*.526+v*.191
    slab(light,m-(B-A)*.122,m+(B-A)*.122,.042,.752*h0,r.choice([0xff8325,0xff9844,0xffbe6e,0xb03c11]) if night else 0x674321)
    for sign in [-1,1]:
     slab(pillar,m+v*.044+(B-A)*sign*.042-Z*h0*.39,m+v*.044+(B-A)*sign*.042+Z*h0*.39,.043,.054,0x5e2310)
   rod(pillar,C,C+Z*h0,.027*u,0x622b1a,9)
   for dv,ht,tone in [(.028,.122,0x471804),(.152,.073,0x832e12),(.246,.061,0xa44210),(.77,.081,0x763014),(.858,.053,0xad873f),(.911,.071,0x2e432f)]:
    slab(pillar,C+Z*(dv*h0),D+Z*(dv*h0),.154*u*.25,h0*ht,tone)
   for k in range(8):
    m=C.lerp(D,k/8)
    slab(pillar,m,m+Z*.246*h0,.056,.053,0x742c17)
   def face(s,t):
    rad=rr*(1.171-(.465 if not l==stories-1 else 1.17)*t)
    ht=z+h0*(.967+(.415 if l<stories-1 else 1.65)*(.285*t+.715*t*t)+.244*abs(s*2-1.)**3*(1.-t))
    return x.lerp(x1,s)*rad+Z*ht
   def surface(s,t):return face(s,t),None,beamcol(0x244248,.733+.244*cos(s*TAU*12)+.082*sin(t*115))
   tile.grid(surface,24,8)
   for k in range(13):
    tile.wire(lambda t:face(k/12.,t),.022*u if not k else .0062*u,8,5,0x263436 if k else 0xa68749)
   for d,tone in [(0.,0x304241),(-.107,0xbb8729),(-.146,0x783116)]:
    pillar.wire(lambda s:face(s,0)+Z*d,.061 if d==0 else .046,12,6,tone)
   e=face(0.,0.)
   gold.line([e,e+x*.063*u+Z*.124,e+x*.111*u+Z*.143*u],lambda t:.089*(1-t)+.016,8,6,0xc9973b)
   rod(gold,e,e-Z*.51,.023,0xdca351,6)
   light.glob(e-Z*.463,(.124,.124,.176),8,6,col=0xffb940)
  z+=h0*1.224
 z+=h0*1.308
 rod(gold,Z*(z-.56),Z*(z+u),.127,0xb4731f,12,.023)
 for j in range(9):
  rod(gold,Z*(z+j*u*.074),Z*(z+j*u*.074+.093),(.187-.016*j)*u,0xc69437,14)
 gold.glob(Z*(z+u*.787),(.142,.142,.263),11,6,col=0xd6a447)
 finish(ash,True);finish(pillar,True);tile.done();gold.done();vis(light.done())
 return root
def dockside(col,N,night=False,seed=527,near=-38.,far=93.,wide=False,focus=0.):
 r=random.Random(seed);rr=r.uniform
 footing=Batch('沿岸 · 砌石',paint('河堤 · 青石',.624,.229,bump=.015,scale=18.),XYZ,None,col)
 soil=Batch('沿河大街',paint('沿河 · 灰土',.653,.163,bump=.0052,scale=16),XYZ,None,col)
 pier=Batch('栈桥 · 倚栏',paint('栈桥 · 木',.517,.225,bump=.0024,scale=52),XYZ,None,col)
 posts=Batch('栈桥 · 靠桩',paint('水线 · 桩木',.442,.296,shine=.092),XYZ,None,col)
 lintel=Batch('栈桥 · 系缆柱',paint('缆绳'),XYZ,None,col)
 lite=Batch('远处灯笼',lightmat('檐下灯色 · 岸'+str(night),strength=6. if night else 1.5,dye=True),XYZ,None,col)
 swatches=[0x8d7e68,0x836e5d,0x8a775e,0x7b6952,0x978877,0x84725e]
 palette=[0x753920,0x48291a,0x743b21,0x63361f,0x48291b]
 turnouts=[-37.,-22.,-9.28,10.54,21.606,36.207,52.7,68.31,76.6]
 for side in [-1,1]:
  rear=173.
  panel(footing,(side*67.914,49.,-.41),(104.,247.,4.792),0x636051)
  panel(soil,(side*69.163,49.,2.019),(106.931,249.,.142),0x948067)
  for j in range(int((far-near)/1.64)+1):
   y=near+j*1.64
   for k in range(4):
    panel(footing,(side*(15.653+.076*k),y+.82*(k%2),.244+.45*k),(.89,1.617,.443),r.choice(swatches))
   panel(footing,(side*15.766,y,1.961),(1.071,1.616,.241),r.choice(swatches))
   if abs(y-focus)<26 or j%4==0:
    for k in range(5):panel(soil,(side*(16.496+1.243*k),y-(k%2)*.82,2.076),(1.239,1.631,.041),beamcol(r.choice(swatches),1.314))
   # 河埠边缘的木栏
   x=15.571*side
   if all(abs(y-d)>2.12 for d in turnouts) and abs(y)>4.746:
    p=V((x,y,2.086));rod(posts,p,p+Z*.81,.068,0x723218,9)
    for k in [.234,.676]:slab(pier,p+Z*k,p+Z*k-Y*1.66,.094,.075,0x783519)
    if j%3==0:
     rod(posts,p,p+Z*2.931,.066,0x462819,8,.05)
     q=p+Z*2.853;pp=q-X*.586*side
     rod(posts,q+X*.104*side,pp-X*.114*side,.039,0x411c0f,8);rod(posts,q-Z*.361,pp,.027,0x612a17,7)
     if abs(y-focus)<19 and y>near:
      lightcage(col,pp-Z*.531,.205,r.choice([0,0,1,3]),.531,N=N,seed=300+j,power=6.34 if night else 2.54,fine=False,bulbpower=16.7 if night else 0)
     else:
      lite.glob(pp-Z*.48,(.19,.19,.255),9,7,col=r.choice([0xff621e,0xff8b1a,0xffcd63]))
   if j%4==0 and abs(y)>5.5:
    p=V((side*15.266,y,-.332))
    rod(posts,p,p+Z*2.682,.124,0x422317,9)
    for a0 in range(3):rim(lintel,p+Z*(2.37+.053*a0),.131,.027,0xb59559,11,5)
  for j,y0 in enumerate(turnouts):
   if y0<near or y0>far:continue
   d=rr(1.796,3.449);w=rr(3.38,5.84)
   x0=side*(15.57-.5*d)
   for k in range(18):
    panel(pier,(x0,y0+w*((k+.5)/18.-.5),.927),(d+.414,w/18.-.012,.119),r.choice(palette))
   for k in [-1,1]:
    x=x0+k*side*(d*.5-.079)
    slab(pier,(x,y0-w*.5-.114,.736),(x,y0+w*.5+.114,.736),.211,.29,0x3d1a0f)
    for hh in [-.462,.0,.462]:
     p=V((x,y0+hh*w,0))
     rod(posts,p-Z*.574,p+Z*1.521,.109,0x422114,9)
     for a in range(4):rim(lintel,p+Z*(1.227+.047*a),.117,.026,0xae7844,10,4)
   for k in range(7):
    panel(pier,(side*(15.882-.274*k),y0-.587,1.981-k*.157),(.3,1.163,.207),0x673416)
   for k in range(5):
    center=V((x0+rr(-.426,.311),y0+w*rr(.088,.352),1.169+int(k>2)*.351))
    panel(pier,center,(.493,.46,.387),r.choice([0x966137,0x834e27,0xbb8442]),rr(-.3,.3))
 for q in [footing,soil,pier]:finish(q,True)
 posts.done();lintel.done();vis(lite.done())
def skyline(col,N,night=False,seed=413,near=-35.,far=85.,wide=False,focus=0.,lively=True):
 r=random.Random(seed);rr=r.uniform
 remotes=[];copies=[]
 for j,(w,d,floors) in enumerate([(8.5,5.7,2),(7.8,5.8,1),(9.1,6.1,2),(8.9,6.5,3),(7.21,6.8,1),(9.1,7.7,2)]):
  loc=(33.1+j*10,99.,2.093)
  h=House(col,loc,.0,night,0,538+j).standing(w,d,floors)
  remotes.append((h.rig,w,d))
 # 临水一排店面
 for side in [-1,1]:
  theta=-side*pi*.5
  y=near-7.7
  idx=0
  while y<far+2:
   idx+=1
   body,w,d=r.choice(remotes)
   y+=w*.5+.327
   pos=V((side*(19.86+.5*d+rr(-.61,.393)),y,2.091))
   if abs(y-focus)<19.43:
    q=int(abs(y-focus)<7.61)*int(wide)+1
    h=House(col,pos,theta,night,q,seed+idx+side*100).standing(w,d,r.choice([2,2,1,3,2]),idx%3==0)
    if idx%2:
     pole=V((side*18.762,y-.337*w,2.096))
     b=Batch('幌子 · 挑杆',paint('幡架'),XYZ,None,col)
     rod(b,pole,pole+Z*3.951,.048,0x3b1c0f)
     rod(b,pole+Z*3.774,pole+Z*3.774+Y, .029,0x88622f)
     b.done();banner(col,pole+Z*3.741+Y*.507,.741,2.18,r.choice([0xab4621,0x16423c,0x9b2913,0xcb8134]),N,412+idx,pi*.49)
   else:repeated(body,pos,theta,(1.,rr(.87,1.186),rr(.932,1.12)))
   y+=w*.5+rr(.591,1.76)
  for layer in range(1,6 if wide else 3):
   y=near+rr(-3,3)
   while y<far+9:
    body,w,d=r.choice(remotes)
    y+=w*.5+.61
    pos=(side*(22.537+10.33*layer+rr(-.896,1.348)),y,2.089)
    repeated(body,pos,theta+r.choice([pi*.5,0.,0.,-.5*pi]),(rr(.966,1.087),rr(.913,1.14),rr(.72,1.336)))
    y+=w*.5+rr(.6,1.82)
  # 塔楼错落，远处一座水门作收束
  if wide or far>=62.:
   spire(col,(-29.181,47.55,2.079) if side<0 else (38.144,75.09,2.079),night,7 if side<0 else 6,4.634 if side<0 else 5.9,.193*side)
   h=House(col,(side*17.792,78.74,2.091),theta,night,1,int(440+side)).standing(10.364,8.451,4,True)
  for k,y in enumerate([-41.,-31.7,-22.3,-12.14,-5.7,6.722,14.81,24.92,35.8,44.,54.9,66.,77.7,89.]):
   if y<near or y>far:continue
   yy=y+rr(-1.019,1.931)
   willow(col,(side*16.264,yy,2.117),rr(5.025,8.478),rr(2.26,3.117),N,308+k*23+side,True,(k+side*2)%5 in [1,2],rr(.0,TAU))
   for a in range(1+(k%2)):
    p=V((side*(17.69+.249*a),yy+2.198+2.061*a,2.099))
    canopy(col,p+Z*2.531,rr(1.127,1.435),2.54,r.randrange(7),(.044*side,.091*sin(yy),yy),False)
    q=Batch('担子 · 河市',paint('河街 · 百货'),XYZ,None,col)
    panel(q,p+Z*.44,(.774,1.68,.789),r.choice([0x7a2c13,0x783818,0x284341]))
    for l in range(5):
     q.glob(p+Z*.914+Y*(l-2)*.314,(.241,.143,.18),8,5,col=r.choice([0xe6ad65,0xdb4d1f,0x832617,0xbba435,0xc68344]))
    q.done()
  if lively:
   for j in range(3 if wide else 2):
    y=focus-4.5+12.5*j+side
    peeps(col,N,seed=33+side+j*99,num=8 if wide else 6,base=(side*17.857,y,2.108),axis=Y,normal=X*.617,maxdist=6.2,night=night)
 # 收在水门
 if far>60.:
  gate=Batch('汴河水门',paint('水门 · 砖'),XYZ,None,col)
  panel(gate,(0,90.,6.72),(48.,4.63,3.716),0x705444)
  for side in [-1,1]:
   panel(gate,(side*14.277,90.,2.221),(17.446,4.611,6.789),0x483d34)
   for x in [5.151,6.036,7.033]:
    panel(gate,(side*x,90.,3.184+.24*x),(1.587,4.678,1.54),0x53452e)
   slab(gate,(side*3.874,90.,5.02),(side*5.75,90.,2.31),4.692,.443,0x85512c)
  panel(gate,(0.,88.,7.653),(45.8,1.013,.961),0x8a4d25)
  # 拱券和水门高楼的吊灯
  for s in [-1,1]:
   for j in range(9):
    x=s*(5.286+j*.854)
    panel(gate,(x,87.585,6.126),(.479,.367,3.543),r.choice([0x68442c,0x805638,0x6d4929]))
    if j%2:panel(gate,(x,87.301,7.816),(.949,.79,.093),0xc19a44)
  for j in range(23):
   a0=(j+.023)*pi/23.;a1=(j+.977)*pi/23.
   def arc(a):return V((5.851*cos(a),87.358,.794+4.433*sin(a)))
   slab(gate,arc(a0),arc(a1),.654,.626,0xbb9268 if j%2 else 0xa87442,Y)
  for j in range(-8,9):
   p=(1.411*j,86.921,7.081)
   lightcage(col,p,.302,0 if j%3 else 1,1.044,N=0,seed=500+j,power=5.44 if night else 1.912,fine=False)
  for s in [-1,1]:
   x=s*8.624
   for k in range(3):
    banner(col,(x+k*.966*s,86.881,7.216),.792,3.442-k*.73,0xb53d12 if k%2==0 else 0x842413,N,321+k+13*s,.0)
  panel(gate,(0.,116.8,-.041),(50.,30.,.14),0x907450)
  finish(gate,True)
  House(col,(0.,90.,8.53),0,night,1,423).standing(18.1,5.219,2,True)
  for side in [-1,1]:House(col,(side*14.6,90.,8.53),0,night,0,321).standing(9.944,5.164,1)
def fleets(col,N,night=False,seed=321,far=80.):
 r=random.Random(seed);rr=r.uniform
 for j,(x,y,yaw,sc) in enumerate([(-11.,-26.,3.041,1.),(11.28,-18.,-.096,.92),(-10.38,-9.,.631,1.12),(10.115,-8.,2.421,.86),(-9.917,9.33,-1.841,.86),(9.7,10.,.416,1.),(-9.372,22.98,.019,1.1),(9.451,26.,2.911,.87),(5.82,39.215,2.817,.891),(-4.62,50.,-.39,1.117),(9.62,57.17,2.994,1.04),(-8.41,66.21,.33,.929),(3.12,74.,-.013,1.24),(-2.47,85.,.553,1.)]):
  if y>far:continue
  if j in [6,8,9,11]:
   obj=Junk(col,(x,y,.0),yaw,sc*.78,0,seed+j,night).draw(mast=j in [8,9,11],load=True)
   if j in [8,9,11]:obj.moveMast(1,7.5 if j!=11 else 42.21)
   p=obj.root
  else:p=sampan(col,(x,y,.0),yaw,night,145+j,sc)
  phi=rr(0.,TAU);v=.759 if j in [2,4,8,9] else .122
  for fr in sorted(set([1,N]+list(range(3,N,5)))):
   t=(fr-1)/24.
   co=V((x,y,.0))+Z*.043*sin(t*2.64+phi)+turn_z(yaw,0.,-v*(t-N/48))
   go(p,fr,co,(.016*sin(t*1.894+phi),.031*cos(t*2.127+phi),yaw+.021*sin(t*1.361+phi)))

