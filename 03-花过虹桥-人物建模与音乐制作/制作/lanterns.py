"""上片的桥上回望与下片的河埠赠花。口形以女声实际音节抽稀为关键帧。"""
from pathlib import Path
import sys;sys.path.insert(0,str(Path(__file__).resolve().parent))
from festival import *
from market import hand,flower,head
def night_market(col,N,mirrored=False):
 r=random.Random(401)
 # 沿河望过去，近景是埠头，左侧青瓦酒楼，右侧是桥下的倒影。
 side=-1 if not mirrored else 1
 ground=Batch('码头 · 老松木',paint('码头 · 甲板木',.534,.246,bump=.003,scale=26),XYZ,None,col)
 timber=Batch('灯架 · 护柱',paint('码头 · 竹竿',.371,.32,shine=.11),XYZ,None,col)
 yarn=Batch('旧缆',paint('缆绳 · 苎麻',.69,.23,bump=.0021,scale=221),XYZ,None,col)
 for j in range(30):
  panel(ground,(side*1.111,j*.218-.71,-.049),(5.544,.214,.098),r.choice([0x7d4725,0x643b21,0x673c24,0x643117]))
 for k,y in enumerate([-.421,1.747,4.483]):
  for s in [-1,1]:
   p=V((side*1.11+s*2.618,y,.0))
   rod(timber,p-Z*2.11,p+Z*1.153,.107,0x411d13,14,.126)
   for j in range(7):rim(yarn,p+Z*(.713+.041*j),.133,.021,0xc09a6b,19,5)
   if k>0:
    for z in [.751,.134]:slab(ground,p+Z*z,p-Y*2.329+Z*z,.106,.094,0x552718)
 pl=V((side*.861,.248,.0))
 rod(timber,pl,pl+Z*2.793,.057,0x662613,14)
 rod(timber,pl+Z*2.486,pl+Z*2.488-.531*X*side,.039,0x41251a,10)
 rod(timber,pl+Z*2.176,pl+Z*2.521-X*side*.464,.02,0x713a14,8)
 lightcage(col,pl+Z*1.852-X*.16*side,.167,0,.636,N=N,seed=2,power=5.941,fine=True,bulbpower=6.741)
 pp=V((-side*1.462,2.184,.0))
 rod(timber,pp,pp+Z*3.41,.069,0x502318,14)
 for j in range(3):
  h=2.321-.629*j
  rod(timber,pp+Z*(h+.32),pp+Z*(h+.32)+side*.48*X,.027,0x512512,9)
  lightcage(col,pp+Z*h+side*.394*X,.161,1 if j==1 else 0,.32,N=N,seed=99+j,power=4.83,fine=False)
 panel(ground,(side*4.,10.,-.04),(8.42,10.414,.107),0x775431)
 finish(ground,True);timber.done();yarn.done()
 for j in range(3):
  x=side*(4.443-j*.441)
  y=4.877+j*7.976
  House(col,(x,y,-.197),-side*.976,True,1 if not j else 0,801+j).standing(7.514,4.62,2,pavil=True)
 for j in range(2):
  House(col,(-side*(9.83+j*.83),17.+j*7.68,-1.568),side*.517,True,0,421+j).standing(9.244,4.919,2+j,True)
 spire(col,(-side*12.72,40.,-1.41),True,5,3.81,seed=210)
 willow(col,(side*1.717,2.726,.03),3.48,1.58,N,491,True,True)
 willow(col,(-side*4.673,12.297,-.19),6.34,2.67,N,307,True)
 flow(col,N,True,center=(0.,7.,-1.381),width=47.,length=44.,density=.513)
 for s in [-1,1]:
  for j in range(2):
   y=4.717+j*4.163
   def curve1(t):
    return V(((t*2.-1.)*7.46,y+1.018*cos(pi*t+2.81*j),2.681+1.589*(2*t-1.)**2-.421*j+.417*sin(t*5.713+.964*j)))
   if s<0:continue
   q=Batch('灯市 · 绞线',paint('岸边系灯线',.577,.211),XYZ,None,col)
   q.wire(curve1,.011,42,4,0x391b17)
   q.done()
   for k in range(17):
    p=curve1((k+.5)/17.)
    lightcage(col,p-Z*.497,.162 if j else .213,[1,2,0,3][(k+2*j)%4],.498,N=N,seed=k+34*j,power=4.82 if j else 6.21,fine=False)
 lights=Batch('船市灯火 · 高低不一',lightmat('檐下灯色 · 水市',strength=6.54,dye=True),XYZ,None,col)
 for j in range(289):
  d=r.uniform(5.61,25.4);y=r.uniform(.061,2.63);x=r.uniform(-.56,.63)*d
  w=r.uniform(.027,.129)
  lights.glob((x,d,y),(.947*w,w,1.36*w),9,6,col=r.choice([0xff7319,0xffaa43,0xff360e,0xffd37a,0xff9d28]))
 vis(lights.done())
 ascending(col,N,5.97,39.,78,107,15.,2.611,.741,14.437)
 skylineback(col,True,.279,.097,1.042,1.536)
 area(col,'船舫暖光',(-2.621,4.841,2.841),(-3.148,4.8,1.424),4.8,186.,0xff8d41)
 sun(col,'新月',(-.321,.956,.447),.946,0x869ff9,4.)
