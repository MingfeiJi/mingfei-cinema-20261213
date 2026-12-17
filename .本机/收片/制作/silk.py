"""衣冠。头部参照绢花设定图，身体另用全身三视图。造型坐标和裁片以全身图像素为单位。"""
from loom import *
import random
from petals import blossom,leaf

def weave(m,amount=.272):
 if m.get('weave'):return m
 m['weave']=1
 t=m.node_tree;n=t.nodes;L=t.links.new
 bs=n.get('Principled BSDF')
 def node(name,x,y):
  v=n.new('ShaderNode'+name);v.location=(x,y);return v
 coord=node('TexCoord',-1330,180).outputs['Object']
 def math(a,b,name,x,y):
  v=node('Math',x,y);v.operation=name
  for j,val in enumerate([a,b]):
   if isinstance(val,bpy.types.NodeSocket):L(val,v.inputs[j])
   else:v.inputs[j].default_value=val
  return v.outputs[0]
 def weaveaxis(axis,scale,y):
  w=node('TexWave',-1046,y);w.wave_type='BANDS';w.bands_direction=axis
  w.inputs['Scale'].default_value=scale;w.inputs['Distortion'].default_value=.78;w.inputs['Detail'].default_value=2.5;w.inputs['Detail Scale'].default_value=.017
  L(coord,w.inputs['Vector']);return w.outputs['Fac']
 cross=math(weaveaxis('X',209,520),weaveaxis('Z',318,170),'MULTIPLY',-760,330)
 no=node('TexNoise',-1046,-164);no.inputs['Scale'].default_value=279;no.inputs['Detail'].default_value=1.8;no.inputs['Roughness'].default_value=.564
 L(coord,no.inputs['Vector'])
 q=math(cross,no.outputs['Fac'],'ADD',-576,290)
 bn=node('Bump',-138,-40);bn.inputs['Strength'].default_value=.27;bn.inputs['Distance'].default_value=.00039
 L(q,bn.inputs['Height']);L(bn.outputs['Normal'],bs.inputs['Normal'])
 mul=node('MixRGB',74,338);mul.blend_type='MULTIPLY';mul.inputs[0].default_value=amount
 if bs.inputs['Base Color'].is_linked:L(bs.inputs['Base Color'].links[0].from_socket,mul.inputs[1])
 else:mul.inputs[1].default_value=bs.inputs['Base Color'].default_value
 L(math(q,1.34,'MULTIPLY',-304,331),mul.inputs[2]);L(mul.outputs[0],bs.inputs['Base Color'])
 return m
