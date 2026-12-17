"""风、柳、梅、行人所带的动势。"""
from timber import *
def willow(col,base,h=5.,spread=2.44,N=0,seed=61,lite=False,cherry=False,yaw=.0):
 r=random.Random(seed);rr=r.uniform
 tree=empty('垂柳' if not cherry else '海棠树',None,col,base);tree.rotation_euler.z=yaw
 bark=Batch('树皮 · 柳枝',paint('苍苔',.776,.23,bump=.0066,scale=47.),XYZ,tree,col)
 twig=Batch('末梢',paint('枝条',.591,.163),XYZ,tree,col)
 green=Batch('细柳' if not cherry else '春红',paint('叶片 · 透光',.464,.233,shine=.037,emit=.094),XYZ,tree,col)
 main=bezier([(0,0,0),(-.059*h,-.021*h,.4*h),(.121*h,.039*h,.59*h),(-.049*h,.03*h,.953*h)])
 bark.wire(main,lambda t:h*(.017+.035*(1.-t)**3),14,13,V(hexv(0x413325)))
 tones=[0x38452b,0x293722,0x37251a,0x503322,0x493a28,0x533a28]
 gt=[0x284026,0x4b662f,0x838739,0x626d28,0x6c7d3e,0x7d8228,0x335221] if not cherry else [0xce7062,0xed9882,0xfbdac1,0xffdec2,0xf09579,0xd57a63,0x6d4231,0x3f4129,0xfa9982,0xefb498]
 count=12 if lite else 15
 for j in range(count):
  a=2.399*j;v=V((cos(a),sin(a),0))
  s=j/count;t=.34+.551*(s**.854)
  start=main(t);out=spread*rr(.73,1.17)*(1.-.461*s)
  end=start+v*out+Z*h*rr(.186,.324)
  major=bezier([start,start+v*.236*out+Z*h*.197,start+v*.893*out+Z*h*.137,end])
  bark.wire(major,lambda t:h*(.005*(1.-t)+.012*(1.-t)**.57+.0019),11,8,r.choice(tones))
  for m in range(4 if lite else 8):
   s0=rr(.34,.97);node=major(s0)
   b=a+rr(-1.65,1.65)
   vv=V((cos(b),sin(b),0));side=Z.cross(vv)
   p1=node+vv*rr(.21,.45)*spread+Z*h*rr(.011,.149)
   branch=bezier([node,(p1+node)*.5+Z*rr(.162,.271),p1])
   twig.wire(branch,lambda t:h*(.00365-.0026*t),5,5,r.choice(tones))
   for k in range(6 if lite else 7):
    origin=branch(rr(.37,1.))+side*rr(-.19,.19)*spread
    ht=min(origin.z-base[2]*.0-.45,h*(.12 if cherry else rr(.164,.708)))
    d=rr(-.48,.48);yaw0=rr(0.,TAU);tone=V(hexv(r.choice(gt)))
    def sag(t):return origin+vv*(.19*t+.073*sin(pi*t))+side*(d*t+.057*sin(7.134*t+yaw0))+Z*(-ht*t+.08*cos(6*t+yaw0))
    if not cherry:twig.wire(sag,lambda t:.0046-.0034*t,8,4,0x504317)
    for g0 in range(11 if lite else 19 if not cherry else 12):
     a0=rr(.06,1.);attach=sag(a0);ang=2.4*g0+seed
     side0=V((cos(ang),sin(ang),rr(-.461,.37)))
     if not cherry:
      run=side0*rr(.056,.137)-Z*rr(.084,.176)
      width=rr(.014,.033)
     else:
      attach+=V((rr(-.27,.293),rr(-.239,.279),rr(-.259,.224)))
      run=side0*rr(.067,.133)+Z*rr(.0,.096)
      width=rr(.033,.078)
     if lite:width*=1.995;run*=1.705
     c=tone*rr(.61,1.28)
     cen=attach+run*.426;u=Z.cross(side0).normalized()*width
     pt=[attach,cen-u,attach+run,cen+u]
     quad(green,pt,c,[.6,.89,1.34,1.196])
 for q in (bark,twig,green):q.done()
 if N and not lite:
  for obj in list(tree.children):
   if obj.name.startswith('树皮'):continue
   ob=obj.shape_key_add(name='原形')
   for k in [-1,1]:
    key=obj.shape_key_add(name='拂枝' if k>0 else '卷叶',from_mix=False)
    pts=np.array(obj.data.vertices[0].co)
    n=len(key.data);v0=np.empty(n*3,'f');obj.data.vertices.foreach_get('co',v0);xyz=v0.reshape(-1,3)
    x=xyz[:,0];y=xyz[:,1];z=xyz[:,2]
    a=1.4*x+.69*y+.82*z+k*.46;amt=.058+.06*np.sin(z*.821+x*.63)
    xyz[:,0]+=amt*np.sin(a)*k;xyz[:,1]+=.021*np.cos(a*1.2)*k;xyz[:,2]+=.06*np.sin(1.212*a)*k
    key.data.foreach_set('co',xyz.flatten())
    for f in sorted(set([1,N]+list(range(4,N,8)))):
     key.value=.48+.433*sin(2.93*f/24.+k*1.33+seed*.001);kf(key,'value',f)
 return tree
