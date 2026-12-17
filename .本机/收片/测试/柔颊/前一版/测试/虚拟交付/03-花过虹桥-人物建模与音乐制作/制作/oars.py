"""画舫侧的回应。划水、收桨和敲舷都围绕同一支包铜木桨。"""
from pathlib import Path
import sys;sys.path.insert(0,str(Path(__file__).resolve().parent))
from lanterns import *
def sunlit(col,close=False):
 env(0xabcaff,.514)
 sun(col,'斜阳',(-.213,1.,.546),3.115,0xffad56,6.1)
 area(col,'水光 · 亮面',(.37,-.71,.82),(.0,.0,.04),1.14,13.3,0xe6ebff)
 area(col,'金波 · 轮廓',(-.651,.39,.614),(.0,.0,.0),.278,22.4,0xffac4f,.671)
 area(col,'江面 · 红云',(1.31,.813,.476),(.0,.0,.0),.467,6.813,0xff7628,.123)
 skylineback(col,False,-.091,.114,1.966,2.848)
 if close:
  for ob in col.all_objects:
   if ob.type=='LIGHT' and ob.data.type=='AREA':ob.visible_glossy=False
  lamp=area(col,'近水',(-.31,.124,.061),(.0,.0,.0),.193,.247,0xffdfad)
  lamp.visible_glossy=False
def paddle(col):
 root=empty('木桨 · 由入水点驱动',None,col)
 blade=Batch('桨叶 · 整木',paint('木桨 · 湿杉木',.346,.283,shine=.279,bump=.0017,scale=112),XYZ,root,col)
 bar=Batch('握杆',paint('桨面 · 漆',.367,.283,shine=.216,bump=.000944,scale=85),XYZ,root,col)
 ed=Batch('包边 · 黄铜',paint('桨 · 乌铜',.39,.414,metal=.542),XYZ,root,col)
 cord=Batch('绑绳',paint('湿麻绳',.636,.271,bump=.000621,scale=344),XYZ,root,col)
 wave=Curve([(0.,.065,.006),(.007,.081,.009),(.021,.087,.011),(.044,.089,.012),(.145,.084,.014),(.274,.069,.018),(.401,.052,.02),(.457,.032,.021),(.51,.021,.021),(.576,.019,.019)])
 def frame(u,t):
  h=t*.576;a=TAU*u;w,d=wave(h)
  x=w*math.copysign(abs(cos(a))**.615,cos(a));y=d*math.copysign(abs(sin(a))**.717,sin(a))
  y+=.004*cos(a*2.)*(1.-t)
  tint=beamcol(0x894724,(.979+.12*cos(x*794.1+2.3*sin(32.*t)+h)+.119*cos(319.13*x+.521*cos(19*t))+.076*sin(743*x-31*t))*(.674+.326*sm(.0,.27,h)))
  if h<.056:tint=beamcol(0x57241a,.814+.137*sin(96*u+24.*h))
  if abs(x)<w*.049:tint*=1.291
  return (x,y,h),None,tint
 blade.grid(frame,72,104,True)
 blade.glob((0.,.0,.009),(.081,.009,.015),26,14,col=0x472815)
 for k in range(4):
  w,d=wave(.016+k*.011)
  ed.wire(lambda t:V((w*cos(TAU*t),d*sin(TAU*t),.016+k*.011)),.00287,44,6,0xb78041)
 for j in [-1,1]:
  def raised(t):
   h=.096+.49*t;w,d=wave(h)
   return (.0,j*d-.004*(1.-t),h)
  bar.wire(raised,lambda t:.002+.009*sm(.0,.73,t),33,8,0x502619)
 rod(bar,(0.,0.,.462),(0.,0.,2.761),.0211,0x7b3f20,22,.0245)
 for j,ht in enumerate([.524,.61,1.396,1.592,2.07,2.612,2.723]):
  rod(ed,(0.,0.,ht-.008),(0.,0.,ht+.007),.02431 if ht<1. else .02656,0xd3944b,21)
  if j in (0,2,4,5):
   for k in range(3):
    a0=k*TAU/3.;cycles=[13,0,29,0,18,16,0][j]
    def wrap(t):
     x=t*TAU*cycles+1.71
     radius=.02472+.00087*sin(x*8.+a0)
     return (radius*cos(x),radius*sin(x),ht+.009+t*cycles*.006+.0011*cos(x*8.+a0))
    cord.wire(wrap,.00196,cycles*33,5,0x896441 if k%2 else 0xd29d55)
 for z in [.471,.63,1.611,1.65,1.73]:
  rim(ed,Z*z,.02251,.00331,0x4d1d0c,24,6)
 rod(bar,Z*2.762,Z*2.839,.0261,0x492416,21,.0338)
 for k in [blade,ed,bar,cord]:k.done()
 grain(bar.mat,0x6a3519,2,6.8)
 grain(blade.mat,0x7d3d1d,2,3.61)
 return root
