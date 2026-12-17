"""实景摄影计划。拱桥上的相遇、穿过桥洞的长镜、星夜汴京。"""
from pathlib import Path
import sys;sys.path.insert(0,str(Path(__file__).resolve().parent))
from air import *
def skylineback(col,night=False,azimuth=0.,elevation=.12,size=2.08,power=2.1,mid=(0,0,0),height=1.):
 # 远天环绕在离河心 168 米外的布景上。竖拍的上缘渐入天顶色，保住月面与云层走向。
 ri=168.
 source=6 if night else 7
 sky=Batch('月夜 · 天幕' if night else '水天 · 朝霞',lightmat('远天 · 纱'+str(source)+'-'+str(power),strength=power,image=source),XYZ,None,col)
 xr=.699 if night else .356;yr=.661 if night else .29
 def position(u,t):
  c=2.38*(u-.5)+.5
  v=2.171*(t-.18)+2.49*sm(.714,1.,t)
  a=azimuth+(c-xr)*size
  z=ri*(elevation+(v-yr)*size/3.*height)
  p=V(mid)+V((ri*sin(a),ri*cos(a),z))
  if c<0:c=-c*.313
  if c>1:c=1.-(c-1)*.268
  v=max(0.,v)
  fade=sm(.874 if night else .817,1.123 if night else 1.11,v)
  k=.86 if night else .77
  texV=v if v<=k else k+(1.-k)*(1.-exp(-(v-k)/(1.-k)))
  return p,(c,texV),(fade,fade,fade)
 sky.grid(position,201,124)
 o=sky.done()
 m=o.data.materials[0];nt=m.node_tree;n=nt.nodes;L=nt.links.new
 emit=next(item for item in n if item.type=='EMISSION');color=emit.inputs[0].links[0].from_socket
 def addnode(name,x,y):
  a=n.new('ShaderNode'+name);a.location=(x,y);return a
 vc=addnode('VertexColor',-1036,407);vc.layer_name='釉色'
 coord=addnode('TexCoord',-1284,876)
 noise=addnode('TexNoise',-1012,782);noise.inputs['Scale'].default_value=.027
 noise.inputs['Detail'].default_value=4.
 noise.inputs['Roughness'].default_value=.57
 L(coord.outputs['Object'],noise.inputs[0])
 zenith=addnode('MixRGB',-608,686)
 L(noise.outputs['Fac'],zenith.inputs[0])
 zenith.inputs[1].default_value=(*hexv(0x010817 if night else 0x0c444c),1)
 zenith.inputs[2].default_value=(*hexv(0x061a34 if night else 0x2a6665),1)
 blend=addnode('MixRGB',36,296)
 L(vc.outputs[0],blend.inputs[0]);L(color,blend.inputs[1]);L(zenith.outputs[0],blend.inputs[2]);L(blend.outputs[0],emit.inputs[0])
 return vis(o)
def dramatize(col,night=False,mode=3):
 if night:
  env(0x547cc9,.276)
  sun(col,'月照 · 银',(.039,.639,.715),1.13,0x8cb7f1,7.471)
  area(col,'夜水反照',(-1.33,-11.,8.87),(1.,.0,4.2),19.72,1176.,0xffab5e)
  area(col,'远方的月',(-5.,33.,18.),(0.,19.,.0),32.,4263.,0x72acff)
  for y in [-16.,2.91,23.446,47.186]:
   for s in [-1,1]:
    area(col,'沿河夜市',(14.426*s,y,6.1),(21.*s,y,5.3),11.379,1811.,0xff8939,6.611)
    area(col,'点灯入水',(17.341*s,y,4.),(8.53*s,y,0),6.34,628.,0xff6728,11.)
  return
 evening=mode!=3
 env(0xc7e1f6 if not evening else 0x92bfdc,.538 if not evening else .437)
 k=.185 if mode==19 else -.207 if mode==3 else .191
 sun(col,'沿河 · 斜阳',(k,1.,.577 if mode!=16 else .448),6.445 if mode!=16 else 7.857,0xffc276 if evening else 0xffcf91,4.63)
 area(col,'桥心回照',(-.86,-18.,14.),(0,0,2.8),19.,6151. if not evening else 5161.,0xffe4c3)
 area(col,'水面的反光',(-2.,10.,10.),(4.61,24.,1.3),17.418,4065.,0xffd3ab)
 area(col,'船头描边',(5.718,2.65,8.84),(-1.,-2.,2.185),8.077,2211.,0xffc67c)
