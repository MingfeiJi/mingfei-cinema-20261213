"""手和花。手腕、五根手指、甲床与掌心，花枝落在掌心食指与拇指相交处。"""
from sleeves import *
def hands(a,flowers=True):
 g=a.g;p=a.p;i=p.index;sign=a.sign
 col=coll(p.name+' | '+a.tag+'手与花枝')
 ctl=empty(p.name+' | '+a.tag+'腕',p.rig,col)
 ctl.rotation_mode='QUATERNION';a.wrist=ctl
 ctl.scale.x=-1 if sign>0 else 1.
 detail=p.fine
 def local(x,d,y):return (x*g.s,d*g.s,y*g.s)
 def part(label,m,par=ctl):return Batch(p.name+' · '+label+' · '+a.tag,m,local,par,col)
 palm=part('掌与腕',g.skin);nails=part('甲床',mat(p.name+' · 甲',rough=.328,spec=.266,dye=True,coat=.157,skin=True))
 bone=part('指节',g.skin)
 hands_on=sign<0 and flowers
 main=V(hexv([0xcd9477,0xd6a083,0xc38969,0xa0684a][i]));flushed=V(hexv([0xc77a63,0xd4886f,0xb97356,0x925035][i]))
 widths=Curve([(-16.,5.8,5.8,0.,-1.),(-9.,11.7,10.6,0.,-1.),(-4.,12.5,10.3,0.,0.),(2.,13.7,10.33,0.,0.),(11.,15.1,10.86,-.66,.05),(18.,18.4,11.2,-1.64,-.02),(26.,20.65,10.31,-1.77,-.53),(34.,20.44,9.04,-1.15,-.58),(41.,20.39,8.46,-.49,-.19),(46.,19.4,7.24,-.69,.11),(49.,16.89,6.67,-2.41,.17),(52.,12.7,5.03,-4.26,.41),(54.,7.41,3.12,-5.58,.49),(55.2,.23,.12,-6.93,.82)])
 def pad(t,u):
  an=t*TAU;v0=mix(-15.,55.2,u)
  w,h,c,top=widths(v0)
  xx=sin(an)*w+c;l=cos(an);d=h*l*(1.+.38*sin(an)**2)+top
  if l<0.:
   d-=sm(16,41,v0)*sum(.64*exp(-((xx-v0*.005*(j-2)-x)/2.36)**2-((v0-43.)/7.1)**2) for j,x in enumerate([-14,-4.3,5.2,14.2]))
   d+=1.1*exp(-((v0-4.)/3.)**2-(xx/6.9)**2)
  else:
   d+=2.06*exp(-((v0-23.)/9.)**2-((xx+9.)/8.)**2)
   d-=1.4*exp(-((v0-31.)/8.3)**2-((xx-1.6)/8.)**2)
  k=sm(20.,53.,v0)
  col=main.lerp(flushed,.29*k+.12*sm(-.81,.23,l))*(1.-.13*sm(2.,-7.,v0))
  return (xx,d,v0),None,col
 palm.grid(pad,58 if detail else 38,49 if detail else 21,True,False)
 palm.done(1 if detail else 0)
 def finger(num):
  # 各指有独立的骨节长短、弯曲和触物点
  if num==4:
   openp=[(-7.9,1,12,5.87),(-14.4,3.,20.,7.98),(-21,6.,27,7.),(-25.5,10,34,6.),(-30.,13.,43.,5.5),(-33.,15.4,49.,4.86),(-34.,15.6,51.,3.62),(-34.5,15.7,52.1,.2)]
   shut=[(-7.9,1,12,5.87),(-14,4.3,20,7.94),(-19.5,10.1,27,7.31),(-21.,15.,35,6.48),(-19.,20.5,45.5,5.78),(-14.,23.1,54.6,5.07),(-12.4,23.6,56.8,4.07),(-11.3,24.,58.,.13)]
   knots=[0,.172,.313,.494,.708,.884,.955,1.]
  else:
   x=[-14.1,-4.43,5.26,14.32][num];v=[49.2,51.5,48.7,44.2][num];width=[5.23,5.27,4.82,4.23][num]
   l=[39.8,44.3,41.,32.9][num];f=[1.,1.08,1.07,1.24][num];spread=[-2.4,-.96,1.94,3.57][num]
   knots=[0,.115,.21,.361,.466,.592,.702,.788,.899,.951,.989,1.]
   openp=[];shut=[]
   # 指节曲线，远节抵住花茎，避免四指平排成拳
   d1=[0.,.22,-.4,.41,1.43,2.81,4.35,6.08,8.92,10.5,11.5,11.76]
   v1=[-8,-3,2,.284*l,.431*l,.574*l,.684*l,.779*l,.881*l,.931*l,.955*l,.961*l]
   d2=[0,.21,-.32,.32,3.76,8.04,14.4,18.14,21.57,22.26,22.57,22.61]
   v2=[-8,-2,3,.251*l,.387*l,.462*l,.456*l,.397*l,.307*l,.237*l,.197*l,.18*l]
   rr=[1.15,1.078,1.,.92,.961,.843,.858,.8,.774,.643,.337,.04]
   for j,t in enumerate(knots):
    openp.append((x+spread*t,d1[j]*f-.82,v+v1[j],width*rr[j]))
    shut.append((x+(spread-.77)*t*(1.-.81*t)+.95*sin(t*pi)*sin(num*2.),d2[j]*(.93+.04*num)-.82,v+v2[j]+(2.3-num)*sin(t*pi)*1.32,width*rr[j]))
  curves=[Curve([(t,*v) for t,v in zip(knots,poses)]) for poses in (openp,shut)]
  def sk(variant,t):
   c=curves[variant];pos=V(c(t)[:3])
   z=(V(c(t+.001161)[:3])-V(c(t-.001161)[:3])).normalized()
   sx=V((1,0,0)) if num!=4 else V((0.,1.,0.))
   x=(sx-z*z.dot(sx)).normalized()
   y=z.cross(x).normalized()
   if num==4:
    x,y=x*cos(-2.31)+y*sin(-2.31),y*cos(-2.31)-x*sin(-2.31)
   return pos,x,y,c(t)[3]
  def point(v,u,t,extra=.0):
   center,x,y,r=sk(v,t);aa=u*TAU
   fold=exp(-((t-.461)/.019)**2)+exp(-((t-.721)/.021)**2)
   if num==4:fold=exp(-((t-.694)/.016)**2)
   r+=extra-.29*fold*sm(.05,1.,cos(aa))
   r+=(.46*exp(-((t-.453)/.076)**2)+.267*exp(-((t-.727)/.057)**2))*(1.-sm(-.92,.0,cos(aa)))
   r-=.17*(exp(-((t-.453)/.014)**2)+exp(-((t-.742)/.016)**2))*sm(-.1,-.9,cos(aa))
   return center+x*r*sin(aa)+y*((.981+.067*sin(aa)**2)*r*cos(aa))
  def geo(u,t):
   one=point(0,u,t);two=point(1,u,t)
   z=.69*exp(-((t-.93)/.131)**2)+.534*exp(-((t-.453)/.082)**2)+.42*exp(-((t-.73)/.084)**2)
   col=main.lerp(flushed,z)*(.959+.04*sm(.132,.64,t))
   return one,None,col,{'握花':two}
  bone.grid(geo,23 if detail else 14,49 if detail else 26,True,False)
  def base(u,t):
   j=point(0,u,.0);loc=V((-7.,.0,13.)) if num==4 else V((j.x*.73,0.,j.z-6.))
   return mix(j,loc,t),None,main,{'握花':mix(point(1,u,.0),loc,t)}
  bone.grid(base,23 if detail else 14,3,True,True)
  def nail(u,t):
   w=(u-.5)*2;v=mix(.755+.036*w*w,.961-.028*w*w,t)
   q=.5+w*.122*(.89+.11*sin(pi*t))
   col=V(hexv(0xce8773 if i!=3 else 0x9a6048)).lerp(V(hexv(0xf9d6c2 if i!=3 else 0xd5987a)),.28+.48*sm(.841,.905,t))
   a=.18+.102*sin(pi*t)*sin(pi*u)
   return point(0,q,v,a),None,col,{'握花':point(1,q,v,a)}
  nails.grid(nail,13 if detail else 7,12 if detail else 6)
 for j in range(5):finger(j)
 a.digits=[]
 for batch in (bone,nails):
  ob=batch.done(1 if detail else 0)
  a.digits.append(ob)
  ob.data.shape_keys.key_blocks['握花'].value=.983 if hands_on else .11
 if hands_on:
  bouquet(a,part,ctl,col)