def banner(col,c,w=.57,h=2.1,tone=0x913322,N=0,seed=12,angle=.0,parent=None,em=.066):
 obj=empty('风幡',parent,col,c);obj.rotation_euler.z=angle
 q=Batch('风幡 · 布',silk(paint('风幡纱',.513,.213,velvet=.06,emit=em),2,279),XYZ,obj,col)
 s=V(hexv(tone));gold=V(hexv(0xe5b568))
 def val(u,t,k):
  x=w*(u-.5)+(.092+.091*sin(t*5.9+3.*u+seed+k)+.23*sin(t*4.6+k*.73+seed))*t
  y=(.033*sin(u*TAU*2.2+t*6+k)+.017*cos(u*24.-t*3.61)+.084*sin(k+t*7.1)+.196*cos(t*2.1+k*.74+seed))*t
  z=-t*h+.056*t*t*(1+cos(6.31*u+t*4.9+k))
  return x,y,z
 def surface(u,t):
  c=s*(.89+.082*sin(8*t+4*u)+.041*cos(35*u-3.51*t))
  if min(u,1-u)<.066 or min(t,1.-t)<.037:c=c*.59
  D=sqrt(((u-.5)*.76)**2+((t-.38)*1.57)**2)
  if .076<u<.098 or .906<u<.929 or .176<D<.183 or .213<D<.219 or .079<t<.095 or .932<t<.948:c=gold
  if D<.156 and abs(D-.105*abs(cos(atan2((u-.5)*.76,(t-.38)*1.57)*3.0)))<.016:c=gold
  return val(u,t,0),None,c,{'迎风':val(u,t,1.3),'背风':val(u,t,-1.38)}
 q.grid(surface,64,88)
 m=q.done()
 if N:
  for i,k in enumerate(['迎风','背风']):
   key=m.data.shape_keys.key_blocks[k]
   for f in sorted(set([1,N]+list(range(7,N,5)))):
    key.value=.47+.456*sin(3.76*f/24.+i*pi+seed);kf(key,'value',f)
 return obj
