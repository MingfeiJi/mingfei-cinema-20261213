from pathlib import Path
def edit(name,changes):
 f=Path(name+'.py');s=f.read_text()
 for a,b in changes:
  assert a in s,a
  s=s.replace(a,b)
 f.write_text(s)
edit('countenance',[
 ("(0,*[0])","(0,0)"),
 ("(68,4,34,20,2),(83,64,102,17,-72)","(84,4,34,20,2),(98,61,102,17,-72)"),
 ("y=mix(68.,266.,r)","y=mix(84.,266.,r)"),
 ("(206,145,201,15,-166),(240,145,206,17,-174)","(206,145,194,15,-166),(240,145,201,17,-174)"),
 ("(319,136,191,18,-175)","(319,136,190,18,-175)"),
 ("(414,118,198,20,-122)","(414,118,200,20,-122)"),
 ("(475,91,196,55,34),(492,74,194.5,76,65),(506,57,194.7,109,94)","(475,93,195,55,34),(492,76,196,76,65),(506,58.5,196.2,109,94)"),
 ("(517,39,190.7,133,132),(524,23,184,151,145),(528,5,176,168,164),(529,.2,170,170,170)","(517,41,191,129,121),(524,25,182,149,134),(528,9,169,157,144),(529,.2,158,158,157)"),
 ("base+=center*(5.33*g((q+8)/6.7)+7*g((q-8.4)/7.4)-2.22*g(q/1.6))","base+=center*(4.3*g((q+8)/8.8)+5.7*g((q-8.4)/8.2)-1.74*g(q/2.3))"),
 ("12.7+2.8*(i==3))*g(t/17,(y-333)/56)+18.2*g(t/13.4,(y-368)/36)","11.0+2.8*(i==3))*g(t/17,(y-333)/55)+15.3*g(t/14.3,(y-373)/33)"),
 ("tip=30.0*g(t/17.2,(y-394)/14)+11*g(t/7.1,(y-405)/7.9)","tip=24.9*g(t/17.7,(y-391)/19.6)+5.8*g(t/8.8,(y-404)/9.4)"),
 ("alae=14.6*g((t-22.6)/10.3,(y-397)/11.9)-3.4*g((t-33.4)/3.6,(y-400)/8.5)","alae=12.2*g((t-22.6)/11.1,(y-397)/12.3)-2.1*g((t-33.4)/4.,(y-400)/8.5)"),
 ("nostril=-6.0*g","nostril=-4.6*g"),
 ("  return (fx/self.W,1.-v/self.H,sd/self.W,1.-v/self.H,weight)", """  if y>393 and d<53:
   sd+=(39.-min(39.,d))*self.sz*sm(392,416,y)*sm(53,22,d)
  if y<157:
   v=self.yScale(mix(y,144.-.072*y,sm(156,118,y)))[0]
   fx=mix(fx,self.X+82.+.23*x,sm(156,118,y))
  return (fx/self.W,1.-v/self.H,sd/self.W,1.-v/self.H,weight)"""),
 ("inner,outer=(31.,94.) if self.index!=2 else (30.,92.)","inner,outer=(31.,92.) if self.index!=2 else (30.,91.)"),
 ("[328.5,293+36,236+89,728-402]","[328.2,328,326,326]"),
 ("[317.5,281+36,232+87,720-400]","[317.8,317,319,320]"),
 ("h=[12.4,12.5,10.5,10.8]","h=[13.65,13.45,11.36,11.21]"),
 ("s**.826*(1.+.11*cos(t*pi))","s**.825*(1.+.054*cos(t*pi))"),
 ("[6.2,6.4,5.9,5.9][self.index]*s**.92*(.77+.46*t)","[5.65,6.1,5.87,5.95][self.index]*s**.79*(.68+.62*t)"),
 ("182.45-.334*(a-59.)-.0129*(a-59.)**2-.0138*(y-319.)**2","181.61-.313*(a-59.)-.0142*(a-59.)**2-.0145*(y-319.)**2"),
 ("ny=y+blink*(z-(t if upper else b))*sm(30 if upper else 22,0,dist)","ny=y+blink*(z-(t if upper else b))*sm(33 if upper else 22,0,dist)"),
 ("(2.1 if upper else 1.5)+1.83*g((dist-2.8)/3.8)","(2.55 if upper else 1.95)+1.27*g((dist-2.8)/3.9)"),
 ("  return d,ny","""  # 睑板闭合时贴着角膜前缘滑动
  if 26<a<99:
   p=self.eyeD(a,ny)+1.85
   d+=max(0,p-d)*sm(25,6,dist)*sm(26,34,a)*sm(98,88,a)
  return d,ny"""),
 ("eye_lo,eye_hi=(31.,94.) if self.index!=2 else (30.,92.)","eye_lo,eye_hi=(31.,92.) if self.index!=2 else (30.,91.)"),
 ("gain=1.22,bump=.000098","gain=1.16,bump=.000117"),
 ("    uv=self.tex(x,D,y)", """    # 睑缘用皮肤的颜色，转到斜侧面也不会出现纹理里重复的虹膜。
    YY=y
    if region in 'bc' and 23.<a<102.:
     YY=y+(-2.75 if upper else 1.8)*sm(24,35,a)*sm(101,87,a)*sm(13,0,abs(y-(up if upper else low)))
    uv=self.tex(x,D,YY)"""),
 ("rough=.285,spec=.31,dye=True,coat=.23","rough=.245,spec=.24,dye=True,coat=.185"),
 ("rough=.28,spec=.18,dye=True,coat=.16","rough=.201,spec=.44,dye=True,coat=.32"),
 ("  for s in [-1,1]:","""  glint=self.batch('角膜 · 眼神光',mat('朝露 · 角膜高光',rough=.14,spec=.55,dye=True,unlit=.86))
  for s in [-1,1]:"""),
 ("a=mix(29,96,u);y=mix(301,339,t);d=self.eyeD(a,y)","""a=mix(29,94,u);top,bt,_=self.socket(a);y=mix(top-1.8,bt+2.,t);d=self.eyeD(a,y)
    d-=4.*(sm(.9,1.,t)+sm(.1,0.,t))"""),
 ("val=g((a-60)/27,(y-323)/16)","val=g((a-60)/27,(y-323)/16)*sm(.05,.58,t)*(1.-sm(.81,1.,t)*.48)"),
 ("c=V(hexv(0xaa7162)).lerp(V(hexv(0xebdaca)),val*.9)","c=V(hexv(0x846057)).lerp(V(hexv(0xc7b5a6)),.9*val+.08)"),
 ("cx=[58.8,58.,57.5,57.][i];cy=[318.25,318.5,318.,318.8][i];rad=[11.8,11.8,11.25,10.7][i]","cx=[58.3,58.4,57.5,57.][i];cy=[317.95,318.18,318.,318.5][i];rad=[12.45,12.5,11.98,11.5][i]"),
 ("z=.55+1.03*(1.-t*t)","z=.283+1.58*(1.-t*t)"),
 ("ring=.68+.36*sin","ring=.69+.255*sin"),
 ("+.23*sin(ang*87-4*t)+.18*cos","+.14*sin(ang*87-4*t)+.15*cos"),
 ("(.56+.4*sin(ang))","(.46+.31*sin(ang))"),
 ("0x814524 if i!=3 else 0x613622","0x542f24 if i!=3 else 0x462d22"),
 ("'垂眸':pt(0,2.63)","'垂眸':pt(0,4.3),'仰望':pt(0,-3.25)"),
 ("   # 睑缘自由边向下掠过眼球，角膜本身不扁缩。","""   # 微弱的角膜双点反光，主反光另由真实光源形成
   for dx,dy,w,h,b in [(-2.1,-3.45,1.32,1.05,0xd0d8e3),(-4.2,-3.29,.37,.65,0xaaa5a5),(4.26,2.22,.56,.37,0x9a7446)]:
    def catch(u,t):
     offx=dx+w*t*cos(u*TAU);offy=dy+h*t*sin(u*TAU)-.13*offx
     def pt(x,y):
      a=cx*s+offx+x;v=cy+offy+y
      return a,self.eyeD(abs(a),v)+2.127-1.58*(offx**2+offy**2)/rad**2,v
     return pt(0,0),None,V(hexv(b))*(1.-.67*t*t),{'看向左侧':pt(-3.7,.18),'看向右侧':pt(3.7,.18),'垂眸':pt(0,4.3),'仰望':pt(0,-3.25)}
    glint.grid(catch,12,4,True,True)
   # 睑缘自由边向下掠过眼球，角膜本身不扁缩。"""),
 ("a=31.+62.*t","a=(30. if i==2 else 31.)+61.*t"),
 ("(.32 if upper else .51)","(.63 if upper else .525)"),
 ("0x583324 if upper else 0xb37665","0x3e241e if upper else 0xa36a5b"),
 ("r.uniform(.119,.237)","r.uniform(.145,.275)"),
 ("for j in range(99):","for j in range(82):"),
 ("Y=[288,289,284,287][i]-7.7*sin(pi*t)+r.gauss(0,2.3)","Y=[289,288,284,287][i]-8.*sin(pi*t)+r.gauss(0,2.23)"),
 ("lambda t:.248*sin(pi*t)**.55","lambda t:.174*sin(pi*t)**.55"),
 ("q.done();wet.done();lh.done()","q.done();wet.done();lh.done();glint.done()"),
 ("x=138.+.15*d-.133*(y-363)","x=141.+.101*d-.226*(y-363)"),
 ("x-=4*sm(373,415,y)","x-=1*sm(373,415,y)+4.*sm(398,416,y)"),
 ("curve=Curve([(390,82,111,-82),(467,86,120,-73),(507,80,113,-65),(544,79,108,-71),(585,87,113,-84),(634,116,142,-117),(690,192,167,-146),(739,226,180,-169)])","curve=Curve([(381,72,94,-88),(442,91,116,-91),(480,87,126,-76),(507,81,116,-65),(544,79,107,-71),(585,87,113,-84),(634,116,142,-117),(690,192,167,-146),(739,226,180,-169)])"),
 ("y=448+290*t","y=385+352*t"),
 ("532+min(85,(y-448)*.42)","540.+71*sm(410,691,y)"),
])
edit('coiffe',[
 ("(1.73,97,-81,411),(1.87,72,-83,439),(2.08,0,-79,466)","(1.73,91,-73,403),(1.87,62,-68,423),(2.08,0,-54,438)"),
 ("(181,211,194) if i==0 else (181,202,201) if i==1 else (186,203,210) if i==2 else (170,194,194)","(175,210,209) if i==0 else (179,206,211) if i==1 else (185,207,218) if i==2 else (173,197,211)"),
 ("spread=(.156+.12*(i==1))*sin(pi*t)*max(.0,1.-u*1.69)","spread=(.048+.024*(i==1))*sin(pi*t)*max(.0,1.-u*1.69)*sm(0,.081,u)"),
 ("  bump=(ridges+lift)*sin(pi*(t**.67))**.68","  bump=(ridges+lift-5.6*g(u/.023)+4.5*g((u-.094)/.085))*sin(pi*(t**.67))**.68"),
 ("  q.x-=s*spread*rx*sm(.06,0.,u)","  if i!=1 and not u:q.x=0."),
 (" # Затылок"," # 扫掠鬓发和后脑"),
 ("rrw*sin(t*pi)**.7 if False else .24*sin(t*pi)**.66",".208*sin(t*pi)**.66"),
 ("(0,-142,76),(128,91,74),.15","(0,-146,73),(123,79,70),.15"),
 ("return (sin(a)*[92,92,116,73][i]*z,-119+cos(a)*64*z-18*v,69+36*v-10*cos(a)+sin(6*a+v)*1.4)","""rad=[96,92,116,73][i]
  return (sin(a)*rad*z,-102+cos(a)*(75.+v*10.)*z-26*v,41+42*v+3.*cos(a)+sin(6*a+v)*1.4+18.*sin(a)**2)"""),
])
edit('atelier',[("hair(person)","""hair(person)
for ob in bpy.data.objects:
 if ob.type=='MESH' and ob.data.shape_keys:
  for label,env in [('含笑','SMILE'),('眨眼','BLINK'),('呼吸','SIGH'),('垂眸','LOWER'),('看向左侧','LEFT'),('看向右侧','RIGHT'),('仰望','UP')]:
   k=ob.data.shape_keys.key_blocks.get(label)
   if k:k.value=float(os.getenv(env,'0.'))
if os.getenv("CLAY"):
 clay=mat('石膏',0xddd4c6,.62,.24)
 for ob in bpy.data.objects:
  if ob.type=='MESH':ob.data.materials[0]=clay"""),
 ("sc.use_adaptive_sampling=True","sc.use_adaptive_sampling=True;scene.render.use_persistent_data=True"),
 ("  scene.world","  scene.world") ] if False else [
 ("hair(person)", """hair(person)
for ob in bpy.data.objects:
 if ob.type=='MESH' and ob.data.shape_keys:
  for label,env in [('含笑','SMILE'),('眨眼','BLINK'),('呼吸','SIGH'),('垂眸','LOWER'),('看向左侧','LEFT'),('看向右侧','RIGHT'),('仰望','UP')]:
   k=ob.data.shape_keys.key_blocks.get(label)
   if k:k.value=float(os.getenv(env,'0.'))
if os.getenv("CLAY"):
 clay=mat('石膏',0xddd4c6,.62,.24)
 for ob in bpy.data.objects:
  if ob.type=='MESH':ob.data.materials[0]=clay"""),
 ("sc.use_adaptive_sampling=True","sc.use_adaptive_sampling=True;scene.render.use_persistent_data=True")])
