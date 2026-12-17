"""以双眼连线、鼻底、唇峰和下颌定位四位主角。头侧轮廓与正面宽度独立控制，三分之二视角用于回看。"""
from loom import *
import random
class Person:
 def __init__(self,idx=0,loc=(0,0,0),fine=True):
  self.index=idx;self.fine=fine;self.performing=False
  self.pendants=[];self.name=['花娘','罗娘','茶娘','船工'][idx];self.src=[1,3,4,4][idx]
  self.X,self.Y,self.W,self.H=[(416.5,319,2172,724),(393.6,283,2172,724),(269.8,230,1536,1024),(268.6,720,1536,1024)][idx]
  self.S=[1785.,1783.,1269.,1254.][idx];self.sx=[1.,1.,.778,.777][idx];self.sz=[1.,.985,.785,.854][idx]
  # v 为归一坐标；由四位人物各自的侧照取得眼高和转折。
  self.yScale=Curve([(0,0),(95,[95.,58.,58.,554.][idx]),(180,[180.,143.,119.,614.][idx]),(282,[282.,248.,198.,696.][idx]),(319,self.Y),(395,[395.,361.,287.,778.][idx]),(411,[411.,378.,297.,791.][idx]),(448,[448.,420.,328.,825.][idx]),(480,[480.,453.,355.,852.][idx]),(528,[528.,500.,401.,896.][idx]),(740,[740.,718.,562.,1062.][idx])])
  self.unit=[.000524,.000521,.000542,.000558][idx]
  self.eyeLevel=[1.477,1.493,1.461,1.564][idx]
  self.chinW=[1.,.953,1.014,1.051][idx];self.cheek=[.975,1.,1.009,1.036][idx]
  self.base=coll('造型 · '+self.name)
  self.root=empty(self.name+' | 站位',None,self.base,loc)
  self.rig=empty(self.name+' | 胸廓',self.root,self.base,(0,0,self.eyeLevel-.353))
  self.head=empty(self.name+' | 寰枕关节',self.rig,self.base,(0,0,.353-.048))
  self.curve=Curve([
   # 高度、正脸可见半宽、正中基面深度、转角处深度、后脑深度
   (84,4,34,20,2),(98,61,102,17,-72),(121,114,162,12,-130),(161,138,188,11,-153),
   (206,145,194,15,-166),(240,145,201,17,-174),(269,144,203.7,18,-177),
   (288,141,200.9,18,-177),(307,138,194,19,-176),(319,136,190,18,-175),
   (340,135,190,17,-170),(356,133,192,16,-163),(375,129,193,16,-153),(394,124,194,17,-143),
   (414,118,200,20,-122),(429,113,202,24,-92),(444,108,203,30,-52),
   (459,101,201,42,-15),(475,93,195,55,34),(492,76,196,76,65),(506,58.5,196.2,109,94),
   (517,41,191,129,121),(524,25,182,149,134),(528,9,169,157,144),(529,.2,158,158,157)])
  self.col=coll(self.name+' | 面部');self.rng=random.Random(831+idx)
  self.memo={}
 def co(self,x,d,y):return (x*self.unit,-d*self.unit,.048+(319.-y)*self.unit)
 def batch(self,name,m,par=None):return Batch(self.name+' · '+name,m,self.co,self.head if par is None else par,self.col)
 def prof(self,v):
  if v in self.memo:return self.memo[v]
  w,d,h,b=self.curve(v)
  w*=mix(self.cheek,self.chinW,sm(359,503,v))
  if self.index==0:w*=1.013
  if self.index==1:d+=2.6*g((v-253)/56)-2*g((v-410)/54)
  if self.index==2:w*=1.04+.048*sm(409,492,v);d+=3*g((v-447)/33)
  if self.index==3:w*=1.024+.082*sm(413,489,v);d+=6.6*g((v-279)/29)+3*g((v-484)/46)
  self.memo[v]=(w,d,h,b);return (w,d,h,b)
 def plane(self,x,y):
  w,d,h,b=self.prof(y);a=abs(x);r=min(1.,a/max(w,.002));i=self.index
  base=h+(d-h)*sqrt(max(0.,1.-r*r))* (1.+(.146+.069*g((y-356)/55))*r*r)
  # 眼窝，颧弓，眉弓和颞窝
  base+= (10+2*(i==2))*g((a-78)/40,(y-362)/47)
  base-= (8+3*(i==3))*g((a-60)/42,(y-318)/21)
  base+= (4.4+2*(i==3))*g((a-54)/44,(y-286)/15)
  base-=2.9*g((a-107)/25,(y-289)/33)
  # 口轮匝肌，颊脂，唇颏沟，颏隆起
  s=[1.,1.,1.04,1.065][i];q=(y-448)+4.3*(a/(48*s))**2
  center=1-sm(16,54,a)
  base+=5.15*g(a/61,(y-448)/29)+4.52*g((a-87)/30,(y-410)/40)
  base-=3.15*g((a-51*s)/8,(y-444)/8)+2.36*g((a-52-.44*(y-436))/6,(y-433)/24)
  base+=center*(4.3*g((q+8)/8.8)+5.7*g((q-8.4)/8.2)-1.74*g(q/2.3))
  base+=.94*g((a-9.4)/5.6,(q+12)/5)
  base+=1.8*g((a-6.25)/3.8,(y-424)/9.)
  base+=-3.2*g(a/22,(y-477)/6)+2.6*g(a/31,(y-499)/15)
  # 鼻根、鼻骨、鼻尖软骨、鼻翼、鼻孔和鼻柱
  t=a/[1.0,.99,1.056,1.09][i]
  bridge=(11.0+2.8*(i==3))*g(t/17,(y-333)/55)+15.3*g(t/14.3,(y-373)/33)
  tip=24.9*g(t/17.7,(y-391)/19.6)+5.8*g(t/8.8,(y-404)/9.4)
  alae=12.2*g((t-22.6)/11.1,(y-397)/12.3)-2.1*g((t-33.4)/4.,(y-400)/8.5)
  nostril=-4.6*g((t-17.6)/6.2,((y-405.4)+.053*(t-18)**2)/2.0)
  base+=bridge+tip+alae+nostril
  if i==2:base+=4.8*g((a-70)/28,(y-385)/33)
  return base
 def tex(self,x,d,y,weight=None):
  # 前面及侧面各一套静态 UV，权重按几何位置烘焙，不随相机变化。
  w,_,_,_=self.prof(y)
  v=self.yScale(y)[0]
  dx=(1.0 if x>=0 else -1.)*abs(x)*self.sx
  if self.index==0:dx+=.027*(y-314)*sm(92,170,abs(x)) if y<305 else .009*(y-352)
  if self.index==3:dx+=.013*(y-350)
  fx=self.X+dx
  fx=clamp(fx,self.X-138*self.sx,self.X+138*self.sx)
  if weight is None:
   weight=sm(.66,.949,abs(x)/max(1,w))*sm(184,103,d)
   if y>=488:weight*=sm(525,486,y)
  sd=clamp(self.S+d*self.sz,self.S-90*self.sz,self.S+198*self.sz)
  sv=v
  if 279<y<490 and d<65:
   a=sm(270,314,y)*sm(65,32,d)
   sd=mix(sd,self.S+(70.+.174*d)*self.sz,a)
   sv=mix(v,self.yScale(388.+(y-350.)*.299)[0],a)
  if y<157:
   v=self.yScale(mix(y,144.-.072*y,sm(156,118,y)))[0]
   fx=mix(fx,self.X+82.+.23*x,sm(156,118,y))
  return (fx/self.W,1.-v/self.H,sd/self.W,1.-sv/self.H,weight)
 def socket(self,a):
  inner,outer=(31.,92.) if self.index!=2 else (30.,91.)
  t=clamp((a-inner)/(outer-inner));s=sin(pi*t)
  y0=[328.2,328,326,326][self.index]
  y1=[317.8,317,319,320][self.index]
  v=mix(y0,y1,t)
  h=[12.93,13.01,11.36,11.21][self.index]
  up=v-h*s**.851*(1.+.02*cos(t*pi))+.48*g((t-.127)/.064)
  under=v+[5.65,6.1,5.87,5.95][self.index]*s**.795*(.73+.61*t)-.62*g((t-.083)/.056)
  return up,under,t
 def eyeD(self,a,y):
  # 巩膜为向后收的弧面，内眼角比外眼角更靠前。
  return 181.61-.313*(a-59.)-.0142*(a-59.)**2-.0145*(y-319.)**2 +[0,.7,2.,1.35][self.index]
 def lid(self,a,y,upper,margin,blink):
  t,b,u=self.socket(a);z=mix(t,b,.758)
  dist=abs(y-(t if upper else b))
  strength=(sm(22,37,a)*sm(108,85,a))*sm(26,0,dist)
  ny=y+blink*(z-(t if upper else b))*sm(33 if upper else 22,0,dist)
  d=self.plane(a,ny)
  sp=self.eyeD(a,ny)+(2.53 if upper else 2.12)+1.66*g((dist-2.8)/3.9)
  d=mix(d,sp,strength*sm(17,4,dist))
  d+=strength*((-1.3*g((dist-9.)/2.) if upper else -.7*g((dist-6.)/2.))+.43)
  # 睑板闭合时贴着角膜前缘滑动
  if 26<a<99:
   p=self.eyeD(a,ny)+2.26+blink*.94
   d+=max(0,p-d)*sm(25,6,dist)*sm(26,34,a)*sm(98,88,a)
  d+=sm(24,40,a)*sm(103,83,a)*(.47*g((dist-2.)/2.7)-1.08*g((dist-7.8)/1.71))*(1.-blink*.83) if upper else .28*g((dist-3.33)/1.5)
  return d,ny
 def face(self):
  m=mat(self.name+' · 肤质',0xe0a787,.52,.23,src=self.src,dual=True,skin=True,gain=1.16,bump=.000117)
  if not m.get('jaw'):
   m['jaw']=1;nodes=m.node_tree.nodes;link=m.node_tree.links.new
   shader=nodes.get('Principled BSDF')
   nt=nodes.new('ShaderNodeAttribute');nt.attribute_name='颌下';nt.location=(-388,800)
   base=nodes.new('ShaderNodeMixRGB');base.blend_type='MIX';base.location=(89,750)
   base.inputs[2].default_value=(*hexv([0xbf8467,0xb48468,0xac7355,0x925438][self.index]),1)
   link(nt.outputs['Fac'],base.inputs[0]);link(shader.inputs['Base Color'].links[0].from_socket,base.inputs[1]);link(base.outputs[0],shader.inputs['Base Color'])
  if not m.get('liner'):
   m['liner']=1;nodes=m.node_tree.nodes;link=m.node_tree.links.new
   shader=nodes.get('Principled BSDF')
   nt=nodes.new('ShaderNodeAttribute');nt.attribute_name='眼周';nt.location=(102,1147)
   c=nodes.new('ShaderNodeVertexColor');c.layer_name='眼睑';c.location=(86,907)
   base=nodes.new('ShaderNodeMixRGB');base.blend_type='MIX';base.location=(317,810)
   link(nt.outputs['Fac'],base.inputs[0]);link(shader.inputs['Base Color'].links[0].from_socket,base.inputs[1])
   link(c.outputs[0],base.inputs[2]);link(base.outputs[0],shader.inputs['Base Color'])
  q=self.batch('面部连续曲面',m)
  blend=[];tint=[]
  count=96 if self.fine else 52
  # 按固定眼睑轮廓分布经纬线，开眶。前后曲面在耳位共边。
  aa=[-pi/2+pi*i/(count*2) for i in range(2*count+1)]
  wref=self.prof(319)[0]
  eye_lo,eye_hi=(31.,92.) if self.index!=2 else (30.,91.)
  knots=[0.,eye_lo,eye_hi,wref]
  pos=sorted(set([0.,eye_lo,eye_hi,wref]+[round(wref*sin(pi*.5*i/count),4) for i in range(1,count)]))
  if self.fine:pos=sorted(set(pos+[float(v) for v in range(1,36,2)]+[v for v in range(40,88,2)]))
  pts=[-a for a in reversed(pos[1:])]+pos; eN=len(pts)
  def widths(x0,y,w):
   r=abs(x0)/wref;fac=sm(.55,1.,r)
   return x0/wref*mix(w,mix(wref,w,fac),sm(257,291,y)*sm(385,349,y))
  # 每个眼睛有真实开口。其上、下沿嵌在脸上，睑缘会滑过角膜。
  rows=[('a',u/42) for u in range(42)]+[('b',u/19) for u in range(20)]+[('c',u/14) for u in range(15)]+[('d',u/25) for u in range(1,26)]+[('e',u/50) for u in range(1,51)]+[('f',u/24) for u in range(1,25)]
  prev=None
  for region,r in rows:
   row=[];edgeV=[]
   for xx in pts:
    a=abs(xx);side=1 if xx>=0 else -1
    up,low,t=self.socket(a)
    if region=='a':y=mix(84.,266.,r)
    elif region=='b':y=up-(up-266)*(1.-r)**1.47
    elif region=='c':y=low+(361.-low)*r**1.39
    elif region=='d':y=mix(361.,389.,r)
    elif region=='e':y=mix(389.,468.,r)
    else:y=mix(468.,528.88,1.-(1.-r)**1.56)
    if self.performing and region=='e':
     # 在上下唇之间留出两条独立的边线，朝内翻卷，口型由颌骨、唇角与发音共同驱动。
     rowid=round(r*50)
     z0=abs(widths(xx,448.,self.prof(448.)[0]));mid=448.-4.3*min(1.13,z0/48.)**2
     if rowid<=34:y=mix(389.,mid-3.74,rowid/34)
     elif rowid<=42:y=mid+[-2.25,-1.14,-.48,-.117,.117,.48,1.14,2.25][rowid-35]
     else:y=mix(mid+2.25,468.,(rowid-42)/8.)
    upper=region in 'ab'
    w,fd,ct,bd=self.prof(y);x=widths(xx,y,w);z=abs(x)
    if region in 'bc' and 22.<a<108.:
     D,Y=self.lid(z,y,upper,0,0);D1,by=self.lid(z,y,upper,0,1)
    else:D=self.plane(z,y);D1=D;by=y
    if z>=w-.001:D=ct;D1=D
    if not xx:side=0
    qy=(y-448.)+4.3*(z/48.)**2
    if self.performing and region=='e':
     D-=(2.36*g(qy/.621)+.63*g(qy/1.44))*sm(47,31,z)
    keys={}
    if abs(by-y)>.001:keys['眨眼']=(x,D1,by)
    fall=g((z-46)/23.,(y-445)/25.)
    cheek=g((z-73)/34.,(y-380)/40.)
    if fall+cheek>.004:keys['含笑']=(x+side*2.6*fall,D+2.16*cheek-1.33*fall,y-5.3*fall-2.7*cheek)
    off=g(z/34,(y-454)/20)
    if off>.005:keys['呼吸']=(x,D+off*.46,y+off*1.8*sm(445,453,y))
    qy=(y-448)+4.3*(z/48.)**2
    if z<65. and 407.<y<528.:
     spread=(1.-sm(20,53,z))*g(qy/23.)
     # 张嘴时中缝向口腔后收
     keys['启唇']=(x-.01*x*spread,D+spread*(.64-5.*g(qy/1.42)),y+spread*(8.4*sm(-.98,1.22,qy)-2.11)+1.86*sm(464,509,y))
    if self.performing and y>389.:
     w0=sm(44.,18.,z)
     down=1. if (y>=468. or region=='e' and rowid>=39) else 0.
     # 嘴角以外，上唇、下唇两边的运动连续过渡到颊部。中央唇口仍可分开。
     mid=448.-4.3*min(1.13,z/48.)**2
     down=mix(down,sm(-12.,12.,y-mid),sm(34.5,44.,z))
     raise1=sm(407,441,y)*(1.-down)
     jaw=down*(1.-.5*sm(480,525,y))
     # 收唇时嘴角下沿和下颌角逐步跟随。下巴与唇底一起向下和向后走。
     jawUnder=sm(447.,491.,y)*sm(96.,37.,z)
     amp=1. if self.index!=3 else .89
     dx=g(z/71,(y-449.)/25.44)
     mouth=(1.-sm(25.,68.,z))*g(qy/21.)
     keys['启唇']=(x-.012*x*dx,D-(1.58*jaw-.324*raise1)*dx-1.87*jawUnder,y+amp*(-3.761*w0*raise1+(13.21*w0+1.2*sm(82,34,z))*jaw+3.67*jawUnder))
     keys['圆唇']=(x-x*.241*mouth,D+6.11*mouth,y+(.68*down-1.19*raise1)*mouth)
     keys['展唇']=(x+x*.115*dx,D-1.33*dx,y-1.197*dx*sm(16,31,z))
    pull=g((z-39)/42.,(y-288.)/22.)
    if pull>.012:keys['抬眉']=(x,D+.61*pull,y-4.81*pull)
    # 睑缘用皮肤的颜色，转到斜侧面也不会出现纹理里重复的虹膜。
    YY=y
    if region in 'bc' and 23.<a<102.:
     YY=y+(-4.24 if upper else 2.65)*sm(24,35,a)*sm(101,87,a)*sm(13,0,abs(y-(up if upper else low)))
    uv=self.tex(x,D,YY)
    idx=q.pt((x,D,y),uv,None,keys)
    tval=V(hexv([0xb1846f,0xb48369,0xa87b60,0x874e35][self.index]))
    od=abs(y-(up if upper else low))
    area=sm(23.,40.,z)*sm(103.,87.,z)*sm(16. if upper else 26.,5.,od)
    blend.append(area*(.72 if upper else .634))
    if upper:tval*=.57+.29*sm(.5,2.5,od)+.23*sm(5.3,11.,od)-.211*g((od-6.81)/1.61)
    else:tval*=.78+.26*sm(0.,5.,od)-.227*g((od-7.4)/3.)+.11*sm(12.,20.,od)
    tint.append((*tval,1.))
    row.append(idx);edgeV.append(y)
   y=edgeV[-1];w,fd,ct,bd=self.prof(y)
   for j in range(1,count):
    a=pi*j/count;x=w*cos(a);D=ct-(ct-bd)*sin(a)
    row.append(q.pt((x,D,y),self.tex(x,D,y,.94)))
    blend.append(0.);tint.append((1.,1.,1.,1.))
   if prev:
    if region=='c' and r==0:
     for j in range(len(row)):
      if j<eN-1 and eye_lo<abs((pts[j]+pts[j+1])*.5)<eye_hi:continue
      b=(j+1)%len(row);q.faces.append((prev[j],row[j],row[b],prev[b]))
    elif self.performing and region=='e' and rowid==39:
     for j in range(len(row)):
      if j<eN-1 and abs(q.x[row[j]][0])<self.unit*44. and abs(q.x[row[j+1]][0])<self.unit*44.:continue
      b=(j+1)%len(row);q.faces.append((prev[j],row[j],row[b],prev[b]))
    else:q.join(prev,row,True,True)
   prev=row
  ob=q.done(1 if self.fine else 0)
  jaw=[]
  for _,yy,zz in q.x:
   v=319.-(zz-.048)/self.unit;d=-yy/self.unit
   jaw.append(.93*sm(352.,435.,v)*sm(118.,-4.,d))
  attr(ob.data,'颌下',jaw)
  attr(ob.data,'眼周',blend)
  l=ob.data.color_attributes.new(name='眼睑',type='FLOAT_COLOR',domain='POINT')
  l.data.foreach_set('color',np.array(tint,dtype='float32').flatten())
  return ob
 def eyes(self):
  r=self.rng;i=self.index
  white=mat('眼 · 温润巩膜',rough=.263,spec=.12,dye=True,coat=.143)
  irisM=mat('眼 · 虹膜放射',rough=.173,spec=.22,dye=True,coat=.121)
  inner=mat('眼 · 泪线',rough=.27,spec=.31,dye=True,coat=.23)
  lashes=mat('睫毛 · 乌木',rough=.5,spec=.14,dye=True)
  q=self.batch('球结膜',white);wet=self.batch('泪阜与睑缘',inner);lh=self.batch('睫毛',lashes)
  glint=self.batch('角膜 · 眼神光',mat('朝露 · 角膜高光',rough=.14,spec=.55,dye=True,unlit=.86))
  for s in [-1,1]:
   def globe(u,t):
    a=mix(29,94,u);top,bt,_=self.socket(a);y=mix(top-1.8,bt+2.,t);d=self.eyeD(a,y)
    d-=4.*(sm(.9,1.,t)+sm(.1,0.,t))
    val=g((a-60)/27,(y-323)/16)*sm(.05,.58,t)*(1.-sm(.81,1.,t)*.48)
    c=V(hexv(0x734b3b)).lerp(V(hexv(0xb5a199)),clamp(.775*val+.159))
    # 眼角渐暗和微小毛细血管
    c*=.98-.045*cos(u*37.+t*2)*sin(u*41.-t)-.098*cos(u*7.)*sm(.32,.01,u)
    c=c.lerp(V(hexv(0x8c493e)),.54*sm(.26,.0,u)+.27*sm(.78,.99,u)+.148*g((u-.871-.031*sin(6.*t))/.009)*sm(.2,.68,t))
    c*=.473+.52*sm(.136,.56,t)-.34*sm(.684,.95,t)
    c*=.61+.39*sm(.01,.23,u)*sm(.975,.773,u)
    return ((a*s,d,y),None,c)
   q.grid(globe,86 if self.fine else 48,32,False,s>0)
   cx=[59.96,59.58,58.86,58.26][i]+s*.23;cy=[317.57,317.74,318.,318.5][i];rad=[12.52,12.5,11.98,11.5][i]
   ir=self.batch(('右' if s<0 else '左')+'眼 · 虹膜与瞳孔',irisM)
   def iris(u,t):
    ang=TAU*u;b=rad*t;da=cos(ang)*b;y=cy+sin(ang)*b;a=cx+da
    a0=a*s;z=.283+1.58*(1.-t*t)
    ring=.69+.255*sin(ang*43+sin(ang*11)*2+t*3)+.14*sin(ang*87-4*t)+.15*cos(ang*67+t*6.4)
    shade=(1.-sm(.78,.986,t))*sm(.315,.495,t)*ring*(.46+.31*sin(ang))*(.92+.52*g((t-.568)/.082))
    v=V(hexv(0x160f0e))*sm(.36,.42,t)+V(hexv(0x542f24 if i!=3 else 0x462d22))*shade
    v+=V((.0022,.0017,.0017))
    v*=.46+.58*sm(-.72,.21,sin(ang)*t)
    v+=V((.008,.005,.003))*sm(.73,.91,t)*(1.-sm(.92,.98,t))
    def pt(dx,dy):return (a0+dx,self.eyeD(abs(a0+dx),y+dy)+z,y+dy)
    return (pt(0,0),None,v,{'看向左侧':pt(-3.7,.18),'看向右侧':pt(3.7,.18),'垂眸':pt(0,4.3),'仰望':pt(0,-3.25)})
   ir.grid(iris,100 if self.fine else 72,20,True,s>0);ir.done()
   # 微弱的角膜双点反光，主反光另由真实光源形成
   for dx,dy,w,h,b in [(-1.86,-3.71,1.24,.93,0xbfc7cc),(-4.2,-3.29,.39,.59,0x76737a),(4.26,2.22,.56,.37,0x9a7446)]:
    def catch(u,t):
     offx=dx+w*t*cos(u*TAU);offy=dy+h*t*sin(u*TAU)-.13*offx
     def pt(x,y):
      a=cx*s+offx+x;v=cy+offy+y
      return a,self.eyeD(abs(a),v)+2.014-1.58*(offx**2+offy**2)/rad**2,v
     return pt(0,0),None,V(hexv(b))*(1.-.67*t*t),{'看向左侧':pt(-3.7,.18),'看向右侧':pt(3.7,.18),'垂眸':pt(0,4.3),'仰望':pt(0,-3.25)}
    glint.grid(catch,12,4,True,True)
   def corner(t,u):
    top=31. if i!=2 else 30.;a=top+6.81*t
    def co(bl):
     up,lo,_=self.socket(a)
     y=mix(up,lo,.15+(.86-.45*t)*u+.29*t)
     by=mix(y,mix(up,lo,.748),bl)
     return s*a,self.eyeD(a,by)+(.59+.88*(1.-t)*sin(u*pi))*(1.-bl),by
    return co(0),None,V(hexv(0x95584b))*(.54+.38*sin(pi*t)*sin(u*pi)),{'眨眼':co(1)}
   wet.grid(corner,18,7,False,s>0)
   # 睑缘自由边向下掠过眼球，角膜本身不扁缩。
   for upper in (True,False):
    def rim(t,bl=0):
     a=(30. if i==2 else 31.)+61.*t
     y=self.socket(a)[0 if upper else 1]
     d,v=self.lid(a,y,upper,0,bl)
     return V((s*a,d-.12,v))
    c0=hexv(0x462820 if upper else 0xa35d49)
    if upper:
     def crease(t,bl=0):
      a=31.+61.*t;h=2.+5.81*sin(pi*t)**.72
      y=self.socket(a)[0]-h;d,v=self.lid(a,y,True,0,bl)
      return V((s*a,d+.058-.92*bl,v))
     wet.wire(crease,lambda t:.41*sin(pi*t)**.8,61,5,0x804839,{'眨眼':lambda t:crease(t,1)})
    def water(t,u,bl=0):
     z=rim(t,bl);z[1]-=u*3.79*(sin(pi*t)**.32)
     z[2]+=(1 if upper else -1)*u*(.59+1.24*sm(.36,.0,t))*(sin(pi*t)**.47)
     return z
    def tear(t,u):
     return water(t,u),None,V(hexv(0x784335 if upper else 0xab6456))*(.81+.26*sin(pi*u)),{'眨眼':water(t,u,1)}
    wet.grid(tear,60,5,False,(s>0)==upper)
    wet.wire(rim,lambda t:(.83 if upper else .415)*sin(pi*t)**.4,58,6,c0,{'眨眼':lambda t:rim(t,1)})
    for j in range(82 if upper else 33):
     k=.046+.944*(j+r.random()*.85)/(82 if upper else 33)
     size=r.uniform(.141,.263) if upper else r.uniform(.08,.173)
     length=(8.21 if upper else 3.51)*(.46+.56*sin(k*pi*.72))*r.uniform(.73,1.24)
     if i==3:length*=.68
     slant=r.uniform(-.27,.145)+.49*k
     def lash(t,bl=0):
      b=rim(k,bl);dy=(.057*t+(1.11*bl-.747)*t*t) if upper else (.48*t+.26*t*t)
      return b+V((s*slant*t,.89*t-.16*t*t,dy))*length
     lh.wire(lash,lambda t:size*(1-t)**.8,5,4,0x311a15 if upper else 0x663524,{'眨眼':lambda t:lash(t,1)})
   # 分层眉毛
   if self.fine:
    for j in range(142):
     t=r.random();a=25+78*t;Y=[291.5,290.,286.,289.][i]-9.2*sin(pi*t)+r.gauss(0,2.82)+(3 if i==3 else 0)
     length=.74+r.random()*.55
     def brow(v):
      x=a+length*v*(4.6+6.*t);y=Y+length*v*(-6.2+8.*t)-.91*sin(pi*v)
      return s*x,self.plane(x,y)+.45+.64*sin(pi*v),y
     def lift(v):
      x,d,y=brow(v);pu=g((abs(x)-39.)/42.,(y-288.)/22.);return x,d+.61*pu,y-4.81*pu
     lh.wire(brow,lambda t:.137*sin(pi*t)**.55,5,3,0x4c332a if i!=3 else 0x322421,{'抬眉':lift})
  q.done();wet.done();lh.done();glint.done()
 def ears(self):
  m=mat(self.name+' · 耳廓',src=self.src,rough=.53,spec=.24,gain=1.06,skin=True)
  ear=self.batch('耳轮与耳屏',m)
  for s in (-1,1):
   def fn(u,r):
    a=u*TAU;t=sin(a);h=cos(a);y=363+52*t*r;w=30.4*(1.-.25*r*t)
    d=-4.+w*h*r+10*t*r
    x=140.2+.15*d-.157*(y-363)+9*g((r-.82)/.127)+4*g((r-.44)/.12)-6*g(r/.37)-6*sm(.87,1,r)
    x-=.51*sm(373,415,y)+2.*sm(396,416,y)+3.*sm(32,10,d)*sm(384,417,y)
    sy=self.yScale(y)[0];sx=self.S+d*self.sz
    return ((s*x,d,y),(sx/self.W,1.-sy/self.H))
   ear.grid(fn,68,24,True,s>0)
   # 背面
   def back(u,t):
    p,uv=fn(u,1.-t)
    return (mix(V(p),V((s*117.,-1.,364.)),t),uv)
   ear.grid(back,68,5,True,s>0)
  ear.done()
 def neck(self):
  S=mat(self.name+' · 颈项',rough=.55,skin=True,dye=True,bump=.000113)
  q=self.batch('颈项',S,self.rig)
  curve=Curve([(381,72,94,-89),(433,93,116,-91),(462,89,116,-80),(486,83,121,-73),(507,80,114,-68),(544,79,109,-73),(585,87,113,-84),(634,112,137,-105),(690,153,151,-115),(738,169,160,-120),(772,153,163,-132),(805,139,137,-131)])
  def neck(u,t):
   a=u*TAU;y=385+420*t;w,f,b=curve(y)
   x=w*sin(a);d=(f+b)*.5+(f-b)*.5*cos(a)
   d+=3.6*g((abs(x)-max(15,81-(y-470)*.34))/10)*sm(20,86,d)
   d+=sm(51,122,d)*(5.43*g((y-667.+abs(x)*.15)/8.)*sm(13,54,abs(x)) - 6.01*g(x/21.,(y-660.)/13.)+2.74*g((y-643.)/12.,(abs(x)-72.)/32.))
   z=self.co(x,d,y);v=(z[0],z[1],z[2]+.305)
   c=V(hexv([0xc28b70,0xbd8c71,0xb88165,0x945c41][self.index]))
   c*=.757+.251*sm(440,584,y)+.067*sin(a*3+y*.004)**2+.025*sin(a*8+4*y*.004)+.033*sin(9.*a+.005*y)+.018*cos(6*a+.015*y)+.077*g((abs(x)-37)/26.,(y-663)/21)-.078*g((abs(x)-123)/49.,(y-639)/20)
   return v,None,c
  q.world=lambda *p:p
  q.grid(neck,114,57,True,True)
  self.neck_obj=q.done(1 if self.fine else 0)
  # 颈部按高度分配跟随量，上端受头部控制，下端留在锁骨。
  ob=self.neck_obj
  group=ob.vertex_groups.new(name='枕骨')
  for j in range(58):
   v0=385+420*j/57
   group.add(list(range(j*114,j*114+114)),.79*sm(636,392,v0),'REPLACE')
  hk=ob.modifiers.new('随头转动','HOOK');hk.object=self.head;hk.vertex_group=group.name
  hk.matrix_inverse=Matrix.Translation(V((0.,0.,-.305)))
 def oral(self):
  oral=self.batch('唇内 · 口腔',mat(self.name+' · 唇内',rough=.596,spec=.119,dye=True,unlit=.131))
  front=self.batch('门齿 · 口形',mat(self.name+' · 牙釉',rough=.372,spec=.226,dye=True,unlit=.234))
  def facing(x):return self.plane(abs(x),448.)
  def inside(u,t):
   x=(u-.5)*101.
   y=430.+t*44.-4.3*(x/48.)**2
   d=facing(x)-9.8-.019*x*x-.368*sin(TAU*t)-.0061*sm(.49,.88,t)/self.unit
   shade=V(hexv(0x200d0f)).lerp(V(hexv(0x922f32)),.74*sm(.451,.792,t))*(1.-.58*sm(23.,45.,abs(x)))
   return (x,d,y),None,shade
  oral.grid(inside,57,11,False,True);oral.done()
  for side in [-1,1]:
   for j,(start,end) in enumerate([(0.,13.167),(13.167,24.63),(24.63,33.73)]):
    def tooth(u,v):
     x=side*mix(start+.017,end-.017,u)
     z=450.347-1.685*(x/27.)**2
     y=mix(z-10.41,z,v)-.53*abs(2*u-1.)**6.*v*v
     d=facing(x)-6.74-.0058*x*x-.557*abs(2*u-1.)**3.1-.274*cos(pi*v)
     c=V(hexv(0xd3baa4))*(.967-.657*sm(14,35,abs(x)))*(.941-.064*abs(2*u-1.)**3.)
     return (x,d,y),None,c,{'启唇':(x,d,y-.63),'含笑':(x,d,y-1.664*sm(9.,39.,abs(x)))}
    front.grid(tooth,12,5,False,side>0)
  front.done()
 def build(self):
  self.face();self.eyes();self.ears();self.neck()
  if self.performing:self.oral()
