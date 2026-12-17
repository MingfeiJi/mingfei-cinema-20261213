"""沿河酒楼的柱网、阑额、铺作、栏杆与反翘屋面。按远近切换雕刻密度。"""
from booth import *
def quad(q,p,color,shade=None):
 ix=[]
 for j,co in enumerate(p):ix.append(q.pt(co,None,V(hexv(color))*shade[j] if shade else color))
 q.faces.append(tuple(ix))
class House:
 def __init__(self,col,loc,angle,nite=False,quality=1,seed=235,parent=None,s=1.):
  self.rig=empty('木楼 · 檐廊',parent,col,loc);self.rig.scale=(s,s,s);self.rig.rotation_euler.z=angle
  self.col=col;self.nite=nite;self.rng=random.Random(seed);self.q=quality
  m=paint('木作 · 朱漆与松木',.491,.21,bump=.002 if quality>0 else 0,scale=32)
  self.beam=Batch('断面 · 柱与梁',m,XYZ,self.rig,col)
  self.join=Batch('铺作 · 斗栱',m,XYZ,self.rig,col)
  self.cyl=Batch('立柱',m,XYZ,self.rig,col)
  self.board=Batch('墙体与木窗',paint('窗格 · 赭石',.559,.21),XYZ,self.rig,col)
  self.paint=Batch('彩画 · 阑额',paint('彩画 · 贴金',.37,.31,metal=.37,emit=.017),XYZ,self.rig,col)
  self.tiles=Batch('瓦陇 · 青灰',paint('鳞瓦',.39,.26,shine=.19,bump=.0022 if quality>0 else 0,scale=52),XYZ,self.rig,col)
  self.edge=Batch('正脊与垂脊',paint('脊兽',.452,.211,shine=.087),XYZ,self.rig,col)
  self.rove=Batch('瓦面',paint('瓦釉',.362,.25,shine=.121),XYZ,self.rig,col)
  self.paper=Batch('纸窗 · 高低灯火',paint('纸窗 · '+str(nite),.652,.123,emit=1.38 if nite else .05),XYZ,self.rig,col)
  self.bulbs=Batch('低垂檐灯',lightmat('檐下灯色 · '+str(nite),strength=5.2 if nite else 1.25,dye=True),XYZ,self.rig,col)
  self.red=self.rng.choice([0x832e1d,0x762011,0x652419,0x55241a,0x9e311c,0x5b2a21,0x713324])
  self.green=self.rng.choice([0x17403f,0x233d36,0x2d4e45,0x274046,0x364b48])
  self.wall=self.rng.choice([0xcca77e,0xc6ad86,0xbf7e54,0xd3ad81,0xb59674,0x904a34])
  self.tile=self.rng.choice([0x2a3640,0x344445,0x384441,0x283744,0x35403b,0x393b41,0x373e41])
 def roof(self,z,w,d,height,top=True,square=False):
  # 沿脊线平铺，四角抬起，瓦当高出檐口少许
  q=self.q;dark=V(hexv(self.tile))
  if not top:height*=.632
  W=w*.5;D=d*.5
  hip=min(W*.925,D*(.68 if not square else .94)) if top else D*.42
  def curve0(u,t):
   a=abs(u);edge=a**6.4
   raise0=height*(.315+.134*(not top))*edge*(1.-.21*t)+.074*edge*t
   return z+height*(.446*t+.554*t*t)+raise0
  for s in [-1,1]:
   def pos(u,t):
    return V((u*(W-hip*t),s*(1-t)*D,curve0(u,t)))
   def point(u,t):
    xy=u*2.-1.;p=pos(xy,t)
    return p,None,dark*(.91+.064*cos(u*133.)+.048*sin(u*276.)+.16*sm(0.,.221,t)+.041*cos(48*t))
   self.rove.grid(point,max(16,int(W*14)) if q>=1 else 14,16 if q>=1 else 7,False,s>0)
   def eave(u,t):
    v=pos(u*2-1,.03*t);return v-V((0,0,.096+.125*t)),None,V(hexv(0x70341b))*(1.-.38*t)
   self.rove.grid(eave,28,2,False,s<0)
   steps=round(w/(.195 if q>1 else .304 if q else .704))
   if q>=1:
    for k in range(steps+1):
     u=2*k/steps-1.;center=pos(u,0.)
     c=dark*self.rng.uniform(.86,1.292)
     def channel(t):
      v=pos(u,t)
      v.z+=.014+.0061*sin(t*104.)
      return v
     self.tiles.wire(channel,.0421,16 if q>=2 else 9,6 if q>=2 else 4,c)
     if q>=2:
      rod(self.edge,center+Y*s*.026,center+Y*s*.096,.057,c*1.26,9)
      rim(self.edge,center+Y*.094*s,.053,.005,c*1.541,10,4,Y*s)
      rod(self.cyl,center-Z*.141-Y*.021*s,pos(u,.29)-Z*.147,.039,0x502213,7,caps=False)
    for k in range(1,round(D/.38)) if q==2 else []:
     t=k/round(D/.38)
     self.rove.wire(lambda a:pos(2*a-1,t)+Z*.003,.016,24,4,dark*.58)
   if q>0:
    for off,sz,tone in [(.061,.047,dark*1.18),(.144,.072,0x722713),(.226,.046,0xaf7237),(.278,.028,0x6a3015)]:
     self.edge.wire(lambda a:pos(2*a-1,0.)-Z*off,.056 if off==.061 else sz,24,6,tone)
   def sidept(t,u):
    return V((s*(W-hip*t),u*(1.-t)*D,curve0(1.,t)-.166*(1.-u*u)*(1.-t)))
   def sidegrid(u,t):
    return sidept(t,u*2.-1.),None,dark*(.824+.118*sin(129*u)+.064*cos(56*t))
   self.rove.grid(sidegrid,25 if q else 11,13 if q else 7,False,s<0)
   if q:
    for j in range(2):
     sy=(-1,1)[j]
     self.edge.wire(lambda t:sidept(t,sy)+Z*(.068+.086*(1.-t)**6),.075,15,6,dark*1.34)
     if q>=2:
      tip=sidept(.0,sy)+Z*.155
      self.edge.line([tip,tip+V((.166*s,.173*sy,.026)),tip+V((.248*s,.244*sy,.304))],lambda t:.076*(1.-.87*t),12,6,dark*1.28)
    self.edge.wire(lambda t:sidept(0.,t*2.-1.)-Z*.144,.055,18,6,0x65251a)
    for k in range(round(d/.281)) if q>1 else []:
     u=k/round(d/.281)*2-1
     self.tiles.wire(lambda t:sidept(t,u)+Z*.018,.033,9,5,dark*1.103)
   if top:
    end=pos(s,1.)
    self.edge.wire(lambda t:pos(s*t,1.)+Z*.066,.113,10,8,dark*1.26)
    if q:
     self.edge.line([end,end+V((s*.296,0,.126)),end+V((s*.436,0,.221)),end+V((s*.428,0,.535))],lambda t:.128*(1.-.817*t),12,8,dark*1.45)
     self.edge.line([end+Z*.137,end+V((s*.04,0,.479)),end+V((s*.321,0,.536)),end+V((s*.338,0,.376))],.058,14,7,dark*1.4)
 def pillar(self,u,y,base,h,r):
  pos=V((u,y,base));c=self.red
  if self.q==0:
   panel(self.beam,pos+Z*h*.5,(2*r,2*r,h),c);return
  rod(self.cyl,pos,pos+Z*h,r,c,14,r*.914,caps=False)
  for z,rr,d,tone in [(.0,1.25,.142,0x56504a),(.139,1.08,.051,0x4b301a),(.181,1.008,.021,0xcb8439),(h-.428,.955,.042,0xc0883b),(h-.213,1.00,.137,self.green)]:
   rod(self.cyl,pos+Z*z,pos+Z*(z+d),r*rr,tone,16,caps=False)
  top=pos+Z*(h-.104)
  if self.q>=1:
   for j in range(3):
    w=(j+1)*r*2.2;ey=.088*j
    panel(self.join,top+Z*j*.136-Y*ey,(w,.334,.132),self.green if j%2 else 0x792916)
    if self.q>=2:
     for sign in [-1,1]:
      d1=top+Z*j*.136-Y*ey+X*sign*w*.389
      panel(self.join,d1+Z*.074,(.119,.203,.11),0x9d572d)
      panel(self.join,d1-Y*.168,(.076,.035,.066),0xc5914b)
   slab(self.join,top+Y*.386-Z*.073,top-Y*.613+Z*.278,.192,.181,self.red)
   if self.q>=2:panel(self.paint,top-Y*.583+Z*.28,(.173,.116,.033),0xd9a85a)
 def door(self,x,y,z,w,h,k):
  r=self.rng;q=self.q;dim=r.uniform(.67,1.16)
  day=V(hexv(r.choice([0x572e1e,0x925d3a,0x42291e,0x744828,0xae7756])))
  night=V(hexv(r.choice([0x331917,0xe16529,0x914025,0xc2702d,0xffb44e,0xba592c,0xb55012])))
  c=(night if self.nite else day)*dim
  panel(self.paper,(x,y,z),(w,.041,h),c)
  if q==0:
   for i in range(4):panel(self.board,(x+(i-1.5)*w*.289,y-.032,z),(.065,.068,h),0x321a14)
   return
  for side in [-1,1]:
   panel(self.board,(x+side*w*.5,y-.046,z),(.065,.108,h+.104),self.red)
   panel(self.board,(x,y-.044,z+side*h*.5),(w,.122,.093),self.red)
  div=max(3,round(w/(.111 if q>=2 else .228)))
  for j in range(1,div):
   xx=x+w*(j/div-.5)
   panel(self.board,(xx,y-.044,z),(.0146 if j%5 else .04,.043,h),0x381e12 if j%5 else self.red)
  for j in range(1,7):
   if j in [3,4] and q<2:continue
   panel(self.board,(x,y-.044,z+h*(j/7-.5)),(w,.041,.022 if j%3 else .048),0x4e2916)
  if q>=2 and self.nite:
   for side in [-1,1]:
    for row in range(round(w/.26)):
     a=V((x-w*.5+(row+.5)*.26,y-.069,z+side*h*.36))
     for j in [-1,1]:
      slab(self.paint,a-X*.077+Z*.058*j,a-X*.006-Z*.067*j,.025,.018,0x784729,Y)
 def standing(self,width=8.4,depth=6.1,floors=2,pavil=False,lanterns=True):
  w=width;d=depth;h=3.29 if w>6. else 3.05
  q=self.q;n=max(2,round(width/2.44));step=width/n
  if q>=1:panel(self.beam,(0.,0.,.069),(w+.64,d+.36,.153),0x6c6156)
  for k in range(floors):
   z=k*h
   wallh=h-.12
   front=-.5*d
   panel(self.beam,(0,.38,z+wallh*.5),(w-.087,d-.81,wallh),self.wall)
   panel(self.beam,(0,.0,z+.046),(w+.3,d+.115,.11),0x69371d)
   for j in range(n+1):
    x=step*j-.5*w
    self.pillar(x,front,z,h-.063,.127 if w<7 else .144)
    if j==n:continue
    mid=x+step*.5
    self.door(mid,front+.727,z+1.636,step-.17,1.921 if k or j%2 else 2.47,k)
    if k==0 and lanterns and q:
     if q>=2 and j in [0,n-1]:
      lightcage(self.col,(x+.306,front-.304,z+2.44),.17,0 if j%2 else 1,.578,self.rig,N=0,seed=474+j,power=3.96 if self.nite else 1.96,fine=False)
    if k>0 or pavil:
     for a in [0.086,.24,.73,.85]:
      panel(self.board,(mid,front-.15,z+a),(step+.034,.088,.068),self.red)
     for l in range(8 if q else 4):
      panel(self.board,(x+step*(l+.5)/(8 if q else 4),front-.15,z+.444),(.052,.052,.693),self.red)
    if self.nite or j%2:
     if q<2 or k or not lanterns:
      c=V(hexv(self.rng.choice((0xff9631,0xfa6219,0xe43d0f,0xffc469))))
      for s in [-1,1]:
       p=V((mid+s*step*.331,front-.254,z+2.44))
       self.bulbs.glob(p,(.115,.115,.204),10,6,col=c)
       if q:panel(self.join,p+Z*.344,(.015,.015,.37),0x391916)
   for top,dia,c in [(h-.24,.277,self.green),(h-.397,.055,0xad662f),(h-.517,.125,self.red),(h-.586,.031,0xb28847)]:
    panel(self.beam,(0,front,z+top),(w+.334,.167,dia),c)
   if k==0 or q:
    for side in [-1,1]:
     panel(self.beam,(side*(w*.5-.025),0,z+1.36),(.133,d,.118),self.red)
     for j in range(4):
      panel(self.beam,(side*(w*.5-.025),d*((j+.5)/4.-.5),z+1.51),(.11,.137,h-.17),self.red)
   if q>=1 or k==floors-1:self.roof(z+h+.172,w+1.662,d+1.69,min(d*.355,2.62),k==floors-1)
  self.done()
  return self
 def done(self):
  for x in [self.beam,self.join,self.board,self.paint,self.paper]:finish(x,True,.008 if self.q>=2 and x==self.beam else 0)
  self.edge.done();self.rove.done();self.cyl.done();self.tiles.done()
  vis(self.bulbs.done())