def paddlepose(ob,fr,loc,dir,axis=None,spin=.0):
 z=V(dir).normalized()
 y=V((-.718,-.613,.083)) if axis is None else V(axis)
 x=y.cross(z).normalized();y=z.cross(x).normalized()
 q=Matrix((x,y,z)).transposed().to_quaternion()@Quaternion(Z,spin)
 ob.rotation_mode='QUATERNION'
 if q.dot(ob.rotation_quaternion)<0:q.negate()
 ob.location=loc;ob.rotation_quaternion=q
 kf(ob,'location',fr);kf(ob,'rotation_quaternion',fr)
def aft(col,N):
 hull=Batch('船 · 舷线',paint('船底 · 浸水的杉木',.311,.272,shine=.246,bump=.0023,scale=82),XYZ,None,col)
 for j in range(11):
  y=2.036-.048*j;z=-.189+j*.128
  panel(hull,(0.,y,z),(13.,.133,.123),0x43200e if j<8 else 0x742d14,r=Quaternion(X,.347))
 for j in range(-4,5):slab(hull,(.523*j,1.871,-.13),(.523*j,1.466,1.16),.044,.073,0x482012)
 finish(hull,True,.004)
 for j in range(3):lightcage(col,(-.93+.861*j,1.273,1.436),.216,1 if j%2 else 0,.61,N=N,seed=343+j,power=2.47,fine=False)
def dip(S,N,col,cam):
 sunlit(col,True)
 aft(col,N)
 surface=flow(col,N,False,True,(.0,.0,.0),2.217,3.66,True,density=1.69)
 lensgold(col,N,(-.096,.003,.0),1.34,2.87,437,d=.156,power=3.964)
 drifting(col,N,41,((-.6,.145,.032),(.681,1.2,.803)),85,(.166,.016,.046),0xffc577,.023,.00131,5.31)
 p=paddle(col)
 track=Curve([(0.,-.291,-.041,.132),(.239,-.288,-.11,.084),(.498,-.229,-.143,-.013),(.821,-.111,-.178,-.189),(1.111,.069,-.153,-.211),(1.422,.24,-.119,-.078),(1.611,.319,-.055,.036),(1.764,.331,.0,.111),(1.986,.217,.041,.141),(2.423,-.163,.0,.087),(2.607,-.254,-.084,.014),(2.952,-.229,-.173,-.176)])
 def pt(t):return V(track(t))
 def direction(t):
  v=pt(t);return V((-.144-.68*v.x,.771-.236*v.y,.873+v.z*.24)).normalized()
 def contact(t):
  o=pt(t);d=direction(t);o-=d*o.z/d.z;o.z=.002
  return o
 def turn(t):return .044+.174*sin(3.41*t)+.874*bell(1.556,1.927,2.146,2.573,t)
 splash(col,N,contact,17,187,.344,.067,start=.463,stop=.693)
 splash(col,N,contact,47,132,.241,.189,start=.69,stop=1.446)
 splash(col,N,contact,21,87,.39,.267,start=1.437,stop=1.598)
 splash(col,N,contact,77,99,.367,.193,start=2.594,stop=2.872)
 material=bpy.data.materials['水滴 · 逆光']
 bs=material.node_tree.nodes['Principled BSDF']
 bs.inputs['Base Color'].default_value=(.89,.964,1.,1.)
 bs.inputs['Transmission Weight'].default_value=.974
 bs.inputs['Roughness'].default_value=.058;bs.inputs['Coat Weight'].default_value=.044
 bs.inputs['IOR'].default_value=1.333
 bs.inputs['Emission Strength'].default_value=.033
 S.cycles.max_bounces=5;S.cycles.transmission_bounces=4
 for node in col.objects:
  if node.name.startswith('溅起 · 水珠'):
   for v in node.data.vertices:v.co*=.391
 # 以桨尖左右边缘的交水线为源，波列依次脱离桨叶。
 a=np.empty((len(surface.data.vertices),3),dtype='f')
 surface.data.vertices.foreach_get('co',a.reshape(-1));xx=a[:,0];yy=a[:,1]
 times=[.496,.563,.697,.81,.96,1.146,1.372,1.51,1.608,2.591,2.751,2.86]
 sources=[contact(tt) for tt in times]
 radii=[np.sqrt((xx-c.x)**2*1.119+(yy-c.y)**2*.924+.0001) for c in sources]
 for fr in range(11,N+2,2):
  tm=(fr-1)/24.;val=np.zeros_like(xx)
  for k,at in enumerate(times):
   u0=tm-at
   if u0<0 or u0>1.54:continue
   d=radii[k];edge=d-.036-u0*.572
   v=.0127*exp(-2.81*u0)*np.exp(-11.91*np.abs(edge))*(1.-np.exp(-d*46.))
   val+=v*np.cos(81.425*edge)*np.exp(-np.maximum(.0,edge)*21.)
  c=contact(tm);sd=np.sqrt((xx-c.x)**2+(yy-c.y)**2)
  amount=sm(.06,-.04,pt(tm).z)
  val+=.022*amount*np.exp(-((sd-.064)/.037)**2)*(.72+.28*np.sin(xx*23.437+tm*17.)*np.cos(yy*43+tm*14.))
  co=a.copy();co[:,2]+=val
  key=surface.shape_key_add(name='压水 · %02d'%fr,from_mix=False)
  key.data.foreach_set('co',co.reshape(-1))
  for f,value in [(fr-2,.0),(fr,1.),(fr+2,.0)]:key.value=value;kf(key,'value',f)
 for f,t,u,e in every_frame(N):
  co=pt(t);d=direction(t)
  paddlepose(p,f,co,d,spin=turn(t))
  focus=co+d*(.083+max(.0,-co.z/d.z))
  target=focus.lerp(contact(t),.56)
  eye=target+V((-.463+.764*e,-.796-.186*sin(3.544*u),.466-.197*e))
  setcam(cam,eye,target,56.871+10.437*e,focus,6.31+1.64*e,-3.843+2.613*sin(4.96*u))
  camkey(cam,f)