def dust(col,N,i,night):
 drifting(col,N,i*71+19,((-1.421,-.247,.337),(1.526,1.938,2.134)),76,(.117,.029,.182),0xffad37 if night else 0xffce88,.048,.00264,4.8)
 drifting(col,N,i*61,((-3.614,.687,-.01),(3.446,4.87,3.371)),141,(.166,-.118,.176),0xffca59,.161,.00714,5.6 if night else 3.78)
 drifting(col,N,i*89+3,((-1.217,.142,.241),(1.739,2.487,2.344)),27,(-.241,-.216,-.349),wind=.076,sc=.0241,petals=True)
def bridge_stage(col,N):
 # 把桥心移到演员站位，摄影灯与摄像机均沿用人物的局部坐标。
 bridge(col,N,False,1,True)
 walkers(col,N,False,0)
 for q in list(col.objects):
  if not q.parent:q.location-=arched(-.791,-2.743)
 globalsc().frame_set(1)
 for ob in list(col.objects):
  if ob.name.startswith('过客') and abs(ob.matrix_world.translation.x)<4.9:
   for o in [ob]+list(ob.children_recursive):o.hide_render=True
 # 抬高镜头可见远岸。近景留出手与花枝的位置。
 for j in [-1,1]:
  House(col,(j*14.,18.,-4.75),-.43*j,False,0,231+j).standing(9.4,6.37,3)
  willow(col,(7.713*j,13.,-4.4),7.45,2.74,N,417+j,True,j>0)
  bp=V((j*1.439,.347,0.));q=Batch('檐灯灯架',paint('木杆 · 实景'),XYZ,None,col)
  rod(q,bp,bp+Z*2.571,.037,0x4a2e18,10)
  rod(q,bp+Z*2.314,bp+Z*2.314-X*j*.573,.028,0x693510,9)
  rod(q,bp+Z*1.967,bp+Z*2.314-X*.337*j,.018,0x7b3d1a,9)
  q.done()
  lightcage(col,(j*.926,.347,1.507+.13*j),.141,1,.807-.13*j,N=N,seed=431+j,power=2.397,fine=False)
 spire(col,(-5.44,44.,-6.74),False,6,4.19)
 skylineback(col,False,-.199,.123,2.102,2.37)
 sun(col,'夕照',(-.451,.873,.347),3.41,0xffab43,4.481)
 misting([col],47.,0xffbe73,.512,.573)
