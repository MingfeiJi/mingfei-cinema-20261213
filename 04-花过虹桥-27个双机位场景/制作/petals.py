"""绢花与耳坠。花瓣、叶脉、花丝、花药各有独立曲面。"""
from loom import *
import random
def basis(normal,ref=(0.,0.,-1.)):
 n=V(normal).normalized()
 b=V(ref).cross(n)
 if b.length<.12:b=V((1,0,0)).cross(n)
 x=b.normalized();y=n.cross(x).normalized()
 return x,y,n
def blossom(cor,anther,center,normal,radius,seed,style=0,quality=1.):
 r=random.Random(seed);rr=r.uniform
 ctr=V(center);x,y,n=basis(normal);g0=rr(0.,6.28)
 tones=[(0x81211d,0xd4563e,0xff9d79),(0xad7a42,0xffdfab,0xfff5d5),(0x84122f,0xc82d48,0xf89d8e),(0x8d3444,0xef9394,0xffdfb7),(0x943904,0xfaa944,0xffda74)][style]
 a0,a1,a2=[V(hexv(cc)) for cc in tones]
 for layer,(num,scale,reach,dz,spread,curve) in enumerate([(6,1.,.01,.04,.57,.28),(5,.79,.034,.075,.54,.535)]+([(5,.555,.059,.07,.52,.676)] if style in [1,2] else [])):
  for i in range(num):
   angle=g0+(i+rr(-.085,.085))*TAU/num+layer*.52
   forward=x*cos(angle)+y*sin(angle);side=y*cos(angle)-x*sin(angle)
   size=scale*rr(.87,1.05);shade=rr(.81,1.12);h=rr(-.1,.09);tilt=rr(-.2,.094);flute=rr(14.,22.)
   def petal(u,t):
    k=2.*u-1.;sw=max(0.,sin(pi*(.021+.974*t**1.44)))**.57
    b=(.014+.78*sw+.145*t)*spread*k
    ll=t*(1.+.022*sin(5*k+angle)+.018*cos(flute*k)*abs(k)**2-.088*k*k-.045*g(k/.2)*t**5)
    z=(curve+h)*ll+(.65-ll*.46)*b*b+(.23+.24*layer)*b*t+tilt*b-.57*ll*ll*(ll-.777)+(.017*cos(15*k+ll*5+angle)+.011*sin(35*k+ll*3))*t*t
    p=ctr+radius*((forward*(ll+reach)+side*(b+.024*sin(ll*5+angle))+n*z)*size+n*dz)
    val=clamp(.9*t+.21*(1.-k*k)+.05*sin(4*k+t))
    c=a0.lerp(a1,sm(.017,.562,val)).lerp(a2,sm(.47,1.12,val)*(.44+.56*sm(.875,.999,t)))
    c*=shade*(.95+.065*sin(43.*k-2.5*t+1.35*sin(7*k))+.045*cos(78.*k+t*5)+.034*cos(152*k)+.168*sm(.938,1.,t)+.073*cos(15*k+.8*t))
    return p,None,c
   cor.grid(petal,max(4,int(21*quality)),max(5,int(15*quality)),False,True)
 if quality>.3:
  for j in range(int(45*min(quality,1.4))):
   aa=j*2.39996+g0;d=.226*sqrt(j/(45*min(1.4,quality)))
   stem=x*(cos(aa)*d)+y*(sin(aa)*d);height=.32-d*d*2.1+rr(-.055,.055)
   p=ctr+radius*(stem+n*height);w=rr(.014,.027)*radius
   if quality>.59:
    anther.line([ctr+n*(radius*.065),ctr+radius*(.66*stem+n*.104),p],lambda u:w*(.26+.18*u),5,4,0xd88921)
   anther.glob(p,(w,w*1.14,w),7 if quality>.72 else 5,5 if quality>.72 else 3,col=r.choice((0xffdf72,0xf9b736,0xffcf54,0xe59f2e)))
 else:
  anther.glob(ctr+n*.26*radius,(radius*.174,)*3,8,6,col=0xf7b138)
def leaf(q,start,end,normal,width,seed,quality=1.):
 a,b=V(start),V(end);n=V(normal).normalized();line=b-a;axis=line.normalized();s=axis.cross(n).normalized()
 h=width
 def blade(u,t):
  k=2.*u-1.;w=(.011+sin(t*pi)**.74*(1.17-.47*t))*(1.-.018*sin(117*t))
  z=(.71+.42*abs(k)**.58-.114*k+.097*sin(t*14.+seed)*k)*w-.12*sin(5.*t)+.34*t**4
  p=a+line*t+s*h*(k*w+.08*sin(t*7))+n*z*h
  tip=V(hexv(0x777538)).lerp(V(hexv(0xa19a4e)),t**2)
  c=V(hexv(0x203527)).lerp(tip,.06+abs(k)*.25+t*.42+.073*cos(34*t-7*abs(k)))
  c+=V(hexv(0x958443))*(.39*g(k/.067)+.15*sm(.95,1.,k)+.063*g(sin(28*t-4*abs(k))/.22))
  return p,None,c
 q.grid(blade,max(6,int(14*quality)),max(7,int(21*quality)))
 if quality>.55:q.wire(lambda t:blade(.5,t)[0]+n*h*.04,lambda t:h*(1.-t*.96)*.029,17,5,0x9d995b)