def chinesejunk(col,N,night=False,crew=True,awake=True,detailed=True):
 obj=Junk(col,detail=2 if detailed else 1,night=night).draw(True,True,awake)
 if crew:
  worker=actor(3,False,(-.723,-4.485,deck(-4.485)+.011),fine=False)
  worker.root.parent=obj.root;worker.root.rotation_euler.z=-.56
  for f in sorted(set([1,N]+list(range(3,N,4)))):
   t=(f-1)/24.
   pose(worker,t,(.7+21.*sin(t*.91),-7.-9.61*sin(t*1.864),-3.51*cos(1.733*t)),(.176,.242),blink(t,1.09,3.42),.367,turn=-9.*cos(1.661*t),bend=6.+4.*sin(t*1.647),gesture=(.691,.216,.0),support=(.774,0.,0.),wind=.134,fr=f)
  # 后艄的船夫和长篙
  hullman(obj,N,night)
 return obj
def hullman(obj,N,night):
 r=empty('艄公',obj.root,obj.col,(.29,5.391,deck(5.391)+.021))
 a=Batch('艄公 · 蓑衣和篙',paint('船工 · 远景',.581,.22),XYZ,r,obj.col)
 shirt=0x463728;hat=0xb2823c
 for sign in [-1,1]:
  rod(a,(.126*sign,0,.046),(.071*sign,0,.892),.062,0x3e2817,10,.126)
  a.glob((.124*sign,-.05,.062),(.069,.12,.055),8,6,col=0x281f17)
 revolve(a,(0.,0.,.0),[(.23,.518),(.174,.862),(.141,.903),(.172,.995),(.189,1.28),(.164,1.343),(.06,1.414)],shirt,16)
 rod(a,(0.,0.,.869),(0.,0.,.963),.177,0x26272a,14)
 a.glob((0.,-.04,1.48),(.106,.109,.136),13,7,col=0x955b37)
 revolve(a,(0.,-.04,1.544),[(.013,-.037),(.23,.0),(.242,.013),(.076,.121),(.026,.122),(.002,.186)],hat,26)
 for s in [-1,1]:
  a0=V((s*.167,.0,1.298));a1=V((.189*s+.163,-.094,.922+.19*s));a2=V((.312-.132*s,-.286,1.011+.244*s))
  rod(a,a0,a1,.079,shirt,10,.121);rod(a,a1,a2,.121,shirt,11,.052)
  a.glob(a0,(.093,.092,.096),10,7,col=shirt)
  a.glob(a1,(.119,.116,.121),10,7,col=shirt)
  a.glob(a2,(.049,.067,.056),10,7,col=0xa06039)
 rod(a,(.0,-.299,1.606),(1.906,-.262,-1.92),.024,0x67411c,8,.037)
 a.done()
 for k in sorted(set([1,N]+list(range(3,N,7)))):
  t=k/24.;go(r,k,angles=(.021+.093*sin(t*2.),.046*sin(t*.91),.457+.091*cos(1.721*t)))
def waters(N,i,night=False):
 col=coll('水 · 波光与倒影')
 flow(col,N,night,False,(0.,14.,.0),38.,212.,i!=3,density=1.381 if i in [3,16,17] else 1.02)
 if i in [3,16,17,19,22]:
  x=-4.46 if i==3 else 6.24 if i==16 else 1.384 if i==22 else 3.143
  lensgold(col,N,(x,-5.76,.004),9.7,46,1001,d=1.574,power=4.83 if not night else 2.14,tone=0xffcc75 if not night else 0xff9b21)
  lensgold(col,N,(.645,24.,.004),7.3,32,682,d=1.131,power=6.42 if not night else 3.719,tone=0xffdc96 if not night else 0xffc95b)
  if night:
   for s in [-1,1]:
    lensgold(col,N,(s*10.91,.0,.004),7.6,71.,1460,seed=481+s,d=1.257,power=4.115,tone=0xff7421)
 return col
