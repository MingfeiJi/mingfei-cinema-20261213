"""《汴河花娘》独立竖幅定妆长镜头。材质交界由三维坐标和动画控制，岩彩随曲面显现。"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stage import *
from random import Random
def colorstrip(material,axis,face=False):
 t=material.node_tree;n=t.nodes;L=t.links.new
 out=next(a for a in n if a.type=='OUTPUT_MATERIAL')
 target=out.inputs['Surface'];original=target.links[0].from_socket
 ox,oy=out.location;out.location=(ox+1530,oy)
 def make(k,x,y,label=''):
  a=n.new('ShaderNode'+k);a.location=(ox+x,oy+y);a.label=label;return a
 def m(typ,a,b,x,y):
  q=make('Math',x,y);q.operation=typ
  for j,k in enumerate((a,b)):
   if isinstance(k,(int,float)):q.inputs[j].default_value=k
   else:L(k,q.inputs[j])
  return q.outputs[0]
 xyz=make('TexCoord',-421,-1060,'上色平面');xyz.object=axis
 dot=make('VectorMath',-203,-1080);dot.operation='DOT_PRODUCT'
 L(xyz.outputs['Object'],dot.inputs[0]);dot.inputs[1].default_value=(1.,.199,-.39)
 fuzz=make('TexNoise',-174,-1472,'金砂');fuzz.inputs['Scale'].default_value=116.;fuzz.inputs['Detail'].default_value=3.
 L(xyz.outputs['Object'],fuzz.inputs['Vector'])
 pick=m('MULTIPLY',fuzz.outputs[0],.012,38,-1390)
 w=m('ADD',dot.outputs['Value'],pick,224,-1144)
 def ramp(low,high,y,inv=False):
  k=make('MapRange',490,y);k.clamp=True;k.interpolation_type='SMOOTHSTEP'
  k.inputs[1].default_value=low;k.inputs[2].default_value=high
  if inv:k.inputs[3].default_value=1.;k.inputs[4].default_value=0.
  L(w,k.inputs[0]);return k.outputs[0]
 h=ramp(-.00073,.00071,-567)
 rim=m('MULTIPLY',ramp(-.0024,-.00018,-1090),ramp(.00012,.00121,-1478,1),719,-1110)
 clay=make('BsdfPrincipled',475,691,'素胎')
 clay.inputs['Base Color'].default_value=(*hexv(0xbdb7ad),1)
 clay.inputs['Roughness'].default_value=.612;clay.inputs['Specular IOR Level'].default_value=.26
 if face:
  wire=make('Wireframe',-195,-610);wire.use_pixel_size=False;wire.inputs['Size'].default_value=.000055
  network=m('MULTIPLY',wire.outputs[0],ramp(.012,.056,-208,1),269,-238)
  tone=make('MixRGB',237,232,'面部细网')
  L(network,tone.inputs[0]);tone.inputs[1].default_value=(*hexv(0xbdb7ad),1);tone.inputs[2].default_value=(*hexv(0x6e583b),1)
  L(tone.outputs[0],clay.inputs['Base Color'])
 dust=make('Emission',883,-502,'描金')
 dust.inputs[0].default_value=(*hexv(0xffc56b),1.);dust.inputs[1].default_value=4.21
 b=make('MixShader',932,196,'上色')
 L(h,b.inputs[0]);L(original,b.inputs[1]);L(clay.outputs[0],b.inputs[2])
 c=make('MixShader',1217,35,'金线')
 L(rim,c.inputs[0]);L(b.outputs[0],c.inputs[1]);L(dust.outputs[0],c.inputs[2]);L(c.outputs[0],target)
def build():
 s=setup('花过虹桥 · 金线开妆',17,(1080,1920))
 s.frame_start=1;s.frame_end=144;s.cycles.samples=18
 s.render.image_settings.compression=56
 s.render.use_persistent_data=False
 s['逐格渲染']='描金与转眼叠加时，每帧重新同步材质和几何数据，避免个别显卡上的瞳色缓存。'
 s.cycles.adaptive_min_samples=6
 p=actor(0,True,fine=True,sing=True)
 col=coll('照相馆 · 侧照')
 axis=empty('平移控制 · 描金分界',None,col,(0.,-.013,1.48))
 used=set()
 for ob in list(bpy.data.objects):
  if ob.type=='MESH' and ob.data.materials:
   for material in ob.data.materials:
    if not material or material in used:continue
    colorstrip(material,axis,'面部连续' in ob.name)
    used.add(material)
 env(0xacc8de,.332)
 # 从浅瓷到朱砂，光向保持不动。
 center=(0.,0.,1.48)
 area(col,'北窗',(-.51,-1.02,2.12),center,.9,35.78,0xffe4c9,1.4)
 area(col,'丝绢反光',(.78,-.83,1.491),center,.91,6.54,0xffeed5)
 area(col,'衣领反光',(-.17,-.467,1.007),center,.414,1.02,0x9ebeee)
 area(col,'金边',(.44,.49,1.904),center,.316,31.26,0xffac65,.81)
 area(col,'青瓷边',(-.58,.39,1.721),center,.417,14.167,0x89d9ff,.62)
 area(col,'瞳光',(-.268,-.66,1.611),center,.074,.462,0xffffff)
 # 不受前景灯影响的有色弧面，失焦的小灯在前后错开。
 bg=Batch('青金底',mat('青金色纸',rough=1.,spec=.0,dye=True,unlit=1.),XYZ,None,col)
 def paper(u,v):
  x=(u-.5)*2.5;z=1.44+(v-.5)*2.5
  c=V(hexv(0x06121a)).lerp(V(hexv(0x215161)),.85*g((x+.063)/.62,(z-1.51)/.487))
  c=c.lerp(V(hexv(0x725832)),.51*g((x-.391)/.29,(z-1.663)/.36))
  return (x,.842,z),None,c
 bg.grid(paper,82,91);bg.done()
 cam=camera(col,'135 mm · 侧照回望');s.camera=cam
 cam.data.dof.use_dof=True;cam.data.dof.aperture_blades=9
 cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36.
 cam.data.lens=125.
 cam.data.dof.aperture_fstop=10.6
 # 画幅增大时眼睛始终落在视线上端。先看到侧面鼻梁，再看到双眼。
 for f in range(1,145):
  t=(f-1.)/143.
  d=sm(.041,.956,t);hand=sm(.112,.932,t)
  p.root.rotation_euler.z=radians(91.-111.*d-6.8*t)
  kf(p.root,'rotation_euler',f)
  blink=sm(.631,.657,t)*(1.-sm(.662,.705,t))
  turn=sm(.598,.96,t)
  yaw=4.9*sm(.537,.842,t)+5.12*turn
  gaze=.211*turn-.094*sm(.42,.62,t)*(1.-turn)
  pose(p,t*6.,(yaw,1.3-4.7*blink+1.9*turn,-2.9*turn),(gaze,-.133*(1.-turn)),blink,.101+.49*turn,.04+.21*turn,.001+.033*turn,
    0,-1.6*hand,.0,(.044,.64+.28*hand,.047),(.446,.075,.0),.013,.052,.11*sin(t*6.3),f)
  axis.location.x=-.223+.462*sm(.061,.933,t);kf(axis,'location',f)
  span=.245+.122*hand
  cam.location=(.017*(1.-turn)-.018*turn,-(span*125./36.+.069),1.537-.058*hand)
  target=(.009-.014*turn,.0,1.485-.055*hand)
  at(cam,target,1.751*(1.-hand))
  cam.data.dof.focus_distance=(cam.location-V(target)).length-(.062+.025*sm(.17,.51,t))
  for k in ('location','rotation_euler'):kf(cam,k,f)
  kf(cam.data.dof,'focus_distance',f)
 for f,title in [(1,'侧面 · 素胎'),(54,'金线显网'),(77,'上色'),(95,'垂眸'),(123,'回望')]:s.timeline_markers.new(title,frame=f)
 s['摄影说明']='金线是材质在三维空间里的交界。移动「平移控制 · 描金分界」可改变上色位置。'
 s.render.filepath='//定妆/开妆-'
 if os.getenv('PUBLISH'):publish(H/'Blender'/'花娘-金线开妆.blend',s)
 inspect(s,'开妆-',[1,53,67,77,91,144])
if __name__=='__main__':build()

