"""清早一盏茶。倾壶、落点、液面、茶沫、蒸汽按秒联动。"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wind import *
def porcelain(col):
 # 斗笠盏和葵口托盏。圆弧连续，足圈与口缘分别施釉。
 outer=mat('龙泉 · 青釉',0x80aca5,.213,.377,coat=.44,bump=.000025,scale=1151)
 q=Batch('青瓷 · 葵口托盏',outer,XYZ,None,col)
 margin=Batch('金缮 · 素缘',mat('口缘 · 褐金',0xc79450,.332,.347,metal=.764),XYZ,None,col)
 def fluted(p,i,a,r,z,d):return p+d*(.0031*r/.092*cos(8*a))+Z*(.00133*sm(.061,.096,r)*cos(8*a))
 revolve(q,(0,0,0),[(.001,.002),(.038,.002),(.039,.001),(.0399,.0003),(.0412,.0001),(.0422,.001),(.044,.003),(.052,.003),(.069,.003),(.077,.004),(.081,.006),(.089,.012),(.094,.015),(.096,.0152),(.0963,.0161),(.0956,.017),(.094,.0174),(.092,.0167),(.083,.011),(.075,.0087),(.06,.007),(.033,.0052),(.001,.0052)],None,156,twist=fluted)
 rim(margin,(0,0,.0085),.036,.00068,None,72,8)
 rim(q,(0,0,.0083),.037,.00167,None,90,12)
 bowl=[(.0002,.0094),(.018,.0094),(.0196,.0083),(.0199,.0059),(.0207,.0056),(.0225,.0057),(.0231,.0063),(.0234,.011),(.0241,.0118),(.0291,.013),(.034,.0162),(.039,.021),(.045,.0276),(.0511,.0351),(.0551,.0422),(.0591,.0494),(.0632,.0556),(.0669,.0597),(.0677,.0610),(.0672,.06148),(.0659,.06129),(.0647,.0602),(.0614,.057),(.0569,.050),(.054,.045),(.049,.0373),(.044,.030),(.0362,.0216),(.0309,.0182),(.025,.0169),(.01,.01631),(.0001,.01614)]
 revolve(q,(0,0,0),bowl,None,159)
 for z,r,d in [(.06101,.06719,.00052),(.05974,.06682,.00037),(.0449,.05701,.00021),(.047,.05811,.00026),(.0127,.0287,.00046)]:
  rim(margin,(0.,0.,z),r,d,None,111,6)
 blue=Batch('盏心 · 莲纹',mat('刻花 · 湖蓝',0x396469,.251,.31,coat=.28),XYZ,None,col)
 for j in range(25):
  a=j*TAU/25
  spoke=V((cos(a),sin(a),0.));tangent=Z.cross(spoke)
  def ribbon(u,v):
   b=TAU*u
   t=.5-.48*cos(b)*v
   d=.0031*sin(b)*(.48+.81*t)*v
   rad=.034+.0188*t-.0005*(d/.003)**2
   return spoke*rad+tangent*d+Z*(.01615+.01962*t+.00221*t*t)
  blue.grid(ribbon,22,4,True)
 for obj in [q,margin,blue]:obj.done()
def fill(col,N):
 rng=random.Random(2);rr=rng.uniform
 base=empty('盏中 · 茶汤',None,col,(0,0,.048))
 liquid=mat('茶 · 琥珀清透',0x67340b,.084,.446,coat=.348)
 bs=liquid.node_tree.nodes['Principled BSDF'];bs.inputs['Transmission Weight'].default_value=.483;bs.inputs['IOR'].default_value=1.337
 bs.inputs['Emission Color'].default_value=(*hexv(0x4c2405),1.);bs.inputs['Emission Strength'].default_value=.168
 sh=Batch('一圈圈涟漪',liquid,XYZ,base,col)
 # 半径越大，波高越低，波峰从入水点向外运动
 def wave(u,t):
  ang=TAU*u;d=.05843*t**.91+.00004
  x=cos(ang)*d;y=sin(ang)*d
  v=618.*d+.293*sin(ang*4+t*3.1)+.126*cos(ang*7+5.331*t)+.319*sin(3.14*t+ang*2.)
  scale=(.000591+.0034*exp(-d*115))*(1.-.961*t)*(.87+.118*sin(ang*3+.68*t))
  z=-.0041*exp(-(d/.006)**2)+.00071*sm(.967,1.,t)
  p=V((x,y,z))
  return p,None,None,{'波峰':p+Z*sin(v)*scale,'波谷':p+Z*cos(v)*scale,'次波':p+Z*.37*scale*sin(v*.53+2.*ang)}
 sh.grid(wave,141,121,True)
 o=sh.done()
 for j,key in enumerate(list(o.data.shape_keys.key_blocks)[1:]):
  key.slider_min=-1.;key.slider_max=1.
  for f,t,u,e in every_frame(N):
   key.value=sin(13.91*t-pi/2*j)*(.91-.311*sm(.752,1.,u));kf(key,'value',f)
 # 以相同的流量曲线控制液面和湿泡的高度
 for f,t,u,e in every_frame(N):
  v=.18*u+.82*sm(-.11,1.11,u)
  go(base,f,(0.,0.,.046+.00826*v),resize=(.946+.098*v,.946+.098*v,1.))
 foam=mat('茶沫',0x997039,.164,.453,coat=.656);foam.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=.38
 bubbles=Batch('贴着瓷壁的细泡',foam,XYZ,base,col)
 for j in range(171):
  a=rr(0,TAU);d=rr(.0527,.0559);p=V((d*cos(a),d*sin(a),.000054))
  w=rr(.00018,.001331)
  bubbles.glob(p,(w,w,w*.594),9,5)
 bubbles.done()
 refl=Batch('灯光碎在茶里',lightmat('茶沫 · 碎金',0xffcb67,3.1),XYZ,base,col)
 froth=Batch('茶沫 · 白色',foam,XYZ,base,col)
 for j in range(189):
  a=rr(0,TAU);d=rr(.0041,.01341);p=V((d*cos(a),d*sin(a),.000194))
  w=rr(.00008,.000931)
  froth.glob(p,(w,w,w*.823),9,6)
  if j%5==4:refl.glob(p+Z*w*.64-X*w*.31,(w*.284,)*3,7,4)
 for b in [refl,froth]:
  o=b.done()
  for f,t,u,e in every_frame(N):
   s=.78+.131*sin(t*11.41)+.018*cos(t*21.11)
   go(o,f,(.00091*sin(4.34*t+.37),.0019*cos(3.114*t),.0002),(.016*sin(12.*t),.073*cos(7.33*t),t*.749),s)
 # 茶壶在镜外，真实三维锥形水柱靠着壶嘴弯折下落，细丝高光在表面滚动。
 stream=mat('茶流',0xc0802b,.071,.453,coat=.335)
 bs=stream.node_tree.nodes['Principled BSDF'];bs.inputs['Transmission Weight'].default_value=.732;bs.inputs['IOR'].default_value=1.33
 q=Batch('茶流 · 细水',stream,XYZ,None,col)
 def drop(u,t):
  a=TAU*u;v=57*t+.43*cos(a*3.-t*7.);d=.00327+.0021*t*t+.0013*exp(-72*t)
  center=V((.055*t**1.3,.01*t,.044+.193*t-.035*t*t))
  normal=V((cos(a),sin(a),-.26*t*cos(a)))
  c=center+normal*(d*(1+.047*sin(5*a+t*2.9)))
  return c,None,None,{'入盏':c+normal*.00042*cos(v)+X*.00119*sin(v*.44),'绕动':c+normal*.00041*sin(v)+Y*.00075*sin(17*t)}
 q.grid(drop,32,112,True)
 o=q.done()
 for j,key in enumerate(list(o.data.shape_keys.key_blocks)[1:]):
  key.slider_min=-1.
  for f,t,u,e in every_frame(N):
   key.value=.923*sin(17.*t-j*pi*.5);kf(key,'value',f)
 for f,t,u,e in every_frame(N):
  go(o,f,(.00161*sin(4.34*t+.37),.00175*cos(3.114*t),0.),(.004*sin(t*11),.002*cos(t*6.173),-.132*e))
 for j in range(23):
  q=Batch('迸溅',stream,XYZ,base,col)
  w=rr(.000367,.00166);q.glob((0.,0.,.0),(w,w,w*1.418),10,6);o=q.done()
  a=rr(0,TAU);start=rng.randint(-3,N);vx=rr(.018,.033);h=rr(.004,.023);span=rng.randint(9,18)
  for f in range(min(1,start),N+1):
   u=clamp((f-start)/span)
   p=V(((.005+vx*u)*cos(a),(.005+vx*u)*sin(a),h*4*u*(1.-u)))
   go(o,f,p,(.31*sin(u*TAU),u*1.83,.0),.001+sm(0,.12,u)*sm(1.,.82,u))
def smoke(col,N):
 # 不同方向的小截面带呈空间螺旋，受风时向同一侧弯曲。
 m=mat('水汽',0xffffff,rough=1.)
 tr=m.node_tree;n=tr.nodes;L=tr.links.new
 out=n['Material Output'];n.remove(n['Principled BSDF'])
 src=n.new('ShaderNodeVertexColor');src.layer_name='釉色'
 add=n.new('ShaderNodeEmission');add.inputs[0].default_value=(*hexv(0xffdfae),1.);add.inputs[1].default_value=2.4;L(src.outputs[0],add.inputs[0])
 trans=n.new('ShaderNodeBsdfTransparent');both=n.new('ShaderNodeAddShader')
 L(trans.outputs[0],both.inputs[0]);L(add.outputs[0],both.inputs[1]);L(both.outputs[0],out.inputs[0])
 m.cycles.emission_sampling='NONE'
 r=random.Random(224)
 for j in range(3):
  q=Batch('白汽',m,XYZ,None,col);c=V((-.014+j*.019,r.uniform(-.004,.014),.052))
  def drift(u,t,k):
   x=2*u-1
   w=(.003+.011*t+.004*sin(8.1*t+j))*(1.+.8*t)
   v=11.*t+1.76*k+1.29*j
   p=c+V((-.062*t*t+t*.013*sin(v)-.014*sin(t*7.1+j+k),.031*sin(v*.66)*t,.153*t))
   return p+V((cos(v*.171)*x*w,.005*x*sin(v*.262),x*.0062*t))
  def patch(u,t):
   p=drift(u,t,0.)
   k0=g((u-.5)*3.7)*sm(0.,.29,t)*sm(1.,.56,t)
   return p,None,V(hexv(0xffe5c1))*(.037*k0),{'卷起':drift(u,t,1.),'飘散':drift(u,t,-1.)}
  q.grid(patch,13,53)
  o=vis(q.done())
  for k,key in enumerate(list(o.data.shape_keys.key_blocks)[1:]):
   for f,t,u,e in every_frame(N):
    key.value=.46+.434*sin(2.51*t+k*2.68+j*1.21);kf(key,'value',f)
def shoot(i):
 S,N,col,c=shotsetup(i)
 S.cycles.transparent_max_bounces=13
 env(0x87bbd2,.21)
 S.view_settings.exposure=-.225
 study=coll('茶坊 · 桌面')
 table=worktable(study,(0.,.0,-.821),1.62,1.23,.82,cloth=False)
 porcelain(study);fill(study,N);smoke(study,N)
 cloth=Batch('茶席',silk(mat('靛蓝绢',0x123942,.616,.23,velvet=.035),1,411,.37,.00031),XYZ,None,study)
 panel(cloth,(.0,.0,.0),(.447,1.22,.00113),None,.47)
 finish(cloth,True)
 edge=Batch('茶席 · 平金',mat('茶席包边',0xbd8a42,.39,.31,metal=.55),XYZ,None,study)
 for s in [-1,1]:
  for x in [.213,.217,.219]:
   panel(edge,turn_z(.47,x*s,0.)+Z*.00077,(.000619,1.22,.00046),None,.47)
 finish(edge,True)
 for j in range(11):
  q=Batch('几瓣海棠',paint('茶桌落英',.537,.24,velvet=.072),XYZ,None,study);petalform(q,j%3,.014+.004*cos(4*j))
  o=q.done();o.location=V((.134*cos(j*2.4),.112*sin(j*2.4),.00143));o.rotation_euler.z=3.47*j
 field=Flora(study,quality=.347)
 field.arrange((-.296,.248,.0),.144,.103,(0,3,3),34,.68)
 lightcage(study,(.237,.637,.234),.086,1,.237,None,N,35,power=3.8,fine=False)
 lightcage(study,(-.073,.714,.194),.059,0,.219,None,N,441,power=2.66,fine=False)
 lightcage(study,(-.34,.885,.348),.142,0,.36,None,N,287,power=4.61,fine=False)
 q=Batch('窗外 · 水色',mat('深水',0x13303a,.743,.217),XYZ,None,study)
 panel(q,(0.,1.4,.4),(4.,.04,3.));finish(q,True)
 area(col,'蓝窗',(-.367,-.367,.41),(0.,0.,.041),.282,2.71,0xc5e8ff)
 area(col,'茶色',(.189,.227,.219),(0.,.0,.061),.109,3.28,0xff8b29,.153)
 area(col,'侧后方的日光',(-.19,.194,.175),(0,0,.074),.088,1.61,0xffd17b,.175)
 area(col,'亮线',(.143,-.071,.127),(.0,.0,.044),.012,.192,0xffcc8e,.169)
 area(col,'窗色',(-.868,.746,.7),(0.,.998,.461),.37,21.3,0x7dcaff)
 drifting(col,N,371,((-.32,.014,.041),(.36,.636,.341)),51,(.012,.0,.026),0xffc56c,.016,.0011,7.)
 for f,t,u,e in every_frame(N):
  axis=-.443+.823*e
  d=.486-.157*e;cam=V((sin(axis)*d,-cos(axis)*d,.143+.215*e))
  target=V((-.007+.014*e,.0,.074-.031*e));focus=V((.017,.0,.112)).lerp(V((0.,0.,.051)),sm(.01,.643,u))
  setcam(c,cam,target,65.+9.1*e,focus,7.74+.933*e,-4.31+4.88*e);camkey(c,f)
 record(S,i)
if __name__=='__main__':anyshot(shoot)