def vocal(p,tk,f):
 # 唇间开度、收圆和咧唇。唱到“不”先合唇，唱到“送”再渐次收圆。
 phoneme=[(80.17,.016,0.,0.),(80.34,.213,.054,.27),(80.454,.076,.19,.16),
 (80.624,.49,.146,.0),(80.889,.167,.021,.603),(81.014,.272,.015,.816),
 (81.211,.074,.21,.394),(81.382,.342,.231,.157),(81.719,.226,.12,.134),
 (81.843,.006,.036,.0),(81.939,.0,.123,.0),(82.047,.282,.878,.0),
 (82.193,.174,.737,.0),(82.297,.002,.167,.0),(82.377,.0,.0,.0),
 (82.528,.843,.042,.121),(82.717,.767,.073,.216),(83.012,.31,.0,.607),
 (83.18,.021,.033,.387),(83.278,.094,.318,.0),(83.543,.367,.863,.0),
 (83.652,.199,.761,.0),(83.785,.121,.184,.371),(83.948,.321,.018,.712),
 (84.109,.149,.014,.519),(84.24,.761,.0,.221),(84.463,.879,.0,.197),
 (84.694,.637,.0,.282),(84.941,.241,.0,.232),(85.337,.027,.0,.16),(85.783,.011,.0,.112)]
 # 第三次对齐气口。闭口「不、卖」比强拍稍早，尾音落回笑容。
 vals=Curve(phoneme)(tk+.102*sm(81.12,81.97,tk)-.034*sm(84.2,84.91,tk))
 register(p,dict(zip(['启唇','圆唇','展唇'],vals)),f)
def act(p,i,f,t,u,e):
 wind=.41*cos(3.167*t+.194*i)+.12*cos(6.381*t)
 if i==18:
  tip=sm(.417,2.344,t);lift=sm(.634,2.77,t);glance=sm(.41,1.188,t)
  yaw=32.6-47.81*tip+.43*cos(4.561*t)
  pitch=-1.53+18.91*glance+.863*cos(t*3.221)
  gx=-.64*sm(.13,.459,t)+.431*tip+.132*cos(t*1.71)
  gy=.117-.731*sm(.188,.614,t)+.437*tip
  pose(p,t,(yaw,pitch,-3.91+8.479*glance),(gx,gy),blink(t,.524,2.711),.37+.513*tip,.163+.394*tip,.053+.17*sin(pi*u),-7.16-13.*tip,2.294+3.811*tip,.27,(.743-.711*lift,.176+.364*lift,.027+.412*lift),(.68,.176,.0),-.172+.167*lift,.042,wind,f)
 elif i==23:
  up=sm(.764,1.876,t);down=sm(2.129,3.494,t)
  pose(p,t,(18.81-11.391*up-14.91*down,-4.+4.743*up+18.961*down,-4.173+7.147*up),(-.21-.176*up,.436-.463*sm(.517,.863,t)-.741*sm(1.89,2.481,t)),blink(t,.789,2.37),.473+.371*up,.139+.332*down,.023+.172*up,-3.49-4.611*e,2.41*down,.64,(.241-.161*up,.717+.14*up,.032),(.536,.24,.0),-.127+.063*e,.031,wind,f)
 else:
  tk=(cuts[i]['start']+f-1)/24.;s=tk-79.541667
  look=sm(.312,1.44,s);shake=bell(1.011,1.711,2.57,3.331,s)
  smile=sm(2.547,4.479,s)
  give=step(ramp(3.526,5.462,s))
  nod=bell(4.114,4.851,5.367,6.328,s)
  yaw=-13.14+19.71*look+sin(5.669*s-.143)*8.43*shake-11.04*smile
  pitch=8.216-12.48*look+3.14*smile+.694*sin(s*3.)+3.74*nod
  gx=.233-.137*look-.341*shake*cos(5.669*s-1.169)-.291*give
  gy=-.714+1.031*sm(.113,.76,s)-.176*give-.376*nod
  pose(p,s,(yaw,pitch,2.741-6.664*look+8.332*smile-3.88*give),(gx,gy),blink(s,.633,2.707,4.576,6.379),.316+.457*look+.217*smile,.112+.449*bell(.03,.51,1.,1.99,s)+.167*give,.0,-4.11+5.731*look+7.087*give,1.421+3.39*nod+2.316*give,-.184+1.34*give,(.211-.201*look,.743+.221*look-.933*give,.021+.918*give),(.651-.46*give,.241,.211*give),-.119+.081*sin(2.72*s)-.263*give,.014+.041*give,wind,f)
  vocal(p,tk,f)
