"""船工的束脚裤、绑腿、外衫与腰绳。茶铺帮工另系一件麻布围腰。"""
from loom import *
def boatsuit(gw):
 from silk import weave
 cloth=weave(mat('船工 · 靛布',rough=.729,spec=.183,velvet=.107,dye=True),.341)
 pants=gw.batch('靛青裤 · 两幅',cloth,False)
 shoes=gw.batch('鞋帮与鞋底',gw.yarn,False)
 seam=gw.batch('鞋面 · 麻线',gw.yarn,False)
 for sign in (-1.,1.):
  z=sign
  rail=Curve([(428,26,25,31,0),(470,31,28,39,0),(510,33,31,42,1),(575,37,36,43,3),(640,44,41,43,8),(684,47,42,40,12),(701,47,40,44,11),(718,48,42,43,10),(753,49,37,41,7),(801,52,35,37,1),(811,52,39,39,0),(819,53,38,40,-1),(827,53,28,34,-2),(836,54,22,28,-3),(846,54,19,26,-4),(904,55,17,21,-6),(976,56,15,18,-8)])
  def leg(u,t):
   a=u*TAU;v=430.+t*545.;x,w,d,h=rail(v)
   b=a*11.7+cos(7*a+.016*v)*1.13+.008*v+.147*z
   s=sm(825.,806.,v)
   m=1.6*sin(8*a+v*.005+z)+1.41*sin(b)+.8*sin(19.*a+sin(v*.041+a*3))
   c=cos(v*.24+z*a*2+.08*17.*sin(2.*a+.17*z))
   wr=(m+c*(g((v-713.)/32)*2.31+g((v-810)/27)*3.1))*s
   off=(3.8*sin(5.*a)+4.7*sin(2.*a+1.)+3.4*sin(a+z*.16))*s
   return (x*z+(w+wr)*sin(a),h+12.*z+(d+wr)*cos(a),v+off),None,V(hexv(0x333a45))*(.91+.041*wr+.11*sin(13*a+.014*v)+.053*cos(22*a+.019*v))*(1.-.41*sm(686,572,v))
  pants.grid(leg,92,166,True,True)
  def wrap(u,t):
   a=u*TAU;v=833.+t*135.;x,w,d,h=rail(v)
   w+=2.7;d+=2.4;k=sin(.369*v+3.7*cos(a+z));pad=.451*sin(.452*v)+.489*k
   return (x*z+(w+pad)*sin(a),h+12*z+(d+pad)*cos(a),v+2.1*cos(a)),None,V(hexv(0x574e43))*(.862+.114*k+.052*cos(a*8.+v*.143))
  pants.grid(wrap,52,70,True,True)
  for slope in (-1,1):
   for j in range(5):
    def band(u,t):
     a=u*TAU;v=836.+j*24.3+10.7*sin(a)*slope+7.2*t
     x,w,d,h=rail(v);stitch=4.4+.51*sin(t*pi)+.55*slope
     return (x*z+(w+stitch)*sin(a),h+12*z+(d+stitch)*cos(a),v),None,V(hexv(0xa58b62))*(.884+.09*sin(a*11.+j*2))
    seam.grid(band,61,6,True,True)
  x=56.*z;d=12.*z-1.
  shoes.glob((x,d+13.,997.),(23.5,64,6.4),42,16,col=0x594331)
  shoes.glob((x,d+13.,988.),(23.,62.5,11.),44,19,col=0x202124)
  shoes.glob((x,d-9.,975.),(20.,36.,22.),33,18,col=0x252525)
  for j in range(6):
   seam.wire(lambda u:(x+(u-.5)*38,d+22.+3.71*j+6.8*u,975.+.77*j+5.2*(2*u-1)**2),1.67,25,8,0x8b6539)
  for j in (-1,1):
   seam.wire(lambda u:(x+17.*j*sin(pi*u)**.48,d-27.+64.*u,966.+18.7*u),1.8,26,9,0x604629)
 pants.done();seam.done();shoes.done()
 drape=gw.batch('短褐 · 交领外衫',cloth,False)
 w0=Curve([(381,52,48),(396,53,50),(421,63,65),(466,79,80),(492,83,82),(531,87,84),(574,91,85),(596,92,88),(625,94,89)])
 def coat(u,t):
  v=384.+228.*t;w,h=w0(v);a=TAU*u-.729+.722*t**1.38
  side=sm(.5,.99,t)*max(0.,1.-min(abs(a-pi/2),abs(a-pi*1.5))/.262)**1.7
  k=sin(.027*v+a*8.)*2.11+sin(a*15.-.015*v)*1.45+1.28*cos(a*22.+.018*v)
  rad=k*(.26+.717*sm(392.,479.,v))
  x=(w+rad)*sin(a);d=(h+rad)*cos(a)
  y=v+sm(.31,.95,t)*(3.*sin(a*11.)-34.*side+5.7*cos(a+1.2))
  blend=sm(.0,.017,u)*sm(1.,.986,u)*sm(613.,604.,v)
  return (x,d,y),None,V(hexv(gw.coats[3]))*(.83+.07*cos(a*18+.011*v)+.056*rad)*(.721+.279*blend)*(.7+.3*sm(395.,465.,v))
 drape.grid(coat,163,93,True,True);drape.done()
 binding=gw.batch('外衫边线',gw.yarn,False)
 for e in [.0,.008,.012]:
  binding.wire(lambda t:V(coat(e,t)[0])+V((-.811,1.25,.0)),.817 if not e else .286,76,6,0x1f313a if not e else 0xc1a775)
 binding.wire(lambda u:coat(u,.994)[0],1.71,169,8,0x23353e)
 for j in [0.,1.]:
  for r in [.0,.5,1.]:
   binding.wire(lambda u:(sin(TAU*u)*(57.+.68*sin(u*13+r)),cos(TAU*u)*(54.+.8*sin(u*13+r)),379.+j*20.+2.1*r+6.2*sin(TAU*u+.83*j)),4.3,108,10,0x3b2f28)
 def belt(u,t):
  a=TAU*u;w=57.6+sin(t*16+a*2)*1.03+1.58*sin(6*a+2*t)
  return (w*sin(a),(w-2.6)*cos(a),374.+33.*t+4.*sin(a+.71*t)),None,V(hexv(0x674533))*(.88+.17*cos(t*14.+a)+.18*sin(t*36.+.6*cos(4*a)))
 binding.grid(belt,98,31,True,True)
 for j in range(3):
  a0=TAU/3.*j
  for strand in (-1,1):
   def cord(t):
    a=TAU*t;b=52.*a+a0;r=62.3+strand*1.951+1.55*cos(b)
    return (r*sin(a),(r-2.)*cos(a),391.+strand*4.+4.*sin(a+.42)+1.62*sin(b))
   binding.wire(cord,2.,521,6,0xb99765)
 binding.glob((-27.,54.,396.),(9.,9.,11.),23,13,col=0x986542)
 for j in (-1,1):
  binding.line([(-27.,54.,397.),(-36.+18*j,79.,425.),(-41.+18*j,88.,464.),(-36.+15*j,89.,503.+17*j)],2.471,63,7,0xb88a57)
  binding.glob((-36.+15*j,89.,503.+17*j),(3.51,3.11,4.61),14,9,col=0x402d23)
 binding.done()
