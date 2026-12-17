"""汴河上的编梁木拱。世界坐标以桥中心正下方水面为原点，单位米。"""
from vessel import *
from math import atan,hypot,exp,floor,ceil
def ztop(x):
 return 2.107+4.447*(max(0.,1-(x/16.12)**2)**1.131)
def slope(x):return (ztop(x+.012)-ztop(x-.012))/.024
def arched(x,y,dz=0.):return V((x,y,ztop(x)+dz))
def bridge(col,N,night=False,detail=1,ornaments=True):
 r=random.Random(3344);rr=r.uniform
 amber=0xdbac58;cord=0xad824e;black=0x261810;red=0x82240d
 timbers=[0x47200e,0x602512,0x642115,0x4e2012,0x74341b,0x60371b]
 planks=[0x94572e,0x874e27,0x9e6441,0x734222,0x844722,0x9a5835,0x8e5429]
 balusters=[0x8e2e13,0x8a270d,0xad3511,0x9a2b10,0x8d2718]
 a=Batch('穿插的编梁 · 拱腹',paint('松木 · 烟褐',.44,.28,shine=.064,bump=.0061,scale=28),XYZ,None,col)
 b=Batch('横向铺板',paint('桥板 · 胡桃木',.49,.223,bump=.00281,scale=39),XYZ,None,col)
 post=Batch('斗子 · 望柱',paint('朱砂髹漆',.366,.289,shine=.125,bump=.0015,scale=56),XYZ,None,col)
 iron=Batch('铁箍与端头',paint('钉 · 包铜',.407,.36,metal=.42,emit=.043),XYZ,None,col)
 gilt=Batch('描金 · 云头',paint('望柱 · 鎏金',.26,.471,metal=.638,emit=.078),XYZ,None,col)
 ties=Batch('葛绳 · 绞缚',paint('茅草与麻绳',.621,.189,bump=.004,scale=73),XYZ,None,col)
 stone=Batch('桥头压脚石',paint('岸石',.695,.211,bump=.005,scale=22),XYZ,None,col)
 jlamp=Batch('鱼龙灯火',lightmat('檐下灯色 · 虹桥'+str(night),strength=6.13 if night else 1.156,dye=True),XYZ,None,col)
 e=3.39
 for s in [-1,1]:
  panel(stone,(s*15.536,0.,.317),(1.84,7.525,2.783),0x656055)
  for j in range(5):
   for k in range(8):
    panel(stone,(s*(15.56+.106*j),(k-3.5)*.977,.174+j*.395),(1.614-.161*j,.968,.386),r.choice([0x777261,0x736a55,0x83786f,0x56564e]))
  for y in [-3.73,3.73]:
   for k in range(2):slab(stone,(s*(14.34+k*.933),y,-.6),(s*(15.487+k*.537),y,2.04),.462,.431,0x504941)
 # 每股梁在横向穿木两边交替，中心净高约 5.18 m。
 n=15 if detail else 11
 for j in range(n):
  y=(j/(n-1)-.5)*(2*e-.66)
  if j%2:
   xs=[-15.57,-11.95,-6.893,-2.977,2.977,6.893,11.95,15.57]
  else:xs=[-15.57,-10.303,-5.967,0.,5.967,10.303,15.57]
  for k,(x,x2) in enumerate(zip(xs,xs[1:])):
   p=arched(x,y,-.934-.309*abs(x/16)**3);q=arched(x2,y,-.934-.309*abs(x2/16)**3)
   dir=(q-p).normalized()
   slab(a,p-dir*.31,q+dir*.31,.34,.364,r.choice(timbers))
   if j in [0,n-1] or k%3==0:
    for center in [p+dir*.176,q-dir*.125]:
     slab(iron,center-.061*dir,center+.061*dir,.354,.383,black)
   if j in [0,n-1,3,n-4]:
    w=p.lerp(q,.5)
    slab(a,w,arched(w.x,y,-.237),.245,.29,r.choice(timbers))
    for s in [-1,1]:
     slab(a,w-Z*.106,arched(w.x+s*1.623,y,-.27),.235,.219,r.choice(timbers))
 for j in range(23):
  x=(j-11)*1.434
  z=ztop(x)-.498
  panel(a,(x,0,z),(.32,2*e+.787,.324),r.choice(timbers),r=Quaternion(Y,-atan(slope(x))))
  if j%2==0:
   rod(a,(x,-e-.412,z-.61),(x,e+.412,z-.61),.156,r.choice(timbers),10)
  for s in [-1,1]:
   p=V((x,s*(e+.404),z));panel(iron,p,(.334,.081,.335),0x331d11,r=Quaternion(Y,-atan(slope(x))))
   panel(gilt,p+s*Y*.048,(.127,.027,.127),0xc48738,r=Quaternion(Y,.785-atan(slope(x))))
   rod(iron,p+Y*.068*s,p+Y*.148*s,.036,black,8)
   if j%2==0:
    rod(iron,p-.61*Z-Y*s*.064,p-.61*Z+Y*s*.062,.156,0x311c11,11)
    rod(gilt,p-.61*Z+Y*s*.065,p-.61*Z+Y*s*.085,.085,0xbd8241,11)
   if j>0:
    behind=arched(x-1.434,s*(e-.199),-.43)
    slab(a,behind,arched(x,s*(e-.199),-.43),.258,.191,r.choice(planks))
   if j%2==0 and abs(x)>1.:
    slab(a,p-Z*.14-Y*s*.376,p-Z*.874-Y*s*.849,.139,.14,0x67341c)
    for k in range(4):
     ctr=V((x,s*(e+.116-.04*k),z))
     rim(ties,ctr,.214,.019,cord,12,5,Y)
 # 栏杆、寻杖和蜀柱
 for j in range(148):
  x=(j-73.5)*.218
  panel(b,arched(x,0,-.106),(.215*sqrt(1+slope(x)**2),6.937,.211),r.choice(planks),r=Quaternion(Y,-atan(slope(x))))
 for side in [-1,1]:
  y=side*3.277
  for j in range(25):
   x=(j-12)*1.339;c=r.choice(balusters);p=arched(x,y)
   panel(post,p+Z*.389,(.124,.147,1.202),c)
   for h,l,w,tone in [(.117,.141,.192,0x562314),(.241,.036,.147,amber),(.813,.04,.166,amber),(.944,.128,.178,c),(1.017,.046,.197,0xc99543)]:
    panel(iron if tone==amber else post,p+Z*h,(w,w,l),tone)
   revolve(gilt,p,[(.038,1.021),(.067,1.064),(.065,1.113),(.044,1.148),(.001,1.193)],0xdba359,10)
   if j:
    x0=x-1.339
    for off,depth,ht,c0 in [(-.084,.216,.24,red),(.046,.213,.028,cord),(.209,.067,.083,red),(.638,.093,.08,red),(.791,.121,.122,c),(.859,.111,.018,amber)]:
     slab(post if c0!=amber else iron,arched(x0,y,off),p+Z*off,depth,ht,c0)
    for k in range(1,8):
     xk=x0+1.339*k/8.
     slab(post,arched(xk,y,.211),arched(xk,y,.639),.044,.041,0x782311)
     if k in [2,4,6]:panel(post,arched(xk,y,.531),(.071,.076,.071),c,r=Quaternion(Y,.785))
    if night:
     a0=p+Y*.338*side;b0=arched(x0,y+.338*side)
     def chain(v):return a0.lerp(b0,v)-Z*(.13+.25*sin(pi*v))
     ties.wire(chain,.014,12,5,0x261611)
     for k in range(1,7):
      loc=chain(k/7.)-Z*.057
      jlamp.glob(loc,(.029,.029,.045),8,5,col=0xffc56b)
     if j%2:
      cp=arched(.5*(x+x0),y+side*.619,-.976)
      panel(a,cp+Z*.877-Y*.254*side,(.064,.918,.072),0x56321e)
      lightcage(col,cp,.213,0 if j%4==1 else 1,.88,N=N,seed=j+22,power=7.471,fine=False)
  if night:
   for x in (-10.,-4.2,2.41,9.6):
    area(col,'一簇桥灯',arched(x,y+1.47*side,-1.84),arched(x,y,-.08),3.78,99.,0xff973c)
    bulb(col,'串灯',arched(x,y-side*.353,1.03),0xff9532,52.,.528)
 for q in (a,b,post,stone):finish(q,True,.012 if detail>=2 else 0.)
 for q in (iron,gilt,ties):q.done()
 vis(jlamp.done())
 if ornaments:lookout(col,N,night,detail)