def peeps(col,N,seed=0,num=10,base=(0.,0.,0.),axis=X,normal=Y,maxdist=6.,lean=0,night=False):
 # 远处的市民。衣摆略滞后于肩部，提篮和伞架由手臂带动。
 r=random.Random(66+seed);rr=r.uniform;group=empty('街道 · 人群',None,col,base)
 for j in range(num):
  clothes=[0xb5472c,0x203e48,0x463020,0xd2a276,0x385650,0xb58a56,0x452324,0x492d26,0x586864,0x535461,0xc2713e,0x48443c]
  skin=r.choice([0xa1684e,0xc48c72,0xb17555,0x986048,0xd7a287])
  hair=r.choice([0x1f1212,0x170f10,0x342019])
  sh=r.choice(clothes);dress=r.choice(clothes)
  sign=r.choice([-1,1]);scale=rr(.896,1.062)
  pos=axis*rr(-maxdist,maxdist)+normal*rr(-1.6,1.671)
  char=empty('过客',group,col,pos);char.scale=(scale,)*3;char.rotation_euler.z=atan2(axis.y,axis.x)+sign*pi*.5+rr(-.105,.14)
  q=Batch('衣装 · 远景',paint('远景行人',.678,.231,emit=.042),XYZ,char,col)
  cloth=[(.222,.076),(.223,.093),(.194,.31),(.172,.74),(.143,.94),(.134,.99),(.144,1.056),(.158,1.172),(.178,1.276),(.166,1.33),(.061,1.381)]
  def point(p,i,a,rad,z,d):return V((p.x*(.97+.069*sin(a*13)),p.y*.747+.023*cos(z*4.),z))
  revolve(q,(0,0,0),cloth,lambda i,a:V(hexv(dress if i<5 else sh))*(.82+.146*sin(a*13)),20,twist=point)
  rod(q,(0,0,1.34),(0,0,1.49),.054,skin,9,caps=False)
  q.glob((0,-.009,1.503),(.084,.105,.126),15,12,col=skin)
  q.glob((0,.028,1.562),(.094,.092,.095),13,10,col=hair)
  q.glob((0,.041,1.628),(.061,.057,.082),12,8,col=hair)
  q.glob((0,-.111,1.49),(.015,.014,.027),8,6,col=skin)
  for k in [-1,1]:
   q.glob((k*.037,-.103,1.527),(.013,.006,.006),7,4,col=0x281c15)
   a=V((k*.138,.0,1.296));b=V((k*.211,-.061,1.022));c=V((k*.094,-.187,.93))
   rod(q,a,b,.065,sh,10,.089,caps=False)
   rod(q,b,c,.093,sh,10,.079,caps=False)
   q.glob(a,(.063,.077,.063),11,8,col=sh);q.glob(b,(.086,.098,.124),10,6,col=sh);q.glob(c,(.059,.039,.041),9,7,col=skin)
   q.line([(k*.063,-.041,1.36),(.0,-.143,1.18),(-k*.076,-.098,1.05)],.011,7,4,0xe2cfa7)
  rod(q,(0,0,.918),(0,0,.991),.156,0x58301f,18,caps=False)
  q.done()
  if j%5==0:
   canopy(col,(0.,-.081,1.937),.628,1.111,r.choice([0,1,2,3,4,5]),(-.131,-.31,.0),False,True,char)
  legs=[]
  for s in [-1,1]:
   q=Batch('布鞋',paint('远景行人'),XYZ,char,col);q.glob((s*.075,-.061,.055),(.052,.127,.056),9,6,col=0x261a16)
   rod(q,(s*.075,0,.09),(s*.075,0,.482),.056,0x211e19,8,caps=False)
   legs.append(q.done())
  speed=rr(.69,.978);phase=rr(0.,6.28)
  if N:
   for fr in sorted(set([1,N]+list(range(3,N,3)))):
    t=(fr-1)/24.;k=t*5.16+phase
    pos0=pos+axis*(sign*speed*(t-.5*N/24.))+Z*(.009+.009*sin(2*k))
    go(char,fr,pos0,(.02+lean+.016*sin(k),.033*cos(k),atan2(axis.y,axis.x)+sign*pi*.5+.061*cos(k)))
    for s,ob in zip([-1,1],legs):
     go(ob,fr,(0.,-.182*s*sin(k),.05*max(0.,s*cos(k))))
 return group
