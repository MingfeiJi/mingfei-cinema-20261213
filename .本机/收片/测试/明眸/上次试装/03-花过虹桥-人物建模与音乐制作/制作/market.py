"""花娘在桥头的一天。统一角色站位、日光、动机和眼神先后。"""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wind import *
def dress(col,N,i):
 wide=i in [4,8]
 # 近景中院落在灯下化成有层次的光斑。大景保留沿街路人与屋脊层次。
 sun(col,'一线日光',(-3.5,4.1,2.9) if i!=15 else (-3.6,5.9,1.8),3.22 if wide else 1.89,0xffc277 if i!=15 else 0xffa451,5.34)
 clouds(col,7,362.,distance=62.,offset=5.6,alt=-8.114,power=1.74,origin=(0,0,1))
 if wide:floorstones(col,(1.3,.0,-.013),16.,14.,128)
 else:
  f=Batch('地面 · 反射',mat('石板',0x645045,.52),XYZ,None,col)
  panel(f,(0.,0.,-.037),(49.,23.,.068));finish(f,True)
 for j,side in enumerate([-1,1]):
  q=House(col,(side*6.144,9.35 if side<0 else 8.13,0),.23*side,nite=not wide,quality=1 if not wide else 2,seed=293+j)
  q.standing(9.4,5.5,2,lanterns=True)
 if wide:
  House(col,(1.63,21.64,0),-.15,False,1,245).standing(16.1,7.33,3)
  for s in [-1,1]:
   for j in [0,1]:
    House(col,(s*(13.84+5.831*j),.65+3.144*j,0.),s*(-.843-.31*j),False,0,563+j).standing(7.11+2.43*j,6.3,2,lanterns=True)
   canopy(col,(s*8.12,.45,2.52),1.44,2.52,1,(.021,-.09,.1),False)
   willow(col,(s*8.14,2.156,0),6.15,2.78,0,947+s,lite=True,cherry=s==1)
  base=Batch('地景 · 街道尽头',mat('湿石板',0x534439,.517,.27),XYZ,None,col)
  panel(base,(0,0,-.18),(88.,65.,.19))
  finish(base,True)
  for j in range(4):
   lightcage(col,((9.+j*.73)*(-1 if i==4 else 1),3.43+j*.189,2.32-.21*sin(j*2.14)),.215,1 if j%2 else 2,1.14,seed=38+j,power=2.63,fine=False)
 else:
  q0=Batch('远处游人身后的栏杆',paint('远处栏杆',.52,.18),XYZ,None,col)
  for zz in [.12,.52,.903,1.077]:panel(q0,(.0,12.39,zz),(28.,.114,.123),0x674029)
  for kk in range(-16,16):panel(q0,(kk*.824,12.37,.596),(.11,.14,1.323),0x542311)
  finish(q0,True)
 if i!=10:
  willow(col,(1.436,3.12,0),4.476,1.329,N,39,lite=not wide)
  willow(col,(-2.55,2.74,0),3.61,1.8,N,43,lite=not wide,cherry=True)
  if wide:willow(col,(-2.01,6.37,0),7.41,3.48,0,289,lite=True)
 if wide:
  for j,x in enumerate([-4.4,3.27,5.6,-6.7]):
   y=.526+2.*sin(j*5.)
   canopy(col,(x,y,2.62),1.44,2.62,[3,1,0,3][j],(.11*cos(j),.15*sin(j),.0),False)
   worktable(col,(x,y-.418,0),1.95,.521,.776,cloth=False)
   for k in range(3):
    weavebox(col,(x+(k-1)*.483,y-.414,.786),.207,.176,True,128+j*3+k,False)
  peeps(col,N,2,9,(0.,5.8,0.),X,Y,7.4)
  for j,(x,y) in enumerate([(-1.774,1.8),(2.42,2.27),(3.26,1.78),(-3.141,2.234)]):
   banner(col,(x,y,2.799),.432,1.54,[0xd56724,0x1c484a,0xf7c286,0x9c331d][j],N,358+j,.29*j)
 canopy(col,(-.824,.237,2.719),1.643,2.721,0,(.028,.085,.0),True)
 for j,(x,y,z) in enumerate([(-1.92,2.14,1.91),(-1.24,2.49,1.736),(1.469,2.683,2.19),(.767,3.42,1.874),(-.635,2.416,1.844),(2.884,1.161,1.8)]):
  lightcage(col,(x,y,z),.16+.015*sin(j*4.71),[2,0,1,0,1,2][j],2.846-z,None,N,seed=732+j,power=3.87+1.51*cos(j*3),fine=False)
 # 灯线
 q=Batch('檐灯两端 · 跨街缆绳',mat('麻绳',0x372319,.473),XYZ,None,col)
 q.line([(-5.7,2.334,3.22),(.0,2.41,2.406),(6.,2.84,3.263)],.019,38,6)
 q.done()
 # 画外水面的点点反光
 b=Batch('远市 · 透窗灯',lightmat('远市 · 点光',strength=8.713,dye=True),XYZ,None,col)
 r=random.Random(459)
 for j in range(188 if not wide else 62):
  x=r.uniform(-6.3,6.6);y=r.uniform(4.21,6.13);z=r.uniform(.556,3.37)
  rad=r.uniform(.006,.039)
  b.glob((x,y,z),(rad,rad,rad*r.uniform(.96,1.83)),7,4,col=r.choice([0xffa129,0xc77532,0xff9d27,0xffdda6,0xffd951,0xd55214]))
 vis(b.done())
 misting([col],36.4 if wide else 37.1,0xf2a55e if i==15 else 0xced7cc if wide else 0xf9c07b,.36 if wide else .236,2.911 if wide else 1.934,.694)