def well_dressed(crowd,N):
 # 浅景深推至主人公时，只有实建五官与衣纹的角色能进入焦平面。
 globalsc().frame_set(1)
 for ob in list(crowd.objects):
  if ob.name.startswith('过客') and abs(ob.matrix_world.translation.x+.791)<8.7:
   for o in [ob]+list(ob.children_recursive):o.hide_render=True
 for k,(idx,x,y,ang,can) in enumerate([(1,-3.67,-.271,.826,3),(2,-3.27,.421,-1.17,-1),(3,2.11,1.12,-1.91,-1),(1,3.28,.69,-1.763,0),(2,5.43,-.114,-.763,1)]):
  p=actor(idx,False,arched(x,y),fine=False)
  p.root.rotation_euler.z=ang
  if can>=0:canopy(crowd,(.11,-.223,2.096),.71,1.072,can,(-.186,.114,.126),False,True,p.root)
  for fr in sorted(set([1,N]+list(range(3,N,6)))):
   t=fr/24.
   pose(p,t+k,(-17.+11.*cos(t*1.116+k),5.43+4.14*cos(t*2.12+k),1.34*k),(.13,-.136),blink(t,1.08+k*.107),.33+.31*cos(k+t),turn=6.4*cos(t*1.73+k),tilt=.69*sin(t*2.1+k),bend=2.363,gesture=(.19,.471,.311) if can>=0 else (.81,.113,.043),support=(.464,.26,.0),fr=fr)
def farstage(N,i,night=False,scale=1):
 town=coll('两岸 · 木楼与塔')
 crowd=coll('桥上 · 市井')
 crossing=coll('无柱 · 虹桥')
 cinema=coll('天光')
 flag=i in (19,22)
 bridge(crossing,N,night,1)
 walkers(crowd,N,night,1)
 if i==19:well_dressed(crowd,N)
 near=-48. if flag else -23. if i in [16,17,21] else -31.
 dockside(town,N,night,near=near,wide=flag)
 skyline(town,N,night,near=near,wide=flag,focus=7. if i in [16,17] else 0.,lively=True)
 fleets(town,N,night)
 if i==16:
  for o in town.objects:
   if not o.parent and o.name.startswith('塔 · 飞檐') and o.location.x<0:o.location.y+=23.66
 if night:
  misting([town,crowd],152.,0x668ad1,.223,floor=14.,limit=.663)
 else:
  misting([town,crowd],128. if i!=19 else 157.,0xffdaa3 if i==3 else 0xffb378,.387 if i!=3 else .499,floor=15.,limit=.796)
 dramatize(cinema,night,i)
 if i==3:
  skylineback(cinema,False,.023,.172,2.083,2.461)
  swallows(cinema,N,(4.362,5.857,11.191),(-6.481,-1.91,1.323),9,(4.7,1.53,1.547),.88,704)
 elif i==16:
  skylineback(cinema,False,-.527,.155,2.324,2.18)
  swallows(cinema,N,(-4.804,23.6,16.581),(5.482,-.92,.178),6,(4.66,1.6,1.21),1.143,42)
 elif i==17:
  skylineback(cinema,False,.038,.229,2.22,2.481)
  swallows(cinema,N,(.681,32.,6.82),(-3.166,-11.62,1.24),8,(4.221,2.861,1.736),.922,59)
 elif i==19:
  skylineback(cinema,False,.531,.109,2.47,2.844)
  swallows(cinema,N,(1.686,-1.36,11.83),(-5.081,-2.36,1.762),5,(3.361,2.263,1.11),1.367,15)
 elif i==21:
  skylineback(cinema,True,-.213,.274,1.734,1.882)
 elif i==22:
  skylineback(cinema,True,.068,.231,1.748,2.041)
 waters(N,i,night)
 return town,crossing,crowd,cinema