def gems(p):
 p.col=coll(p.name+' | 簪花与耳坠')
 i=p.index
 if i==3:return
 silk=mat('簪花 · 花萼与叶片',rough=.44,spec=.31,dye=True,velvet=.095,bump=.000048,scale=1240)
 cor=mat('簪花 · 绢',rough=.55,spec=.23,dye=True,velvet=.125,bump=.000053,scale=1920)
 poll=mat('簪花 · 蕊',rough=.42,spec=.3,dye=True)
 petals=p.batch('簪花 · 重瓣',cor);flowers=p.batch('簪花 · 金黄雄蕊',poll);leaves=p.batch('簪花 · 叶',silk)
 quality=1.1 if p.fine else .48
 if i==0:
  blossom(petals,flowers,(-142,117,166),(-.48,.881,-.045),36,49,0,quality)
  blossom(petals,flowers,(-160,111,206),(-.54,.813,.072),31,51,0,quality)
  leaf(leaves,(-133,108,173),(-82,163,147),(-.4,.73,-.36),15,62,quality)
  leaf(leaves,(-149,92,186),(-192,84,253),(-.62,.62,.09),19,48,quality)
  leaf(leaves,(-146,94,159),(-126,78,127),(-.38,.81,-.48),14,92,quality)
 elif i==2:
  blossom(petals,flowers,(153,124,188),(.53,.76,-.32),47,322,1,quality)
  leaf(leaves,(150,109,185),(186,73,133),(.5,.76,-.3),21,99,quality)
  leaf(leaves,(149,119,172),(118,158,128),(.5,.76,-.28),18,21,quality)
  leaf(leaves,(168,94,192),(196,33,231),(.69,.68,-.32),20,20,quality)
 if i!=1:petals.done();flowers.done();leaves.done()
 gold=mat('耳环 · 包金',0xd3a254,.236,.5,metal=.84,coat=.15)
 jade=mat('耳环 · 温玉',[0x9eb583,0xf4ebcb,0x418e84][i],.217,.41,coat=.33,skin=True,bump=.000024)
 bead=mat('耳环 · 米珠',0xf0e3cd,.24,.43,skin=True,coat=.29)
 p.pendants=[]
 for sign in (1,-1):
  tag=('左' if sign>0 else '右')
  c=(sign*133,10.,402.5)
  h=p.batch('金钩 · '+tag,gold)
  h.wire(lambda t:(c[0]+sign*(2.6+5.23*cos(TAU*t)),c[1]+4.83*cos(TAU*t),c[2]+5.+10.2*sin(TAU*t)),1.06,39,7)
  h.glob((sign*137.,12.,403.),(2.62,2.23,2.62),14,11);h.done()
  hinge=(sign*135.6,10.,417.4)
  mount=empty(p.name+' · '+tag+'耳坠',p.head,p.col,p.co(*hinge))
  p.pendants.append(mount)
  def piece(name,m):return Batch(name+' · '+tag,m,lambda x,d,y:(x*p.unit,-d*p.unit,-y*p.unit),mount,p.col)
  g0=piece('坠托',gold);g1=piece('坠玉',jade);g2=piece('圆珠',bead)
  if i==0:
   g0.line([(0,0,-1),(0,0,29)],.647,6,7)
   g0.glob((0,0,3),(1.75,1.75,1.82),11,8)
   g2.glob((0,0,15.),(3.72,3.72,3.82),19,14)
   g0.glob((0,0,22.),(3.27,3.27,2.79),16,11)
   g0.glob((0,0,27.),(2.,2.,2.),16,9)
   def drop(t,s):
    a=t*TAU;r=6.4*sin(pi*s)**.51*(.679+.67*s)
    return (r*sin(a),r*cos(a),27.+s*20.5)
   g1.grid(drop,24,17,True,True)
  elif i==1:
   g0.line([(0,0,-1),(0,0,9)],.68,6,7)
   g1.glob((0,0,12.),(5.4,5.4,6.4),21,18)
  else:
   g0.line([(0,0,-1),(0,0,13)],.72,6,7);g2.glob((0,0,8.6),(2.72,2.72,2.8),16,10)
   g1.wire(lambda t:(7.6*cos(TAU*t),0.,20.8+8.56*sin(TAU*t)),2.01,29,9)
  for batch in (g0,g1,g2):batch.done()