def market(i,N):
 wide=i in [4,8]
 col=coll('开市 · 灯、檐、窗、柳');dress(col,N,i)
 flower=coll('花摊 · 春日买卖')
 w=worktable(flower,(0.,-.784,0),2.353,.558,.794)
 field=Flora(flower,quality=(.45 if i==6 else .231))
 for k,(x,y,z,tones) in enumerate([(-.888,-.763,.806,[3,0,2,2]),(-.414,-.828,.809,[3,1,3]),(.584,-.706,.81,[0,0,4,2]),(1.007,-.894,.819,[4,1])]):
  if i in (5,10,11,15) and k in (0,3):continue
  if i==9 and k<2:continue
  field.arrange((x,y,z),.221 if k!=3 else .161,.184,tones,238+k,density=.994 if i==6 else .719,handle=k==2)
 # 花筐高低差与几枝斜伸的叶
 for j,(p,n,q,k) in enumerate([((-.28,-.75,1.214),(.24,-.8,.161),.044,0),((-.373,-.806,1.219),(.24,-.55,.65),.039,3),((.436,-.67,1.174),(-.74,-.5,.33),.054,2),((-.531,-.754,1.236),(-.51,-.731,.15),.052,1),((.59,-.65,1.201),(.215,-.631,.39),.045,3)]):
  if i==9:continue
  field.bloom(p,n,q,k,j+83)
 if i in [4,8]:
  # 案前的第二层花架，在开市和交谈镜头里形成方向相反的前景视差。
  side=1 if i==4 else -1
  p0=(1.056*side,-2.217 if i==4 else -2.136,.831)
  worktable(flower,(p0[0]+side*.316,p0[1]-.169,.0),1.003,.472,.82,cloth=False)
  field.arrange(p0,.221,.177,[2,2,3,1],254,density=.69,handle=False)
  p1=V(p0)+V((side*.361,-.126,.0));field.arrange(p1,.194,.203,[1,1,0],189,density=.641)
 if i in [4,5,8,15]:
  drifting(flower,N,176+i,((-2.71,.19,.33),(1.92,2.543,2.69)),count=(48 if wide else 22),direction=(.517,-.087,-.259),wind=.067,sc=.021,petals=True)
 drifting(flower,N,568+i,((-1.829,-.346,.521),(1.23,1.171,2.271)),count=168 if not wide else 382,direction=(.118,.0,.049),wind=.023,sc=.00136,glow=5.68)
 return flower
def hand(p,ix=-1,v=(.0,11.,49.)):
 arm=p.gown.arms[ix]
 return p.root.matrix_basis@p.rig.matrix_basis@arm.wrist.matrix_basis@(V(v)*p.gown.s)