def lookout(col,N,night=False,detail=1):
 q=Batch('望杆 · 绞索',paint('木柱 · 金箍',.462,.3,metal=.145,shine=.12),XYZ,None,col)
 for s in [-1,1]:
  for j in [-1,1]:
   x=s*13.427;y=j*3.048;base=arched(x,y,-.146)
   rod(q,base,base+Z*6.934,.136,0x79401d,15,.074)
   for i,h in enumerate([.1,.676,1.28,1.43,3.453,4.511,6.47,6.625,6.861]):
    rod(q,base+Z*h,base+Z*(h+.093),.152-.008*h,0xc88c37 if i%2==0 else 0x311b12,13)
   for k in [-1,1]:
    d=X*.793+k*Z*.727
    rod(q,base+Z*5.126-d,base+Z*5.126+d,.058,0x8a411a,9)
    for side in [-1,1]:
     pin=base+Z*5.126+d*side
     rod(q,pin,pin+d*.087*side,.065,0xc79637,9)
   head=base+Z*7.06
   revolve(q,head,[(.074,-.14),(.244,-.031),(.23,.069),(.124,.124),(.018,.32)],0xc08430,13)
   v=head+Z*.319
   q.glob(v,(.091,.226,.099),14,6,col=0xc7984e)
   for k in [-1,1]:
    q.line([v,v+X*.254*k+Y*.007+Z*.044,v+X*.548*k+Y*.119+Z*.315],lambda t:.072*(1-t**2)+.005,9,6,0xd7a857)
   q.line([v,v+Z*.128-Y*.134,v+Z*.371-Y*.021],.038,12,6,0xc48a3e)
   q.glob(v+Z*.389-Y*.051,(.05,.089,.071),9,6,col=0xb88644)
   rod(q,v+Z*.398-Y*.1,v+Z*.382-Y*.336,.023,0xe7b249,8,.004)
   p=base+Z*3.834
   if night:
    rod(q,p-X*.648,p+X*.648,.046,0x472015,10)
    for k in [-1,1]:lightcage(col,p+X*.509*k-Z*.679,.253,(j+k)%3,.681,N=N,seed=103+j*22+s*3+k,power=8.2,fine=False)
   elif j==1:
    rod(q,p,p+.961*X*s,.044,0x673317,10)
    banner(col,p+X*.526*s-Z*.014,.691,1.876,0x8e2713,N,31+s,.114)
 q.done()