def clouds(col,source=7,width=310.,height=None,distance=116.,offset=0.,alt=0.,yaw=0.,power=1.71,origin=(0,0,0)):
 # 远处是一面固定的天幕。城市、镜头、人物和水中的反光都在实际空间里成像。
 night=source==6
 h=height or width/3.
 q=Batch('天幕 · '+('月上汴京' if night else '云开汴京'),lightmat('远天'+str(source)+'-'+str(power),strength=power,image=source),XYZ,None,col)
 axis=turn_z(yaw,1,0);rear=turn_z(yaw,0,1)
 center=V(origin)+distance*rear+axis*offset+Z*(h*.347+alt)
 def sky(u,v):
  return center+width*(u-.5)*axis+h*(v-.5)*Z,(u,v)
 q.grid(sky,12,4)
 return vis(q.done())
def floorstones(col,p,width,length,seed=12,dark=False):
 r=random.Random(seed);rr=r.uniform
 m=paint('雨后 · 地面',.264,.398,shine=.224,bump=.0037,scale=17.33)
 n=m.node_tree.nodes;L=m.node_tree.links.new;bs=n['Principled BSDF']
 if not m.get('wet'):
  tx=n.new('ShaderNodeTexCoord')
  no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1.31;no.inputs['Detail'].default_value=4.;L(tx.outputs['Object'],no.inputs['Vector'])
  rg=n.new('ShaderNodeMapRange');rg.inputs['From Min'].default_value=.33;rg.inputs['From Max'].default_value=.6;rg.inputs['To Min'].default_value=.174;rg.inputs['To Max'].default_value=.686;rg.clamp=True
  L(no.outputs['Fac'],rg.inputs[0]);L(rg.outputs[0],bs.inputs['Roughness']);m['wet']=True
 q=Batch('沿河 · 石板路',m,XYZ,None,col);c=V(p)
 w=.913;l=.623
 for j in range(round(length/l)+1):
  for k in range(round(width/w)+1):
   g=c+V((w*k-width*.5+w*.5*(j%2),j*l-length*.5,-.042+rr(-.002,.002)))
   col0=V(hexv(r.choice([0x6e6251,0x81776b,0x72685b,0x857464,0x736455])))*(1.07 if not dark else .56)
   panel(q,g,(w-.005,l-.005,.082),col0)
 finish(q,True,.0045)