def moving(i,t,u,e):
 if i==3:return (.549-2.061*u,-3.219-6.577*u,.022),-.206-.132*e,79.
 if i==16:
  a=4.369+75.*step(ramp(.053,.912,u))+2.694*g((u-.861)*18.)-.89*g((u-.95)*24.)
  return (.378-.268*u,18.363-9.874*u,.021),-.071+.042*e,a
 if i==17:return (.11-.259*u,8.489-14.183*u,.028),-.029-.036*e,79.369
 if i==19:return (-.149-1.719*u,-5.69-6.741*u,.026),-.065-.296*e,79.369
 if i==21:return (-3.818-.151*u,-24.695-2.641*u,.009),-.341+.234*u,79.369
 if i==22:return (-3.974-.261*u,-20.137-5.676*u,.011),-.107+.099*u,79.369-34.631*e
def vesselkeys(ship,i,f,t,u,e):
 loc,yaw,ang=moving(i,t,u,e)
 loc=V(loc)+Z*(.026*sin(2.633*t)+.017*sin(4.371*t+.986))
 go(ship.root,f,loc,(.009*sin(2.193*t),.016*sin(2.261*t+.741),yaw))
 ship.moveMast(f,ang)
 return ship.root.matrix_basis
def camera_river(cam,i,f,t,u,e,M):
 if i==3:
  eye=(.181+4.924*e,-33.865-14.218*e,10.853-5.087*e)
  target=(-.08-.448*e,-.8+2.821*e,3.066+3.441*e)
  setcam(cam,eye,target,46.73-18.316*e,(-.4,-4.3,.0),4.31,.01-1.729*sin(pi*u))
 if i==16:
  top=M@V((0,-1.02,2.53))
  eye=(12.194-5.753*e,7.924-1.541*e,6.213-4.36*e)
  target=top+Z*(2.996-2.894*e)+Y*(1.76*sin(pi*u))
  setcam(cam,eye,target,23.818+1.67*e,top,3.118,2.87-6.541*e)
 if i==17:
  p=Curve([(0.,-2.61,-15.462,1.07,-.19,-.39,2.814,30.,.0),(.231,1.618,-9.684,.918,.164,1.334,2.173,25.1,-3.35),(.422,3.397,-4.169,.623,1.39,1.637,1.944,21.73,-4.4),(.611,3.27,3.594,.99,2.58,13.647,2.521,21.16,1.74),(.811,1.827,14.,2.537,-.25,33.,5.274,23.784,2.787),(1.,-1.871,27.467,12.821,-.682,58.,12.571,26.913,.78)])
  x,y,z,a,b,c,lens,roll=p(u)
  setcam(cam,(x,y,z),(a,b,c),lens,8.+19.*sm(.487,.891,u),4.434,roll)
 if i==19:
  a=1.991-.349*e;d=5.397+7.983*sm(.0,.611,u)
  center=V((-.791,-2.953-4.077*e,7.485-5.341*e))
  co=center+V((d*cos(a),-d*sin(a),1.487+34.63*e))
  setcam(cam,co,center,46.56-21.38*sm(.051,.726,u),center,1.171+1.559*e,-3.7+9.721*e)
 if i==21:
  eye=(-1.14+2.817*e,-18.223-4.179*e,2.24+8.428*e)
  target=(-1.71+1.415*e,-10.75-2.336*e,3.414+9.431*e)
  setcam(cam,eye,target,43.72-13.71*e,5.21+1.42*e,1.371+1.514*e,2.21-6.84*e)
 if i==22:
  eye=(.39+13.752*e,-29.317-38.364*e,8.69+14.137*e)
  target=(.254-.849*e,8.34+10.39*e,9.57+2.76*e)
  setcam(cam,eye,target,30.91-.73*e,target,3.176,1.913*(1.-e))
 camkey(cam,f)