def walkers(col,N,night=False,level=1):
 # 赋予每位过客各自的步速，脚底贴合桥面。
 for j,(x,d,n,lane) in enumerate([(-11,3.66,9,.695),(-4.1,3.37,9,-.571),(3.52,3.51,8,.253),(11.2,3.62,8,-.041)]):
  group=peeps(col,N,224+j,n if level else n-3,(x,lane,0),maxdist=d,night=night)
  people=list(group.children)
  poses={p:[] for p in people}
  for f in sorted(set([1,N]+list(range(3,N,3)))):
   globalsc().frame_set(f)
   for p in people:poses[p].append((f,p.location.copy()))
  for p,data in poses.items():
   for f,co in data:
    co.z+=ztop(co.x+x);go(p,f,co)
 # 桥头摊贩
 for j,x in enumerate([-13.,-9.3,-5.314,6.77,10.61]):
  s=-1 if j in [1,3] else 1
  p=arched(x,2.434*s)
  canopy(col,p+Z*(2.213+.224*sin(j*7)),.974+.09*sin(j*3.1),2.321,[2,1,0,3,4][j],(.073*sin(j*4.1),.114*cos(j),.217*j),False)
  q=Batch('伞下担子',paint('行商 · 担子'),XYZ,None,col)
  panel(q,p+Z*.261,(1.1,.614,.534),0x713d21,r=Quaternion(Y,-atan(slope(x))))
  for u in range(3):
   p0=arched(x-.363+.36*u,2.434*s,.553)
   revolve(q,p0,[(.121,0),(.164,.204),(.146,.22),(.001,.198)],0xd19353,15)
   for k in range(5):q.glob(p0+turn_z(k*1.257,.091,0)+Z*.201,(.062,.055,.068),6,5,col=[0xc4511b,0xcb7723,0xc92316][u])
  q.done()
 globalsc().frame_set(1)

