from pathlib import Path
def edit(n,c):
 f=Path(n+'.py');s=f.read_text()
 for a,b in c:
  assert a in s,a
  s=s.replace(a,b)
 f.write_text(s)
edit('countenance',[
 ("  if y>333 and d<53:\n   sd=mix(sd,self.S+(44.+.12*d)*self.sz,sm(334,367,y)*sm(53,26,d))","""  sv=v
  if 279<y<490 and d<65:
   a=sm(270,314,y)*sm(65,32,d)
   sd=mix(sd,self.S+(67.+.255*d)*self.sz,a)
   sv=mix(v,self.yScale(389.+(y-350.)*.474)[0],a)"""),
 ("sd/self.W,1.-v/self.H,weight","sd/self.W,1.-sv/self.H,weight"),
 ("h=[13.65,13.45,11.36,11.21]","h=[12.93,13.01,11.36,11.21]"),
 ("s**.825*(1.+.054*cos(t*pi))","s**.851*(1.+.02*cos(t*pi))+.48*g((t-.127)/.064)"),
 ("s**.79*(.68+.62*t)","s**.795*(.73+.61*t)-.62*g((t-.083)/.056)"),
 ("(2.55 if upper else 1.95)+1.27*g((dist-2.8)/3.9)","(2.53 if upper else 2.12)+1.66*g((dist-2.8)/3.9)"),
 ("+2.6+blink*.84","+2.26+blink*.94"),
 ("  return d,ny","""  d+=sm(24,40,a)*sm(103,83,a)*(.47*g((dist-2.)/2.7)-1.08*g((dist-7.8)/1.71))*(1.-blink*.83) if upper else .28*g((dist-3.33)/1.5)
  return d,ny"""),
 ("2.75 if upper else 1.8","4.24 if upper else 2.65"),
 ("c=V(hexv(0x715249)).lerp(V(hexv(0xad9990)),.9*val+.08)","""c=V(hexv(0x734b3b)).lerp(V(hexv(0xb5a199)),clamp(.775*val+.159))
    # 眼角渐暗和微小毛细血管
    c*=.98-.045*cos(u*37.+t*2)*sin(u*41.-t)-.098*cos(u*7.)*sm(.32,.01,u)
    c=c.lerp(V(hexv(0x8c493e)),.54*sm(.26,.0,u)+.27*sm(.78,.99,u)+.148*g((u-.871-.031*sin(6.*t))/.009)*sm(.2,.68,t))
    c*=.473+.52*sm(.136,.56,t)-.34*sm(.684,.95,t)
    c*=.61+.39*sm(.01,.23,u)*sm(.975,.773,u)"""),
 ("q.grid(globe,54,34,False,s>0)","q.grid(globe,86 if self.fine else 48,32,False,s>0)"),
 ("rough=.201,spec=.44,dye=True,coat=.32","rough=.173,spec=.22,dye=True,coat=.121"),
 ("rough=.245,spec=.24,dye=True,coat=.185","rough=.263,spec=.12,dye=True,coat=.143"),
 ("cx=[60.15,59.85,58.86,58.26][i];cy=[317.95,318.18,318.,318.5]","cx=[59.96,59.58,58.86,58.26][i]+s*.23;cy=[317.57,317.74,318.,318.5]"),
 ("[12.45,12.5,11.98,11.5]","[12.52,12.5,11.98,11.5]"),
 ("v+=V((.003,.002,.002))","""v+=V((.0022,.0017,.0017))
    v*=.46+.58*sm(-.72,.21,sin(ang)*t)
    v+=V((.008,.005,.003))*sm(.73,.91,t)*(1.-sm(.92,.98,t))"""),
 ("(-2.1,-3.45,1.32,1.05,0xb5bdc5),(-4.2,-3.29,.37,.65,0xaaa5a5)","(-1.86,-3.71,1.24,.93,0xbfc7cc),(-4.2,-3.29,.39,.59,0x76737a)"),
 ("   # 睑缘自由边", """   def corner(t,u):
    top=31. if i!=2 else 30.;a=top+6.81*t
    def co(bl):
     up,lo,_=self.socket(a)
     y=mix(up,lo,.15+(.86-.45*t)*u+.29*t)
     by=mix(y,mix(up,lo,.748),bl)
     return s*a,self.eyeD(a,by)+(.59+.88*(1.-t)*sin(u*pi))*(1.-bl),by
    return co(0),None,V(hexv(0x95584b))*(.54+.38*sin(pi*t)*sin(u*pi)),{'眨眼':co(1)}
   wet.grid(corner,18,7,False,s>0)
   # 睑缘自由边"""),
 ("c0=hexv(0x3e241e if upper else 0xa36a5b)","""c0=hexv(0x462820 if upper else 0xa35d49)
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
    wet.grid(tear,60,5,False,(s>0)==upper)"""),
 ("(.63 if upper else .525)","(.72 if upper else .424)"),
 ("    for j in range(48 if upper else 25):","    for j in range(82 if upper else 33):"),
 ("(48 if upper else 25)","(82 if upper else 33)"),
 ("r.uniform(.145,.275)","r.uniform(.141,.263)"),
 ("length=(7.96 if upper else 3.51)","length=(8.21 if upper else 3.51)"),
 ("slant=r.uniform(-.17,.15)+.31*k","slant=r.uniform(-.27,.145)+.49*k"),
 ("dy=(.12*t+(.95*bl-.81)*t*t)","dy=(.057*t+(1.11*bl-.747)*t*t)"),
 ("for j in range(82):","for j in range(142):"),
 ("t=r.random();a=22+86*t;Y=[289,288,284,287][i]-8.*sin(pi*t)+r.gauss(0,2.23)+(3 if i==3 else 0)","t=r.random();a=25+78*t;Y=[291.5,290.,286.,289.][i]-9.2*sin(pi*t)+r.gauss(0,2.82)+(3 if i==3 else 0)"),
 ("y=Y+length*v*(-6.+7.4*t)","y=Y+length*v*(-6.2+8.*t)-.91*sin(pi*v)"),
 ("+.71+.68*sin(pi*v)","+.45+.64*sin(pi*v)"),
 ("lambda t:.174*sin(pi*t)**.55,5,3,0x543529","lambda t:.137*sin(pi*t)**.55,5,3,0x4c332a"),
 ("x=141.+.101*d-.226*(y-363)","x=140.2+.15*d-.157*(y-363)"),
 ("x-=1*sm(373,415,y)+4.*sm(398,416,y)","x-=.51*sm(373,415,y)+2.*sm(396,416,y)+3.*sm(32,10,d)*sm(384,417,y)"),
 ("w=29.*(1.-.25*r*t)","w=30.4*(1.-.25*r*t)"),
 ("(381,72,94,-88),(442,91,116,-91),(480,87,126,-76),(507,81,116,-65),(544,79,107,-71),(585,87,113,-84),(634,116,142,-117),(690,192,167,-146),(739,226,180,-169)","(381,72,94,-88),(442,91,116,-91),(480,87,126,-76),(507,81,116,-65),(544,79,107,-71),(585,87,113,-84),(634,116,141,-110),(690,192,165,-144),(756,237,160,-158),(805,195,127,-139)"),
 ("y=385+352*t","y=385+420*t"),
])
edit('coiffe',[
 ("rough=.435,spec=.26,dye=True","rough=.477,spec=.226,dye=True"),
 ("(0,0,190,193),(.12,22,190,188),(.265,52,177,185)","(0,0,192,193),(.12,22,191,188),(.265,52,179,184)"),
 ("x,d,y=right(u*2.08);x*=s","x,d,y=right(u*2.08);x*=s\n  y+=1.41*sin(131*u+1.46*s)+1.34*sin(71*u-.71*s)"),
 ("spread=(.048+.024*(i==1))*sin(pi*t)*max(.0,1.-u*1.69)*sm(0,.081,u)","spread=(.22+.034*(i==1))*sin(pi*t)*max(.0,1.-u*1.81)*sm(0,.13,u)"),
 ("v.x+=s*spread;v.normalize()","v.x+=s*spread;v.z+=.064*sin(pi*t)*g((u-.33)/.28);v.normalize()"),
 ("  return q\n # 扫掠","""  q[1]+=.9*sm(.24,0.,t)*sin(98*u+.47)
  return q
 # 扫掠"""),
 ("  for j in range(154 if p.fine else 37):","""  if p.fine:
   for j in range(105):
    u=rr(.009,.88);a=rr(1.8,5.7);w=rr(.108,.271);v0=rr(.049,.33);v1=rr(.68,.97);ph=rr(0,6.28)
    thread.wire(lambda t:surface(s,u+.006*sin(6*t+ph),mix(v0,v1,t),a*sin(pi*t)**.64+1.33*sin(6.*t+ph)),lambda t:w*(sin(pi*t)**.26),22,3,haircolor(rr(.13,.65)))
   # 头缝两侧不规则的短碎发
   for j in range(142):
    u=rr(.002,.38);base=surface(s,u,rr(.026,.054),.64);target=surface(s,u*.958+.039,.176,3.3)
    point=base+V((s*rr(-11.,1.),rr(-5,3),rr(0,16)))
    side=V((s*rr(5,17),rr(4,10),rr(-7,4)))
    edge.line([point,base+side*.28,base+side,target],lambda t:.186*sin(pi*t)**.59,13,3,haircolor(rr(.13,.45)))
  for j in range(154 if p.fine else 37):"""),
 ("(0,-146,73),(123,79,70),.15","(0,-141,66),(126,83,66),.15"),
 ("intensity=sin(a*8+b*.35)*2.65+1.87*cos(33*a+2*b)+1.2*cos(a*55+b*3.8)+raiseby","intensity=sin(a*8+b*.35)*2.65+1.87*cos(33*a+2*b)+1.2*cos(a*55+b*3.8)+raiseby+3.1*sin(a*5+b*3.8)"),
 ("  return center+V((x,d*cos(rot)-y*sin(rot),y*cos(rot)+d*sin(rot)))","  return center+V((x,d*cos(rot)-y*sin(rot),y*cos(rot)+d*sin(rot)+10.3*g(x/29.)*(i==0)))"),
 ("[0x842f28,0x1c2b45,0x2f201c,0x243452][i],.68,.19,velvet=.25,bump=.00012,scale=1040","[0x822720,0x1c2b45,0x2f201c,0x243452][i],.69,.17,velvet=.116,bump=.00032,scale=880"),
 ("z=1.+.018*sin(19*v+1.2*sin(4*a))+.013*cos(17*a)*sin(2.8*v)","z=1.+.009*sin(23*v+1.86*sin(2*a))+.007*cos(17*a)*sin(2.8*v)+.007*cos(v*49.+3.*sin(5.*a))+.006*cos(v*11.-3.*sin(2*a))"),
 ("rad=[96,92,116,73][i]","rad=[92,92,116,73][i]"),
 ("-104+cos(a)*(83.+v*3.)*z-18*v,31+38*v-6.*cos(a)+sin(6*a+v)*1.4+18.*sin(a)**2","-117+cos(a)*(91.+v*3.)*z-11*v,40+44*v-13.*cos(a)+sin(3*a+v)*1.59+29.*sin(a)**2"),
 ("bow.grid(ribbon,100,24,True,True);bow.done()","""bow.grid(ribbon,128,38,True,True)
 if i!=1:
  for k in range(9):
   f=.082+.098*k
   bow.wire(lambda t:V(ribbon(t,f+.027*cos(t*TAU+f*8)))+V((1.1*sin(TAU*t),1.2*cos(TAU*t),-.6)),.98 if k in [3,5] else .57,82,6)
 bow.done()""")])