def flower(p):return hand(p,-1,(-88.,6.2,39.))
def head(p,pt):return p.root.matrix_basis@p.rig.matrix_basis@p.head.matrix_basis@V(p.co(*pt))
def player(p,i,f,t,u,e):
 # 头部动机与手部略错开。先有抬眼，才有转头。
 phase=t+.169*i
 wink=.0;turn=-2.61;bow=1.017;roll=1.18*cos(phase*1.93)
 hip=.721*sin(phase*1.437);voice=.018;smile=.237;brow=.082
 wind=.76*cos(phase*3.17)+.097*cos(phase*6.81)
 wrist=-.17+.083*sin(phase*2.211);flair=.039*sin(phase*3.1)
 if i in [4,5,6]:
  s=({4:0,5:78,6:196}[i]+f-1)/24.
  look=sm(3.51,5.18,s);call=sm(5.14,6.7,s)
  rise=sm(3.47,5.92,s)*sm(8.72,7.17,s)
  pitch=17.3-18.91*look-2.11*call+.81*sin(3.12*s)+.847*sin(7.13*s)*sm(3.7,6.11,s)
  yaw=-14.1+11.31*look+20.6*call+2.83*sin(s*2.)
  turn=-12.+14.*sm(3.62,6.61,s)-1.18*cos(s*1.74)
  bow=5.33-6.4*look
  gx=-.116+.733*sm(3.48,3.771,s)-.563*sm(4.22,4.93,s)+.36*call
  gy=-.847+1.178*sm(3.323,4.087,s)-.231*sm(5.1,5.663,s)
  wink=blink(s,.774,3.619,5.281,7.783)+.148*(1.-look)
  smile=.131+.293*look+.341*call+.064*sin(3.633*s)
  brow=.33*sm(3.799,4.933,s)+.35*bell(5.713,6.01,6.439,7.06,s)
  voice=.041+.184*bell(3.86,4.41,5.473,6.592,s)+.064*sin(4.17*s)
  g0=(.97*(1.-rise),.914*rise,.0);l0=(.877-.313*look,.061,0.)
 elif i in [8,9,10,11]:
  s=({8:0,9:72,10:148,11:209}[i]+f-1)/24.
  lift=sm(3.62,5.21,s);notice=sm(6.36,7.94,s)
  pitch=11.87+5.11*sin(s*.99)-7.17*notice+1.4*sm(9.,10.,s)
  yaw=-13.55+.978*sin(2.76*s)+26.32*sm(2.617,5.051,s)+11.61*notice-35.7*sm(9.011,11.531,s)
  turn=-3.51+7.65*lift+6.4*notice
  wink=blink(s,.83,3.46,6.431,9.241,11.171)+.214*(1.-notice)
  gx=-.161+.375*sm(2.671,3.066,s)+.693*sm(6.12,6.411,s)-.368*sm(7.44,7.99,s)-1.168*sm(9.02,9.479,s)
  gy=-.801+.891*sm(6.27,6.784,s)-.19*sm(9.053,10.63,s)
  roll+=3.7*sin(1.352*s+.41)*notice
  smile=.131+.197*lift+.336*sm(8.468,10.34,s)
  brow=.193+.16*notice
  bow=3.4-3.86*lift
  g0=(.977-.959*lift,.964*lift,.0)
  gather=.719*bell(.61,2.77,3.449,4.675,s)
  l0=(.69*(1.-gather),gather*.961,0.)
  wrist=-.117+.146*sin(s*2.3)
 else:
  snap=sm(.571,1.881,t);hear=sm(.54,.827,t);goTo=sm(1.617,2.854,t)
  pitch=5.97-11.1*snap+1.68*goTo+.689*sin(4.*t+.6)
  yaw=-9.613+37.9*snap+6.61*goTo
  turn=-2.81+14.111*goTo
  roll=1.41+1.61*sin(1.76*t)
  bow=1.13-2.1*snap
  wink=blink(t,.741,2.573)
  gx=-.369+1.197*hear-.321*snap
  gy=-.566+.963*hear-.163*snap
  smile=.227-.19*hear+.643*goTo
  voice=.063+.257*sm(.71,1.721,t)
  brow=.061+.67*snap-.157*goTo
  g0=(.199+.516*goTo,.751-.516*goTo,0.);l0=(.45+.29*hear,.051,.0)
 if i==5:
  # 女声的第一句。依据演唱中真实的换气、双唇闭合、声母和韵母安放口形。
  a=t+338./24.
  voice,roundness,wide=Curve([
   (14.083,.012,.0,.026),(14.783,.018,.015,.043),(14.942,.153,.01,.217),
   (15.039,.123,.0,.439),(15.184,.263,.014,.816),(15.277,.136,.102,.395),
   (15.417,.103,.363,.0),(15.531,.482,.113,.176),(15.62,.338,.067,.144),
   (15.683,.0,.031,.032),(15.732,.001,.051,.041),(15.819,.817,.0,.15),(15.927,.536,.0,.42),
   (16.031,.151,.439,.03),(16.139,.334,.81,.007),(16.26,.91,.0,.114),(16.367,.272,.0,.283),
   (16.448,.124,.047,.137),(16.536,.239,.0,.654),(16.657,.741,.0,.426),(16.804,.691,.02,.173),
   (16.978,.263,.013,.226),(17.061,.139,.017,.47),(17.207,.717,.011,.271),(17.349,.836,.068,.17),
   (17.474,.442,.021,.11),(17.561,.143,.01,.331),(17.682,.592,.013,.218),(17.857,.929,.0,.133),
   (18.091,.763,.0,.137),(18.324,.613,.026,.281),(18.533,.282,.021,.239),
   (18.683,.044,.026,.142),(18.958,.017,.0,.09)])(a)
  pitch+=.911*voice-1.617*sm(16.49,17.07,a)+1.347*sm(18.,18.646,a)
  brow+=.151*bell(15.847,16.553,16.823,17.137,a)
  smile*=.848
  register(p,{'圆唇':roundness,'展唇':wide},f)
 pose(p,phase,(yaw,pitch,roll),(gx,gy),wink,smile,brow,voice,turn,bow,hip,g0,l0,wrist,flair,wind,f)