def take(cam,p,i,f,t,u,e):
 eye=eyeall(p);pair=eye.lerp(eyeall(p,1),.5)
 bloom=flower(p);body=V((0.,0.,1.224))
 if i==18:
  theta=-.817+.91*e;R=1.743-.604*e
  co=(sin(theta)*R,-cos(theta)*R,1.366+.174*e)
  target=pair.lerp(body,.491-.18*e);target.x-=.051*e
  setcam(cam,co,target,46.731+19.475*e,eye,2.761+2.271*e,1.31-3.16*sin(pi*u))
 elif i==23:
  ph=.196+.202*e;R=.594+.483*e
  co=(sin(ph)*R,-cos(ph)*R,1.491-.13*e)
  focus=eyeall(p,1).lerp(bloom,.691*sm(.681,.991,u))
  target=pair.lerp(bloom,.032+.423*sm(.321,1.,u))
  setcam(cam,co,target,94.713-21.41*e,focus,5.637+1.1*e,-3.417+4.269*e)
 elif i==25:
  theta=-.349+.571*e;R=1.077+.143*e
  co=(sin(theta)*R,-cos(theta)*R,1.437+.026*sin(3.41*u))
  target=pair.lerp(body,.133+.161*e)
  setcam(cam,co,target,83.-6.174*e,eye,5.612,-1.29+1.936*e)
 else:
  theta=.187-.746*e;R=1.367-.563*e
  co=(sin(theta)*R,-cos(theta)*R,1.381-.064*e)
  track=sm(.243,.963,u)
  target=pair.lerp(bloom,.344+.654*track)
  focus=eye.lerp(bloom,step(ramp(.331,.743,u)))
  setcam(cam,co,target,64.98+23.037*e,focus,4.786+3.627*e,-1.481-2.397*e)
 camkey(cam,f)
def riverlight(lvl):
 env(0x466cab,.258)
 c=coll('灯影 · 两面柔光')
 aim=V((0.,-.06,lvl))
 key=area(c,'灯影 · 大绢罩',(.691,-.763,lvl+.441),aim,1.07,20.67,0xffce96,.872)
 key.data.specular_factor=.17
 fill=area(c,'水面冷反光',(-.67,-.936,lvl+.193),aim,1.42,15.74,0xbad6ff)
 fill.data.specular_factor=.079
 area(c,'烛光勾边',(-.876,.537,lvl+.621),aim,.373,32.47,0xff9146,.679)
 area(c,'月光勾边',(.426,.521,lvl+.64),aim,.604,13.91,0x89bdff)
 area(c,'眼眸 · 初月',(.192,-.713,lvl+.311),aim,.041,.201,0xffe6bc,.103)
 area(c,'掌中海棠',(-.337,-.843,1.672),(-.17,-.353,1.287),.511,2.631,0xffbd7a)
def shoot(i):
 S,N,col,cam=shotsetup(i)
 night=i!=18
 p=actor(0,True,fine=True,sing=i in (25,26))
 if night:riverlight(p.eyeLevel)
 else:palette('日暮',p.eyeLevel)
 stage=coll('河埠 · 灯市' if night else '长桥 · 落日')
 if night:night_market(stage,N)
 else:bridge_stage(stage,N)
 dust(coll('落英与焰火'),N,i,night)
 for f,t,u,e in every_frame(N):
  act(p,i,f,t,u,e)
  take(cam,p,i,f,t,u,e)
 record(S,i)
if __name__=='__main__':anyshot(shoot)