def bouquet(a,part,ctl,col):
 g=a.g
 pin=empty(a.p.name+' · 花束',ctl,col)
 a.flower=pin
 stem=part('花枝',mat('茎 · 初春',0x3e531d,.51,.28,bump=.00016,scale=740),pin)
 petals=part('手持 · 蔷薇绢瓣',mat('手捧花 · 檎丹',rough=.51,spec=.26,dye=True,velvet=.061,bump=.000066,scale=1060),pin)
 pollen=part('手持 · 花蕊',mat('手捧花 · 细蕊',rough=.46,spec=.31,dye=True),pin)
 leaves=part('手持 · 青叶',mat('手捧花 · 翠',rough=.46,spec=.3,dye=True,bump=.000098,scale=760),pin)
 twine=part('缠花线',mat('朱绳',0x851f1f,.5,.23,velvet=.14),pin)
 for j,(dest,scale,tone) in enumerate([((-88.,6.2,39.),20.8,0),((-71.,11.7,69.),15.4,2),((-101.,22.,64.),12.3,3)]):
  pos=V(dest);t0=V((53.-1.33*j,11.+.91*j,47.+6.*j));t1=V((0.,11.+j*1.39,54.+2.18*j))
  stem.line([t0,t1],.91-.11*j,9,8)
  path=bezier([t1,(-41.,12.+j,60.),(-59.,12.,dest[2]),pos])
  stem.wire(path,lambda t:(1.07-.38*t)*(1.-.113*j),20,8)
  stem.glob(pos,(3.,3.,3.),12,8)
  blossom(petals,pollen,pos,(-.485,-.865 if j<2 else -.679,.17-.24*j),scale,873+j*3,tone,1.45 if a.p.fine else .54)
  for k in [-1,1]:
   start=path(.352+.27*(k>0)+.087*j)
   end=start+V((-25.+j,-9.+3.*j,k*(14.5+6.*j)))
   leaf(leaves,start,end,(-.36,-.9,.55*k),6.96+k*.8,j*4+k,1.13 if a.p.fine else .56)
 twine.wire(lambda t:V((26.+6.*t,12.+3.65*cos(t*TAU*6.),56.+6.61*sin(t*TAU*6.))),.622,108,5)
 twine.line([(28.,9.,54.),(38.,7.,57.),(55.,2.,66.),(64.,8.,58.)],.59,23,5)
 for q in [stem,petals,pollen,leaves,twine]:q.done()