def cameraAt(c,p,i,f,t,u,e):
 lvl=p.eyeLevel;ey=eyeall(p,1 if i in [5,11] else -1)
 bloom=flower(p)
 if i==4:
  eye=(2.911-1.943*e,-3.14+.432*e,1.23+.19*e)
  target=(.314-.136*e,-.327+.189*e,1.279+.024*e)
  focus=V((.738,-.728,1.09)).lerp(ey,sm(.08,.61,u))
  setcam(c,eye,target,44.-3.69*e,focus,2.34,.75-1.43*e)
 elif i==5:
  a=radians(16.21-29.1*e)
  d=2.181-.826*e
  cam=(sin(a)*d,-cos(a)*d,lvl+.006-.056*e)
  target=(.057-.097*e,-.049,lvl-.113+.106*sm(.03,.693,u))
  setcam(c,cam,target,66.+8.4*e,ey,4.88+.726*e,-.716+.858*e)
 elif i==6:
  eye=(-1.026+.816*e,-1.832+.197*e,1.35+.219*e)
  focus=V((-.459,-.827,1.124)).lerp(V((-.278,-.766,1.223)),sm(.07,.89,u))
  target=V((-.507+.179*e,-.805,1.022+.16*e))
  setcam(c,eye,target,54.+12.*e,focus,6.73,-3.86+6.56*e)
 elif i==8:
  eye=(-3.46+1.79*e,-3.012+.33*e,1.728-.136*e)
  target=(.169+.021*e,-.516,1.201+.132*e)
  setcam(c,eye,target,37.4+8.61*e,eyeall(p),2.13,-1.13+1.47*e)
 elif i==9:
  wrist=hand(p);cen=mix(wrist,bloom,.427+.104*u)
  eye=(.114-.384*e,-1.239+.012*e,1.392-.26*e)
  target=cen+Z*.004
  setcam(c,eye,target,62.71-5.*e,mix(wrist,bloom,sm(.179,.832,u)),9.13,-3.13+3.*e)
 elif i==10:
  jewel=head(p,(-144.,124.,176.))
  eye=(-.667+.135*e,-.744-.131*e,lvl+.141+.023*e)
  target=jewel.lerp(eyeall(p,-1),.29+.37*e)
  setcam(c,eye,target,115.-8.*e,jewel.lerp(eyeall(p,-1),sm(.18,.886,u)),5.19,-5.61+5.11*e)
 elif i==11:
  a=radians(36.-30.*e)
  d=1.513+.212*e
  eye=(d*sin(a),-d*cos(a),lvl+.041-.087*e)
  target=(.056-.039*e,-.044,lvl-.014-.049*e)
  setcam(c,eye,target,79.-9.54*e,ey,5.121,.74*sin(e*3.))
 elif i==15:
  a=radians(-2.6-34.64*e)
  d=1.432-.201*e
  eye=(d*sin(a),-d*cos(a),lvl-.019-.061*e)
  target=(.003+.056*e,-.057,lvl-.024+.039*e)
  setcam(c,eye,target,87.-13.6*e,ey,6.48,-2.1+3.*e)
 camkey(c,f)
