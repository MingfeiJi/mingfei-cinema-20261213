from pathlib import Path
p=Path('silk.py');s=p.read_text()
s=s.replace('class Tailor:', '''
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
class Tailor:''')
s=s.replace("  self.seams=self.batch", """  self.outer=weave(mat(p.name+' · 棉麻本色',rough=.661,spec=.178,dye=True,velvet=.108),.455)
  self.collar=weave(mat(p.name+' · 襟边',self.coats[i],rough=.67,spec=.169,velvet=.071),.486)
  weave(self.trim,.27)
  self.seams=self.batch""")
a=s.index("  shirt=self.batch");b=s.index("  self.lapels()",a)
s=s[:a]+"""  shirt=self.batch('短襦 · 前襟与后片',self.outer)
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
""" + s[b:]
s=s.replace("allcloth=self.batch('交领与后领 · 外襟',self.tulle)","allcloth=self.batch('交领与后领 · 外襟',self.collar)")
s=s.replace("x+=z*(.18+.69*approach)*sin(t*pi*.5)","x+=z*(.35+.48*approach)*sin(t*pi*.5)")
s=s.replace("d=mix(d,h+2.,sm(.916,1.08,t))","d=mix(d,h+2.,sm(.942,1.23,t))")
s=s.replace("d=mix(18.+1.33*v,h+2.67,sm(-1.,12.,v))","d=mix(17.5+1.73*v,h+2.67,sm(-2.,9.,v))")
s=s.replace("return p,((308.+x)/1536.,1.-v/1024.),self.upper()","return p")
s=s.replace('  for lo,hi,layer in [','  for lo,hi,layer in [')
s=s.replace('  self.thread.done();self.seams.done()','''  self.thread.done();self.seams.done()''')
p.write_text(s)
p=Path('countenance.py');s=p.read_text().replace("(634,116,141,-110),(690,192,165,-144),(756,237,160,-158),(805,195,127,-139)","(634,112,137,-105),(690,153,151,-115),(738,169,160,-120),(772,153,163,-132),(805,139,137,-131)")
s=s.replace("   z=self.co(x,d,y);","""   d+=sm(51,122,d)*(5.43*g((y-667.+abs(x)*.15)/8.)*sm(13,54,abs(x)) - 6.01*g(x/21.,(y-660.)/13.)+2.74*g((y-643.)/12.,(abs(x)-72.)/32.))
   z=self.co(x,d,y);""")
s=s.replace('0xcb9377,0xd4a286,0xc88b6d,0xa36a47','0xc28b70,0xbd8c71,0xb88165,0x945c41')
p.write_text(s)
p=Path('coiffe.py');s=p.read_text().replace('(0,-92,96),(91,70,63)','(0,-110,108),(83,51,53)').replace('-121+cos(a)*(68.+v*1.5)*z+31*v,86+39*v-40.*cos(a)*z','-115+cos(a)*(74.+v*1.5)*z+31*v,88+39*v-42.*cos(a)*z');p.write_text(s)