def apron(gw):
 from silk import weave
 cloth=weave(mat('茶娘 · 麻布',rough=.696,spec=.163,velvet=.11,dye=True),.39)
 tab=gw.batch('围腰 · 本色苎麻布',cloth,False)
 hem=gw.batch('围腰 · 织边',gw.yarn,False)
 rails=Curve([(403,55,53),(423,72,69),(451,84,81),(501,93,92),(566,104,100),(652,111,107),(712,119,115),(776,122,120),(824,124,121)])
 def front(u,t):
  v=402.+364.*t;a=(u*2.-1.)*(1.26-.48*sm(0.,1.,t))
  rx,rd=rails(v)
  fold=1.9*sin(14.*a+.77*cos(v*.021))+1.6*cos(21.*a+.009*v)+1.*sin(11.*a)
  d=(rd+6.+fold)*cos(a)
  x=(rx+3.+fold)*sin(a)
  y=v-4.*cos(11.*a+1.31)*t*t-6.*abs(a)**3*t
  c=V(hexv(0xccad84))*(.893+.055*fold+.061*cos(a*28)*sm(400,520,v))
  c=mix(c,V(hexv(0x455a59)),.79*sm(.895,.898,t)*sm(.969,.966,t))
  return (x,d,y),None,c
 tab.grid(front,114,95,False,True);tab.done()
 for t0 in (.891,.909,.961,.987):
  hem.wire(lambda u:front(u,t0)[0],1.361 if t0==.987 else .676,112,7,0x5a5951 if t0 in (.891,.987) else 0xd0a768)
 for u0 in (.0,.006,.994,1.):
  hem.wire(lambda t:front(u0,t)[0],.71,64,6,0x5f5847)
 hem.done()