def shoot(i):
 S,N,col,cam=shotsetup(i)
 p=actor(0,True,fine=i not in (4,6,8),sing=i==5)
 c=palette('日暮' if i==15 else '琥珀',p.eyeLevel)
 S.view_settings.exposure={4:-.213,8:-.203,5:.023,10:-.12,11:-.092,15:-.089}.get(i,.079)
 market(i,N)
 lvl=p.eyeLevel
 if i in (4,5,8,10,11,15):
  focus=(0.,.0,lvl)
  warm=.654 if i not in (4,8,15) else .296
  # 灯笼反射在眼里，冷色丝绢在阴影的一侧托住下颌
  key=area(c,'窗边的绢扇',(-.69,-.664,lvl+.29),focus,.888,10.*warm,0xffebd3,.661)
  area(c,'前侧柔光',(.474,-.866,lvl+.154),focus,.777,4.26*warm,0xbfe6ff)
  area(c,'发际线 · 透光',(.43,.34,lvl+.24),focus,.227,20.4*warm,0xffb05a,.447)
  area(c,'眼中映灯',(-.151,-.63,lvl+.156),focus,.101,.576,0xffdb97)
  if i==10:
   area(c,'簪花边的晨光',(-.324,.003,lvl+.241),(-.12,-.1,lvl+.081),.179,1.37,0xffbb76)
  if i==5:
   for fr,t,u,e in every_frame(N):key.data.energy=4.76+4.14*sm(.079,.437,u);kf(key.data,'energy',fr)
 if i in (4,8):
  env(0xe3dcd3,.632)
  area(c,'天穹反光',(.14,-.79,2.56),(-.3,-.692,1.154),2.334,53.,0xffe0bb)
  area(c,'门前',(-1.97,-1.27,2.5),(-.25,-.281,.761),1.641,47.3,0xb0d9ff)
  sun(c,'江面反射',(4.17,-5.1,2.64),1.521,0xffe7c8,22.14)
 if i in (4,8):
  # 街边经过的顾客侧影和身后摊贩分开调度
  a=actor(1,False,(.607,-1.388,0.) if i==8 else (-1.275,-1.441,0),False)
  a.root.rotation_euler.z=radians(-126.1 if i==8 else 143.7)
  b=actor(2,False,(2.39,.77,0),False)
  b.root.rotation_euler.z=-.59
  area(c,'檐下的反光',(-2.1,-2.164,2.012),(0.,0.,1.281),1.741,32.,0xffe6c9)
  area(c,'天井 · 微光',(-.13,3.34,3.64),(0.,-.7,.84),1.52,84.,0xffdcad)
  for f,t,u,e in every_frame(N):
   pose(a,t+.73,(-21.+17.13*e,1.78+13.13*e,2.51*sin(t*2)),(-.11,.15-.7*e),blink(t,1.147),.614,turn=3.44*sin(t*2),gesture=(.74-.24*e,.167*e,0.),support=(.54,.24,0),fr=f)
   pose(b,t+.87,(16.19*sin(t),7.*sin(1.95*t+.61),3.9*sin(t*3)),(.47,-.187),blink(t,.43,2.91),.221,turn=5.43*sin(1.54*t),gesture=(.59,.27,0.),fr=f)
 if i==6:
  area(c,'一方绢灯',(-.68,-1.429,1.854),(-.446,-.765,1.13),.52,12.,0xffc492)
  area(c,'花瓣轮廓',(-.413,-.467,1.298),(-.493,-.866,1.152),.23,4.3,0xffd66d)
  drifting(c,N,19,((-.894,-1.121,1.04),(-.181,-.648,1.77)),13,(.133,-.03,-.173),wind=.017,sc=.019,petals=True)
 if i in [9]:
  area(c,'掌心的暖光',(-.517,-.936,1.54),(-.119,-.34,1.091),.394,5.44,0xffdfa2)
  area(c,'手背的侧光',(-.32,-.106,1.4),(-.061,-.39,1.122),.186,3.833,0xff993f)
 for f,t,u,e in every_frame(N):
  player(p,i,f,t,u,e);cameraAt(cam,p,i,f,t,u,e)
 record(S,i)
if __name__=='__main__':anyshot(shoot)