def shoot(i):
 S,N,col,cam=shotsetup(i);night=i in (21,22)
 town,b,c,lights=farstage(N,i,night)
 ship=chinesejunk(coll('主船 · 过桥'),N,night,i!=21,True,i!=21)
 extra=coll('风 · 空中')
 if i==19:
  girl=actor(0,True,arched(-.791,-2.743),fine=False)
  girl.root.rotation_euler.z=-.488
  for f,t,u,e in every_frame(N):
   pose(girl,t,(16.-11.*e,19.+7.*e,-.27-5.*e),(.27,-.41),blink(t,1.073),.83,.247,turn=-2.*e,bend=6.763,gesture=(.044,.671-.421*e,.261+.421*e),support=(.45,.261,.0),wind=.539*sin(3.6*t),fr=f)
  area(lights,'斜照的残阳',(-1.14,-1.23,10.262),(-.79,-2.743,7.9),1.611,271.,0xff9551)
  area(lights,'栏上辉光',(-2.072,-5.49,9.758),(-.79,-2.743,7.9),2.1,187.,0xffdd92)
  drifting(extra,N,seed=891,bounds=((-2.391,-4.711,5.82),(.861,-2.748,9.042)),count=38,direction=(-.721,-1.127,-1.337),wind=.237,sc=.041,petals=True)
 if night:
  ascending(extra,N,-25. if i==21 else -43.,92.,194 if i==21 else 395,205,42.,3.446,1.14,37.,focus=(-2.,-17.5,6.1) if i==21 else (1.,-29.,5.69))
  ascending(extra,N,-7.,111.,252,717,62.,4.83,1.05,41.,True)
  if i==22:
   # 让离镜头最远的一层灯火形成景深，留出月亮边缘。
   ascending(extra,N,36.,135.,323,796,104.,1.17,.612,62.,True)
   for x,y in [(-22.4,-25.17),(25.,-18.),(-29.4,-11.),(19.,-44.),(37.,-33.),(32.17,-13.),(46.,22.),(-33.,13.)]:
    area(lights,'市声 · 红幛',(x,y-2.4,10.5),(x,y+4.5,5.76),14.42,699.,0xff8135)
   drifting(extra,N,1278,((-22.,-47.,3.),(21.,18.,22.7)),544,(.491,.164,.514),0xffca5a,.18,.0476,6.04)
   # 桥面主人公常驻
   girl=actor(0,True,arched(-.791,-2.743),fine=False)
   girl.root.rotation_euler.z=-.33
   pose(girl,1.3,(12.,-7.,2.3),(.24,.354),0.,.78,bend=1.7,gesture=(.137,.778,.058),support=(.51,.234,.0))
  drifting(extra,N,91,((-8.,-21.,1.),(15.,2.,13.7)),281,(.491,.164,.614),0xffc261,.11,.0264,5.413)
  if i==21:
   lamp=luminary(extra,(0,0,0),0,4,1,3.74,1.212)
   for f,t,u,e in every_frame(N):
    go(lamp,f,(-1.74+2.493*e-.485*sin(u*pi),-12.917+1.114*u,2.903+9.821*e),(.118*sin(2.857*t),.145*cos(2.241*t),.71*u))
 if i==17:
  drifting(extra,N,364,((-6.114,3.,.78),(8.,33.,6.675)),206,(.841,-1.624,-.348),wind=.237,sc=.066,petals=True)
  drifting(extra,N,94,((-4.517,-6.,.61),(4.971,23.,5.87)),295,(.873,-.73,.374),wind=.148,sc=.0086,glow=9.78)
  for sign in [-1,1]:
   splash(extra,N,(sign*.63,-6.063,.012),141+sign,161,.474,.074,parent=ship.root)
 if i in [3,19]:
  drifting(extra,N,98,((-13.,-9.,.81),(9.13,5.17,10.211)),171,(.979,-1.561,-.632),wind=.291,sc=.073,petals=True)
 for f,t,u,e in every_frame(N):
  M=vesselkeys(ship,i,f,t,u,e)
  camera_river(cam,i,f,t,u,e,M)
 record(S,i)
if __name__=='__main__':anyshot(shoot)