def signal(S,N,col,cam):
 sunlit(col)
 p=paddle(col)
 q=Batch('船舷 · 旧红漆',paint('油木 · 纹',.437,.291,shine=.179,bump=.00231,scale=158),XYZ,None,col)
 scuff=Batch('桐油与裂纹',paint('木纹',.446,.283),XYZ,None,col)
 nails=Batch('黄铜包角',paint('铁与铜',.36,.34,metal=.534),XYZ,None,col)
 ropes=Batch('系缆 · 湿苎麻',paint('苎麻绳',.677,.21,bump=.000913,scale=387),XYZ,None,col)
 r=random.Random(53);rr=r.uniform
 for j in range(3):
  panel(q,(0.,.0,-j*.139-.069),(4.411,.176,.137),[0x723219,0x4e2612,0x54220f][j])
  panel(q,(0.,-.088,-j*.139-.118),(4.411,.018,.019),0xd17c33 if j==0 else 0x392312)
  for k in range(62):
   x=rr(-1.,1.);d=rr(.021,.31);h=rr(-.131,-.013)-.139*j
   scuff.line([(x,-.08842,h),(x+d*.279,-.08835,h+rr(-.006,.006)),(x+d,-.08819,h+rr(-.008,.008))],rr(.00031,.00116),8,4,beamcol(0x421812,rr(.76,3.6)))
 for k in range(93):
  x=rr(-.534,.442);d=rr(.049,.33);w=rr(-.081,.086)
  scuff.line([(x,w,-.00033),(x+d*.59,w+rr(-.004,.004),-.00057),(x+d,w+rr(-.004,.004),-.00047)],rr(.00026,.00085),8,4,beamcol(0x572215,rr(.71,2.371)))
 for j in range(-5,6):
  x=j*.27+.129
  rod(nails,(x,-.088,-.061),(x,-.096,-.061),.0084,0xc2833a,14,.006)
  nails.glob((x,-.096,-.061),(.006,.0019,.006),10,4,col=0xe9ad57)
  for k in [-1,1]:
   rod(nails,(x,.059*k,-.001),(x,.059*k,.002),.0061,0xb1763a,13)
 for side in [-1,1]:
  x=.297*side-.027
  rod(q,(x,.094,-.367),(x,.094,.121),.049,0x572a17,18)
  rod(nails,(x,.094,.094),(x,.094,.139),.053,0x9d682e,21)
  nails.glob((x,.094,.134),(.052,.052,.021),19,9,col=0xce8a41)
  for j in range(2):
   def spool(t):
    a=t*TAU*8;rr0=.056+.00213*sin(a*11.+j*pi)
    return (x+rr0*cos(a),.094+rr0*sin(a),-.031+t*.122+.0021*cos(a*11.+j*pi))
   ropes.wire(spool,.0057,488,7,0x9b733b if not j else 0xca9956)
  for j in range(4):
   def loop(t):
    a=TAU*t;sn=sin(a);cs=cos(a)
    return (x-.069*side-j*.0131*side+.036*sin(a+.133*j),.008+.138*math.copysign(abs(cs)**.784,cs),-.113+.16*math.copysign(abs(sn)**.395,sn))
   ropes.wire(loop,.00741,55,7,0xb3814e)
 grain(q.mat,0x512518,0,3.427)
 silk(ropes.mat,1,484,.37,.00057)
 finish(q,True,.0054);nails.done();scuff.done();ropes.done()
 spawn=coll('船货')
 boat=Junk(spawn,(.542,8.04,-1.136),.151,detail=1).draw(True,True,False);boat.moveMast(1,3.6)
 panel0=Batch('船底 · 甲板',paint('柚木上油',.431,.244,shine=.125),XYZ,None,col)
 for j in range(18):
  panel(panel0,(0.,.279+.221*j,-.539),(5.,.217,.134),r.choice([0x794320,0x562812,0x482814]))
 finish(panel0,True,.008)
 area(col,'打亮麻绳',(.244,-.339,.516),(.0,.0,.06),.71,1.215,0xffd396)
 for j in range(2):lightcage(col,(-.84+1.764*j,1.264,1.138),.191,j,.417,N=N,seed=78+j,power=4.116,fine=False)
 for j,when in enumerate([.538,1.584]):
  splash(col,N,(-.016+j*.041,.008,.005),184+j,47,.086,.211,start=when-.01,stop=when+.041)
 bs=bpy.data.materials['水滴 · 逆光'].node_tree.nodes['Principled BSDF']
 bs.inputs['Transmission Weight'].default_value=.946
 bs.inputs['IOR'].default_value=1.333;bs.inputs['Roughness'].default_value=.071
 drifting(col,N,132,((-.61,.0,-.09),(.446,.551,.361)),94,(.176,.013,.139),0xffb555,.044,.00119,6.614)
 path=Curve([(0.,.146,-.141),(.188,.163,-.107),(.416,.122,-.071),(.542,.0,-.02),(.648,.061,.001),(.916,.11,.018),(1.23,.163,.046),(1.437,.111,.033),(1.584,.0,.021),(1.661,.045,.012),(1.857,.074,.014),(2.12,.14,.083),(2.39,.229,.161)])
 for f,t,u,e in every_frame(N):
  h,x=path(t)
  a=V((.439-.144*e,1.,.144+.61*h)).normalized()
  tip=V((x,.0,.043+max(.0,h)))-a*1.48
  paddlepose(p,f,tip,a,spin=t*.173)
  target=V((x*.381,-.017,.021+h*.38));k=.00231*(g((t-.611)/.056)+g((t-1.651)/.052))
  left=.657-1.133*e
  eye=target+V((sin(left)*.753,-cos(left)*.753,.232+.238*e+k))
  setcam(cam,eye,target,68.614+4.891*e,(x,-.021,.051+max(.0,h)),5.14,5.14-8.461*e)
  camkey(cam,f)
