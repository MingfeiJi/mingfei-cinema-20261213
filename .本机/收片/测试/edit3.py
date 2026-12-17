from pathlib import Path
f=Path('coiffe.py');s=f.read_text().replace('31,1.','31,1.')
s=s.replace('  x=sin(a)*cos(b)*(rad[0]+intensity);','  intensity*=cos(b)**.69\n  x=sin(a)*cos(b)*(rad[0]+intensity);')
s=s.replace(' mass.done();thread.done();edge.done()', ''' # 发绳下被扎拢的发束
 if i!=1:
  mass.glob((0,-92,96),(91,70,63),55,36,col=haircolor(.12))
  for j in range(129 if p.fine else 28):
   u=r.random();v0=rr(.11,.31);v1=rr(.72,1.);a=rr(1.3,6.7);phase=rr(0,6.28)
   thread.wire(lambda t:coil(u+.024*sin(t*6+phase),mix(v0,v1,t),a*sin(t*pi)),lambda t:.236*sin(t*pi)**.55,23,3,haircolor(rr(.145,.569)))
  for s in [-1,1]:
   for j in range(54 if p.fine else 12):
    root=surface(s,rr(.685,.81),.092,1.33);w=r.random()
    a=V((s*(126.+7*w),-58.-15*w,364.+28.*w))
    b=V((s*108.,-39.+rr(-12,12),409.+rr(-2,21)))
    c=V((s*rr(80.,116.),rr(-56,-11),rr(451.,511.)))
    edge.line([root,a,b,c],lambda t:.224*(1.-t*t),21,3,haircolor(rr(.082,.51)))
 mass.done();thread.done();edge.done()''')
s=s.replace('-117+cos(a)*(91.+v*3.)*z-11*v,40+44*v-13.*cos(a)+sin(3*a+v)*1.59+29.*sin(a)**2','-121+cos(a)*(68.+v*1.5)*z+31*v,86+39*v-40.*cos(a)*z+sin(3*a+v)*2.71-10.*sin(a)**2')
s=s.replace('0x822720','0x762625')
f.write_text(s)
f=Path('countenance.py');s=f.read_text().replace('67.+.255*d','70.+.174*d').replace('389.+(y-350.)*.474','388.+(y-350.)*.299')
s=s.replace("S=mat(self.name+' · 颈项',src=self.src,rough=.56,skin=True,gain=1.12)","S=mat(self.name+' · 颈项',rough=.55,skin=True,dye=True,bump=.000086)")
s=s.replace("   return (v,((self.X+clamp(x,-76,76)*self.sx*.82)/self.W,1.-self.yScale(540.+71*sm(410,691,y))[0]/self.H))","""   c=V(hexv([0xcb9377,0xd4a286,0xc88b6d,0xa36a47][self.index]))
   c*=.85+.18*sm(470,616,y)+.064*sin(a*3+y*.004)**2+.021*sin(a*8+4*y*.004)+.077*g((abs(x)-37)/26.,(y-663)/21)-.078*g((abs(x)-123)/49.,(y-639)/20)
   return v,None,c""")
f.write_text(s)