class Tailor:
 def __init__(self,p):
  self.p=p;self.i=i=p.index;self.r=random.Random(332+i)
  self.s=p.eyeLevel/881.
  self.ori=p.eyeLevel-.353
  self.col=coll(p.name+' | 衣装')
  self.coats=[0x96402e,0x954035,0x286276,0x495b62]
  self.skirts=[0x233f41,0x2a4066,0x852e29,0x362d2c]
  self.body_line=Curve([(192,29,29,-34),(202,36,36,-41),(210,41,39,-42),(218,52,43,-43),(225,67,46,-45),(236,83,49,-47),(248,86,53,-50),(261,82,58,-51),(278,78,63,-50),(298,73,67,-49),(315,69,65,-48),(335,63,59,-46),(352,61,53,-45),(369,64,51,-46),(375,63,50,-46),(381,57,47,-44),(388,51,44,-42),(396,49,43,-42),(407,52,43,-43)])
  self.trim=mat('象牙绢衬',0xead5b6,.68,.158,velvet=.191,bump=.00026,scale=940)
  self.russet=mat(p.name+' · 胭脂绢',self.coats[i],.643,.18,velvet=.071,bump=.00025,scale=1270)
  self.ink=mat(p.name+' · 镶边',0x652921 if not i else self.coats[i],.661,.21,velvet=.079,bump=.00017,scale=1310)
  self.gold=mat('錾金',0xd6a250,.32,.54,metal=.76)
  self.yarn=mat('绣线',rough=.49,spec=.24,dye=True,velvet=.14)
  self.tulle=mat(p.name+' · 夏衫',rough=.69,spec=.165,src=2,dye=True,gain=1.11,bump=.00026,scale=1160,velvet=.091)
  self.outer=weave(mat(p.name+' · 棉麻本色',rough=.661,spec=.178,dye=True,velvet=.108),.455)
  self.collar=weave(mat(p.name+' · 襟边',self.coats[i],rough=.67,spec=.169,velvet=.071),.486)
  weave(self.trim,.27)
  self.seams=self.batch('缝线',self.yarn)
  self.thread=self.batch('绣花',self.yarn)
  self.knot=self.batch('扣袢',self.yarn)
  self.torso=False
  self.skin=mat(p.name+' · 手部',rough=.49,spec=.215,dye=True,skin=True,bump=.000097)
  self.arm_keys={};self.handctl={}
 def co(self,x,d,y):return (x*self.s,-d*self.s,(1003.-y)*self.s-self.ori)
 def lower(self,x,d,y):return (x*self.s,-d*self.s,(1003.-y)*self.s)
 def batch(self,name,m,up=True):
  return Batch(self.p.name+' · '+name,m,self.co if up else self.lower,self.p.rig if up else self.p.root,self.col)
 def upper(self):return [(1.,.96,.93),(.82,.83,.91),(.114,2.31,3.32),(.216,1.49,1.9)][self.i]
 def surface(self,x,y):
  w,front,back=self.body_line(y);t=clamp(x/w,-.999999,.999999);k=abs(t)
  rf=sqrt(max(.0,1.-t*t))
  avg=.5*(front+back);r=(front-back)*.5
  A=atan2(t,rf)
  fold=(.67*sin(16*A-y*.017)+.46*sin(23*A+y*.029)+.31*sin(34.*A+y*.046))
  z=avg+r*rf*(1.+.195*t*t)
  z+=2.1*g((abs(x)-24)/16,(y-296)/23)-2.05*g(x/14,(y-293)/26.)
  z+=fold*(.31+1.48*sm(280,370,y))*(1-.82*sm(.73,.96,k))
  z+=g((y-368)/17.)*(1.+1.2*sin(x*.32+1.7*cos(x*.057)+y*.13)+.96*sin((y+.26*x)*.43))
  z+=1.18*sin((abs(x)*.62+y)*.391)*g((y-309)/31)*sm(.32,.83,k)
  return z
 def blouse(self):
  self.torso=True
  shirt=self.batch('短襦 · 前襟与后片',self.outer)
  for side in (1,-1):
   for sign in [-1,1]:
    def front(t,u):
     v=204.8+u*191.;back=side==-1
     y=v+sm(235.,204.,v)*((sin(t*pi*.5)**2)*4.-(1.-abs(sin(t*pi*.5)))*(3.6 if back else .0))
     w,fr,ba=self.body_line(y)
     gap=0. if back else min(w-.15,max(.0,.636*(267.-y)+2.))
     a=mix(asin(gap/w),pi*.5,t)
     x=sin(a)*w*sign
     d=self.surface(x,y) if not back else (fr+ba)*.5-(fr-ba)*.5*cos(a)*(1.+.174*sin(a)**2)+cos(a)*(sin(16*a*sign-v*.039)+.49*cos(33*a*sign+sin(v*.076)))*sm(253,361,v)
     if t>=.99999:d=(fr+ba)*.5
     base=V(hexv(self.coats[self.i]))*(.9+.063*cos(x*.21+v*.086)+.027*cos(1.642*x+v*.021)+.025*sin(v*2.1+sin(x*.273))+.016*cos(x+v*.58))
     base*=1.-.142*sm(43,78,abs(x))*sm(215,274,v)
     base*=.79+.22*sm(369,306,v)
     return (x,d,y),None,base
    shirt.grid(front,77,125,False,side*sign==1)
  shirt.done()
  self.lapels()
  self.embroidery()
 def lapels(self):
  # 交领沿颈后绕到前胸，右片止于左襟里。每一道绲边有独立宽度。
  i=self.i
  allcloth=self.batch('交领与后领 · 外襟',self.collar)
  under=self.batch('内领 · 两层白绢',self.trim);binding=self.batch('襟缘 · 滚边',self.ink)
  neck=Curve([(0,0,-46,198),(.36,21,-40,198),(.68,34,-19,201),(.9,37,4,204),(1,36,17,208)])
  edge=Curve([(208,36,17),(213,34.2,28),(223,28.5,39),(235,21,46),(245,14.9,50),(255,7.6,52),(266,0,55),(280,-9,58),(302,-23.,57),(324,-37,49),(351,-50,42),(369,-56.2,37),(383,-51,34)])
  def curve(s,v,out):
   z=out
   if v<0:
    t=1.+v
    x,d,y=neck(t)
    approach=sm(.55,1.,t)
    x+=z*(.35+.48*approach)*sin(t*pi*.5)
    d-=z*(1.-approach)*.41
    y+=z*(.99-.55*approach)
    h=self.surface(x,y)
    d=mix(d,h+2.,sm(.942,1.23,t))
   else:
    y=208.+v;x,_=edge(y)
    move=sm(0,14.,v)
    x+=z*mix(.86,.806,move)
    y+=z*.513
    w=self.body_line(y)[0]
    x=clamp(x,-w+.33,w-.33)
    h=self.surface(x,y)
    d=mix(17.5+1.73*v,h+2.67,sm(-2.,9.,v))
    if s>0:d+=1.5*sm(246.,262.,y)
    if s<0:d-=3.5*sm(263.,275.,y)
   return V((x*s,d,y))
  lining=self.batch("内领里布",self.trim)
  paths={}
  for s in [-1,1]:
   to=175. if s>0 else 70.
   def sample(t,k,raised=.0):
    r=mix(-64.,to,t)
    v=r/64. if r<0 else r
    p=curve(s,v,k)
    fac=sm(-34.,9.,r)
    p.y+=raised*fac
    p.z-=raised*(1.-fac);p.x+=s*raised*sin(t*pi)*.371
    return p
   paths[s]=(sample,to)
   # 领口内衬。沿脖颈向下兜住领底，防止露出衣内。
   def undercollar(u,t):
    a=sample(t,-2.,.57)
    b=a.copy();b.x*=.71;b.y*=.463;b.z+=17.
    return mix(a,b,u)+V((0,0,1.1*sin(pi*u)))
   lining.grid(undercollar,8,114,False,s>0)
   def returning(u,t):
    a=sample(t,22.97,.59)
    b=a.copy();b.x*=.762;b.y*=.673;b.z+=16.6
    return mix(a,b,u)+V((0,.27*sin(u*pi),.29*sin(u*pi)))
   allcloth.grid(returning,8,104,False,s<0)
   # 折起的两层绲边
   for lo,hi,layer in [(-2.32,2.67,.5),(2.6,6.62,.34)]:
    def collar(u,t):
     return sample(t,mix(lo,hi,u),.39+layer+.56*sin(pi*u)**.53)
    under.grid(collar,8,109,False,s>0)
    for k in (lo,hi):under.wire(lambda t:sample(t,k,.38+layer),.382,104,5)
    self.seams.wire(lambda t:sample(t,lo+1.03,layer+.84),.145,126,4,0xbfa589)
   def flap(u,t):
    a=mix(6.48,23.25,u)
    p=sample(t,a,.62+.78*sin(pi*u)**.45)
    # 依裁片长度取纹理，不烘入其他服饰
    v=222.+min(1.,max(0.,((to+64.)*t-67.)/172.))*146.
    x=mix(12.,26.,u)+(266.-v)*.614
    return p
   allcloth.grid(flap,13,125,False,s>0)
   for k in [6.69,22.91]:
    binding.wire(lambda t:sample(t,k,.63),.326,143,6)
    self.seams.wire(lambda t:sample(t,k+(.95 if k<11. else -1.21),1.18),.161,127,6,[0xc26d53,0xc97263,0x5b8a7f,0x788277][i])
    if self.p.fine:
     for idx in range(7,int((to+64.)*.68)-2):
      t=idx/((to+64.)*.68)
      self.seams.wire(lambda u:sample(t+.854*u/(to+64.),k+(1.61 if k<11. else -1.94),1.46),.082,3,4,[0xe59972,0xe59177,0x82c7ad,0x7a969b][i])
   # 胸前小花扣
   if s>0:
    def stud(x,y,r,shade):
     p=sample((y-208.+64.)/(64.+to),x,1.88);p.y+=.36
     for j in range(5):
      a=j*TAU/5+.24;k=r*(.58+.05*sin(a+5))
      self.knot.glob(p+V((cos(a)*k,.077,sin(a)*k)),(r*.423,r*.193,r*.283),10,6,a,shade)
     self.knot.glob(p+V((0,1.,0)),(r*.248,r*.19,r*.248),11,7,col=0xeeb35d)
    stud(14.,283.,6.19,0xf6ddb1);stud(11.7,300.,2.27,0xf3d391)
    stud(16.,267.,2.47,0xd89962)
    for j in [-1,1]:
     for k in range(3):
      tv=(k*3.76+266.4-208.+64.)/(64.+to)
      x=14.+j*(3.-.87*k);pt=sample(tv,x,1.85)
      self.knot.glob(pt,(1.98,.56,.725),10,5,j*.734,0xe8ba76)
  allcloth.done();under.done();binding.done();lining.done();self.knot.done()
 def embroidery(self):
  q=self.thread
  def place(x,y,z=.58):return V((x,self.surface(x,y)+z,y))
  for sign in [-1,1]:
   stem=[(sign*62,239),(sign*57,250),(sign*43,266),(sign*44,287)] if sign==1 else [(-65,242),(-58,255),(-39,262),(-41,286)]
   axis=bezier([(x,0,y) for x,y in stem])
   def pt(t):
    z=axis(t);return place(z.x,z.z)
   color=[0x723023,0x7b332a,0x174945,0x264045][self.i]
   q.wire(pt,lambda u:.326*(1.-.67*u),43,5,color)
   for j in range(8):
    t=(j+.37)/8;z=axis(t);sig=1 if j%2 else -1
    dl=V((sig*sign*(4.6+1.*sin(j)),0,1.67*sig-3.4))
    def leafmark(u,t):
     xy=z+dl*u+V((dl.z,0,-dl.x))*(sin(pi*u)*(.422*t-.271))
     return place(xy.x,xy.z,.46+.26*sin(t*pi)),None,color
    q.grid(leafmark,9,4)
  self.thread.done();self.seams.done()
 def skirt(self):
  p=self.p;i=self.i
  cloth=weave(mat(p.name+' · 百褶裙',rough=.66,spec=.184,velvet=.093,dye=True),.263)
  q=self.batch('云青裙 · 纵褶',cloth,False)
  rails=Curve([(394,45,42),(407,53,49),(423,66,63),(441,75,72),(492,86,82),(534,92,89),(626,102,98),(794,116,112),(912,122,118),(961,126,121),(976,127,124)])
  def folds(t,u):
   a=(2*t-1)*pi;v=395.+578*u
   x,y=rails(v)
   f=sm(392,460,v);phase=a*59+sin(a*11.-.03*v)*.18+sin(7.*a+v*.004)*.39
   pleat=sin(phase)*2.41+cos(phase*2.)*.82+.43*sin(phase*3.)
   big=2.5*sin(11.*a+v*.008)+1.71*cos(a*7+v*.0028)
   rad=(pleat+big)*(.33+.69*f)+1.93*sin(17*a+cos(.016*v))*f
   x=(x+rad)*sin(a);d=(y+rad)*cos(a)
   y0=v+(1.8*cos(9*a)+2.3*sin(18*a+.412)+.83*pleat-2.8*abs(sin(a)))*u**3
   # 侧光时裙缘会轻微迎风
   # 褶底暗，褶顶能接住光，裙缘织入两重花边
   c=V(hexv(self.skirts[i]))*(.88+.242*sin(phase)+.081*sin(a*13.+u*.6)+.113*cos(a*71.+.24*sin(v*.017)))
   c*=.96+.164*sin(a*91.)+.08*sin(a*137.)+.038*cos(v*.51)
   if v>=930:
    trim=sm(936,940,v)*sm(958,954,v)
    c=mix(c,V(hexv([0x76291b,0x1b324b,0x4d3330][i])),trim)
    gy=g((v-939)/.98)+g((v-955)/.96)+g((v-947.-3.*cos(a*43))/.94)
    if i==1:
     gy=g((v-940)/1.56)+g((v-956)/.98)+g((v-948.-4.3*abs(cos(a*54)))/1.34)
    elif i==2:
     gy=g((v-938)/1.02)+g((v-942)/.91)+g((v-956)/1.3)
    c=mix(c,V(hexv([0xe3ad71,0x9bbabd,0xa6866c][i])),clamp(gy))
   def wave(k):
    h=u**1.76
    return (x+k*h*(9.+5*cos(3*a+u*1.47)),d+h*k*(3.2+2.7*sin(5.*a+2.*u)),y0-abs(k)*1.7*h*(1.+sin(4*a)))
   return (x,d,y0),None,c,{'风向右':wave(1.),'风向左':wave(-1.)}
  q.grid(lambda t,u:folds(t,u*.916),348 if p.fine else 156,48 if p.fine else 24,True,True)
  q.grid(lambda t,u:folds(t,.916+.084*u),348 if p.fine else 156,47 if p.fine else 24,True,True);q.done()
  # 软底绣鞋
  soles=self.batch('千层底鞋',self.yarn,False)
  for s in (1,-1):
   px=s*29.;d=s*4.5
   soles.glob((px,d,998),(24,59,5.),31,11,col=0xa58063)
   soles.glob((px,d,990),(23.9,58,11),33,13,col=0x332525)
   soles.glob((px,d-25,976),(18,32,26),25,19,col=0x30221d)
   soles.line([(px,d+20,979),(px,d+52,981),(px,d+57,989)],.734,17,5,0xbc915d)
  soles.done()
  self.sash()
 def sash(self):
  p=self.p;r=p.rng
  strap=mat('腰带 · 赭红绢',0x71311c,.58,.21,bump=.00019,scale=933,velvet=.073)
  q=self.batch('腰封',strap,False);st=self.batch('腰封 · 压线',self.yarn,False)
  def belt(u,t):
   a=u*TAU;w=56.3+.71*sin(8.7*t+a)+.51*sin(t*24+2*a)+1.33*abs(t-.5)*2.
   return (sin(a)*w,cos(a)*(w-3.3),380.4+23.7*t+1.3*sin(a-.52))
  q.grid(belt,94,23,True,True)
  for t0 in (.0,.14,.43,.71,.942,1.):
   st.wire(lambda u:belt(u,t0),.48,95,6,0xc36e43 if t0 not in [.0,1.] else 0x431e13)
  if self.i==2:
   q.done();st.done();return
  q.glob((30.,45.,398.),(6.3,6.5,7.4),18,11)
  for sign in [-1,1]:
   def drape(u,t):
    x=30.+4.25*sign+13.*(u-.5)+2.7*sin(4*t)+1.27*sin(t*8.)
    return (x,51.+18*sin(t*3.)+47.*t+.88*sin(8*u)+.52*sign,398.+t*(193.+31.*sign)-sign*u*10*t**2)
   q.grid(drape,10,56,False,True)
   for a in (.067,.93):st.wire(lambda t:drape(a,t),.24,39,5,0xbf6744)
  q.done();st.done()
  jade=mat('玉璧 · 深青',0x446057,.23,.45,skin=True,coat=.41)
  disk=self.batch('双穗玉璧',jade,False)
  disk.wire(lambda t:(50+10.6*cos(t*TAU),65.+sin(t*TAU)*1.99,445.+14.66*sin(t*TAU)),4.06,52,14);disk.done()
  gold=self.batch('垂带',self.gold,False)
  gold.line([(34.,46.,397.),(50.,55.,415.),(53.,64.,436.)],.8,20,6)
  gold.glob((50.,65.,464.),(2.81,2.2,3.6),17,8)
  for s in [-1,1]:
   gold.line([(50,65.,461.),(51.+s*2.,81.,482.),(51.+s*3.1,88.,520.),(54.+s*3.6,95.,566.)],1.4,23,6)
  gold.done()
 def dress(self):
  from workwear import boatsuit,apron
  self.blouse()
  if self.i==3:
   boatsuit(self)
  else:
   self.skirt()
   if self.i==2:apron(self)
