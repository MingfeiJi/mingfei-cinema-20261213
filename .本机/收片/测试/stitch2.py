from pathlib import Path
p=Path('silk.py');s=p.read_text()
s=s.replace('(236,85,49,-47),(248,94,53,-50),(261,86,58,-51)','(236,83,49,-47),(248,86,53,-50),(261,82,58,-51)')
s=s.replace('  paths={}', '  lining=self.batch("内领里布",self.trim)\n  paths={}')
s=s.replace('   # 折起的两层绲边','''   # 领口内衬。沿脖颈向下兜住领底，防止露出衣内。
   def undercollar(u,t):
    a=sample(t,-2.,.57)
    b=a.copy();b.x*=.71;b.y*=.463;b.z+=17.
    return mix(a,b,u)+V((0,0,1.1*sin(pi*u)))
   lining.grid(undercollar,8,114,False,s>0)
   def returning(u,t):
    a=sample(t,22.97,.59)
    b=a.copy();b.x*=.84;b.y*=.72;b.z+=11.6
    return mix(a,b,u)+V((0,.27*sin(u*pi),.29*sin(u*pi)))
   allcloth.grid(returning,8,104,False,s<0)
   # 折起的两层绲边''')
s=s.replace('allcloth.done();under.done();binding.done();self.knot.done()','allcloth.done();under.done();binding.done();lining.done();self.knot.done()')
s=s.replace("cloth=mat(p.name+' · 百褶裙',rough=.645,spec=.18,velvet=.119,src=2,dye=True,gain=1.36,bump=.000235,scale=1270)","cloth=weave(mat(p.name+' · 百褶裙',rough=.66,spec=.184,velvet=.093,dye=True),.263)")
a=s.index('   xtex=(307.');b=s.index('   def wave(k):',a)
s=s[:a]+"""   # 褶底暗，褶顶能接住光，裙缘织入两重花边
   c=V(hexv(self.skirts[i]))*(.88+.242*sin(phase)+.081*sin(a*13.+u*.6)+.113*cos(a*71.+.24*sin(v*.017)))
   c*=.96+.164*sin(a*91.)+.08*sin(a*137.)+.038*cos(v*.51)
   if v>=930:
    trim=sm(936,940,v)*sm(958,954,v)
    c=mix(c,V(hexv(0x76291b)),trim)
    gy=g((v-939)/.98)+g((v-955)/.96)+g((v-947.-3.*cos(a*43))/.94)
    c=mix(c,V(hexv(0xe3ad71)),clamp(gy))
""" +s[b:]
s=s.replace('return (x,d,y0),(xtex/1536.,1.-ytex/1024.),c,','return (x,d,y0),None,c,')
s=s.replace('q.grid(folds,340 if p.fine else 157,57 if p.fine else 28,True,True);q.done()', '''q.grid(lambda t,u:folds(t,u*.916),348 if p.fine else 156,48 if p.fine else 24,True,True)
  q.grid(lambda t,u:folds(t,.916+.084*u),348 if p.fine else 156,47 if p.fine else 24,True,True);q.done()''')
s=s.replace("  self.skirts=[0x254243,0x324669,0x852e29,0x362d2c]","  self.skirts=[0x233f41,0x2a4066,0x852e29,0x362d2c]")
s=s.replace("return (x,52.+16*sin(t*3.)+33.*t+.88*sin(8*u)+.5*sign","return (x,52.+17*sin(t*3.)+45.*t+.88*sin(8*u)+.52*sign")
s=s.replace('0x9f4430','0x96402e').replace("2.19+.41","2.19+.41")
p.write_text(s)
p=Path('sleeves.py');s=p.read_text().replace('s*78.,0.,232.),(.066,s*82.,1.22,240.),(.169,s*88.,2.+.13*d,263.)','s*72.,0.,234.),(.066,s*79.,1.22,245.),(.169,s*87.,2.+.13*d,266.)')
s=s.replace("(-.37,-.9,-.12)","(-.37,-.9,-.12)")
p.write_text(s)
p=Path('coiffe.py');s=p.read_text().replace('0,-110,108),(83,51,53)','0,-109,92),(81,49,53)').replace('86+39*v','86+39*v')
s=s.replace('-115+cos(a)*(74.+v*1.5)*z+31*v,88+39*v-42.*cos(a)*z','-115+cos(a)*(74.+v*1.5)*z+31*v,84+39*v-46.*cos(a)*z')
p.write_text(s)
p=Path('countenance.py');s=p.read_text().replace("rough=.55,skin=True,dye=True,bump=.000086","rough=.55,skin=True,dye=True,bump=.000113").replace("3.4*g((abs(x)","3.6*g((abs(x)")
p.write_text(s)