def ferryman(i,S,N,col,cam):
 night=i==24
 q=actor(3,False,fine=True,sing=night);lvl=q.eyeLevel
 q.root.scale=(1.083,1.093,1.)
 q.head.scale=(.957,.951,1.)
 if night:
  riverlight(lvl)
  far=coll('晚渡')
  skylineback(far,True,-.071,.176,1.37,1.63)
  for k in [-1,1]:
   lightcage(far,(k*.644,.138,1.618-.216*k),.153,0 if k<0 else 1,.679,N=N,seed=512+k,power=4.684,fine=True,bulbpower=4.7)
   House(far,(k*8.714,10.964,-.773),-k*.511,True,1,911+k).standing(8.77,4.11,2,True)
  sky=coll('灯火倒影')
  ascending(sky,N,3.,41.,108,133,16.,1.673,.411,14.21)
  flow(far,N,True,center=(0.,4.18,-.77),length=29.,density=.512)
  for k in range(4):sampan(far,(-8.+4.113*k,7.116+k*2.438,-.81),.713*sin(k*7.),True,33+k,.84)
  dust(col,N,i,True)
 else:
  palette('日暮',lvl)
  area(col,'映回的晨光',(-.313,-.71,lvl+.131),(0,0,lvl),.91,4.214,0xffe2bf)
  sun(col,'逆光',(.44,.847,.667),2.231,0xffcc8b,6.2)
  skylineback(col,False,.377,.088,2.621,2.51)
  flow(col,N,False,False,(.0,25.,-1.149),61.,73.,True,density=.678)
  pier=Batch('船后 · 提岸',paint('沿河石堤',.563,.29),XYZ,None,col)
  for side in [-1,1]:
   panel(pier,(side*17.,13.,-1.376),(19.,31.,1.914),0x774e2b)
   for k in range(23):
    panel(pier,(side*7.416,k*1.08-.7,-.771),(.286,1.04,.764),0x826143)
   for j in range(2):
    sampan(col,(5.57*side,7.13+j*7.236,-1.162),-.116*side,False,245+j*43,.926)
  finish(pier,True)
  House(col,(7.633,29.41,-.65),-.62,False,0,276).standing(8.69,6.46,3,True)
  bank=coll('楼影')
  for j in range(4):
   House(bank,(17.27+j*3.764,8.941-j*3.628,-.438),-1.39,False,0,323+j).standing(8.71,5.836,1+j%2,pavil=True)
  for j in [-1,1]:
   willow(bank,(16.341,4.824+j*3.,-.17),6.35,2.88,N,975+j,True,j>0)
   for k in range(4):
    lightcage(bank,(11.971+j*1.817,5.986+2.744*j+k,.957+.311*k),.177,1,.581,seed=53+k,power=3.44,fine=False)
  misting([bank],47.,0xe29a57,.733,4.74)
  deckcol=coll('落脚 · 艏部')
  boat=Junk(deckcol,(.723,4.485,-deck(-4.485)),.0,detail=2).draw(True,True,False)
  boat.moveMast(1,4.36)
  for side in [-1,1]:
   House(col,(11.71*side,12.831,-.45),-side*.65,False,1,61+side).standing(8.,5.91,2,True)
   willow(col,(8.93*side,10.182,.0),6.144,2.661,N,874+side,True,side>0)
  dust(col,N,i,False)
 for f,t,u,e in every_frame(N):
  if not night:
   lift=sm(.137,1.423,t);shift=sm(.819,2.351,t)
   face=(-24.+38.*lift,-1.21+11.35*(1.-lift)-7.471*shift,-2.463+6.743*lift)
   pose(q,t,face,(.573*sm(.096,.566,t)-.451*shift,-.417+.873*sm(.147,.687,t)),blink(t,.271,2.113),.071+.513*shift,.343*lift,.041+.08*lift,turn=-9.816+27.411*shift,bend=7.18-8.441*lift,gesture=(.379,.23,.221),support=(.441,.073,.031),wind=.56*sin(t*3.4),fr=f)
   ph=-.907+.639*e;d=1.447-.196*e
   target=eyeall(q).lerp(eyeall(q,1),.516)+V((.031+.051*lift,.0,-.081+.044*e))
   loc=(sin(ph)*d,-cos(ph)*d,1.465+.076*sin(pi*u)+.016*sin(4*t))
   setcam(cam,loc,target,57.36+11.221*e,eyeall(q),4.813,-2.614+2.773*e)
  else:
   lift=sm(.173,1.476,t);curious=bell(.693,1.746,2.141,2.965,t)
   pose(q,t,(2.+17.721*lift,7.731-13.224*lift,-2.793-5.843*curious),(.183+.266*lift,-.57+.814*sm(.047,.697,t)),blink(t,.477,2.389),.317+.569*lift,.153+.639*curious,.094,turn=7.011-1.03*lift,bend=2.2-1.24*lift,gesture=(.241,.263,.071),support=(.197,.08,.011),wind=.476*sin(t*3.),fr=f)
   # 对问句作一个侧头回应
   talk=Curve([(0.,.031),(.615,.0),(.769,.25),(.877,.391),(1.037,.06),(1.16,.161),(1.27,.091),(1.42,.351),(1.63,.071),(1.79,.43),(2.216,.204),(2.44,.03)])(t)[0]
   register(q,{'启唇':talk,'圆唇':.381*bell(.831,.98,1.148,1.279,t)},f)
   ph=-.131-.284*e;d=1.267+.143*e
   loc=(sin(ph)*d,-cos(ph)*d,1.493+.041*e)
   target=eyeall(q).lerp(eyeall(q,1),.5)+X*.083-Z*.063
   setcam(cam,loc,target,84.6-4.773*e,eyeall(q),5.861,-1.776+2.41*e)
  camkey(cam,f)
def shoot(i):
 S,N,col,cam=shotsetup(i)
 if i==12:dip(S,N,col,cam)
 elif i==14:signal(S,N,col,cam)
 else:ferryman(i,S,N,col,cam)
 record(S,i)
if __name__=='__main__':anyshot(shoot)

