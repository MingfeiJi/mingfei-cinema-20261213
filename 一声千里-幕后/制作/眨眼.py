"""《她眨眼的那一瞬》从 03 包花娘的面部网格读出经纬线。动画会在新工程里保留眼神、闭眼和金线的关键帧。
在 macOS 运行 bash 制作/补拍.sh 看样。渲染时可以用 DEVICE=cpu，配合 SAMPLES 控制采样。
"""
import sys,os,time,math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parent.parent
ASSETS=ROOT.parent/'03-花过虹桥-人物建模与音乐制作'
def smooth(t):
 v=max(0.,min(1.,t));return v*v*(3.-2.*v)
def panel(obj):
 mesh=obj.data
 # 每一排从头右侧越过鼻梁，再绕过后脑。眼窝和唇缝处留出实际开口。
 assert len(mesh.vertices)==176*374 and len(mesh.polygons)==65230
 u=mesh.attributes.new('经纬 · 细分前','FLOAT_VECTOR','POINT')
 k=np.arange(len(mesh.vertices));u.data.foreach_set('vector',np.column_stack([k%374,k//374,np.zeros(len(k))]).astype('f').flatten())
 m=mesh.materials[0];tree=m.node_tree;n=tree.nodes;link=tree.links.new
 out=next(b for b in n if b.type=='OUTPUT_MATERIAL')
 target=out.inputs['Surface'];beauty=target.links[0].from_socket
 x0,y0=out.location;out.location=(x0+2570,y0)
 def node(kind,x,y,label=''):
  f=n.new('ShaderNode'+kind);f.location=(x0+x,y0+y);f.label=label;return f
 def op(t,a,b,x,y):
  f=node('Math',x,y);f.operation=t
  for i,v in enumerate([a,b]):
   if isinstance(v,(float,int)):f.inputs[i].default_value=v
   else:link(v,f.inputs[i])
  return f.outputs[0]
 f=node('Attribute',0,970,'面部原始经纬');f.attribute_name=u.name
 xyz=node('SeparateXYZ',224,1050);link(f.outputs['Vector'],xyz.inputs['Vector'])
 def dash(c,t,space,h):
  q=op('MULTIPLY',c,math.pi/space,455,h)
  e=op('SINE',q,0,642,h)
  a=op('ABSOLUTE',e,0,816,h)
  r=node('MapRange',1002,h,'从最亮处向两缘衰减');r.interpolation_type='SMOOTHSTEP';r.clamp=True
  link(a,r.inputs[0]);r.inputs[1].default_value=0.;r.inputs[2].default_value=t;r.inputs[3].default_value=1.;r.inputs[4].default_value=0.
  return r.outputs[0]
 gx=dash(xyz.outputs[0],.176,5.,1152);gy=dash(xyz.outputs[1],.136,4.,823)
 g=op('MAXIMUM',gx,gy,1193,1128)
 spark=op('MULTIPLY',gx,gy,1193,879)
 gold=node('Emission',1540,1020,'金箔');gold.inputs[0].default_value=(1.,.465,.101,1.)
 link(op('ADD',.71,op('MULTIPLY',spark,6.8,1361,777),1544,746),gold.inputs[1])
 clay=node('BsdfPrincipled',1341,450,'青黛素胎')
 clay.inputs['Base Color'].default_value=(.014,.053,.063,1)
 clay.inputs['Roughness'].default_value=.453
 clay.inputs['Specular IOR Level'].default_value=.24
 wire=node('MixShader',1816,1010,'沿网格贴合')
 link(g,wire.inputs[0]);link(clay.outputs[0],wire.inputs[1]);link(gold.outputs[0],wire.inputs[2])
 val=node('Value',500,25,'她睁眼的时候，恢复本色')
 for i,t in [(49,-105),(81,-77),(91,-51),(97,-22),(103,10),(117,111),(127,205),(144,220)]:
  val.outputs[0].default_value=t;val.outputs[0].keyframe_insert('default_value',frame=i)
 d=op('SUBTRACT',xyz.outputs[1],65.,634,292)
 u0=op('SUBTRACT',xyz.outputs[0],100.,643,502)
 diag=op('ADD',d,op('MULTIPLY',u0,.319,850,473),1032,262)
 z=op('SUBTRACT',diag,val.outputs[0],1236,0)
 mask=node('MapRange',1593,-133,'由上向下擦亮')
 mask.interpolation_type='SMOOTHSTEP';mask.clamp=True;link(z,mask.inputs[0])
 mask.inputs[1].default_value=-12.;mask.inputs[2].default_value=8.
 finish=node('MixShader',2251,132,'花娘')
 link(mask.outputs[0],finish.inputs[0]);link(beauty,finish.inputs[1]);link(wire.outputs[0],finish.inputs[2]);link(finish.outputs[0],target)
def carve(o):
 # 加深口腔下方的内壁。口缝处的形状、门齿和外唇不移动。
 if '口腔' not in o.name:return False
 if o.get('颏侧收口'):return True
 mesh=o.data
 assert len(mesh.vertices)==58*12 and not mesh.shape_keys
 assert mesh.vertices[29].co.z>mesh.vertices[667].co.z
 for v in mesh.vertices:
  t=(v.index//58)/11
  k=min(1.,max(0.,(t-.49)/.39))
  v.co.y+=.0061*k*k*(3.-2.*k)
 mesh.update()
 o['颏侧收口']='把唇内面的下段向后收进面壳，保留上排、齿列和口缝。'
 return True

def setup(test):
 bpy.ops.wm.open_mainfile(filepath=str(ASSETS/'Blender/花娘-金线开妆.blend'),load_ui=False,use_scripts=False)
 s=bpy.context.scene;s.name='一声千里 · 眨眼'
 s.frame_start=49;s.frame_end=144;s.frame_set(49)
 axis=bpy.data.objects['平移控制 · 描金分界'];axis.animation_data_clear();axis.location.x=.66
 face=bpy.data.objects['花娘 · 面部连续曲面']
 assert carve(bpy.data.objects['花娘 · 唇内 · 口腔'])
 panel(face)
 irises=[o for o in s.objects if '虹膜与瞳孔' in o.name]
 def center(o):return o.matrix_world@(sum([Vector(p) for p in o.bound_box],Vector((0.,0.,0.)))/8.)
 first=min(irises,key=lambda o:center(o).y)
 second=next(o for o in irises if o!=first)
 cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear()
 dof=cam.data.dof
 cam.data.lens=105.;cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36.
 dof.use_dof=True;dof.aperture_fstop=18.
 for i in range(49,145):
  s.frame_set(i);bpy.context.view_layer.update()
  a=center(first);b=center(second)
  t=(i-49.)/95.;f=smooth((t-.35)/.65)
  if i in (49,88,95,129,144):print('瞳孔',i,first.name,tuple(round(k,4) for k in a),tuple(round(k,4) for k in b))
  pt=a.lerp((a+b)*.5,.21+f*.79)+Vector((0.,0.,-.003-.022*f))
  span=.092-.034*smooth(t/.442)+.129*f
  dist=span*105./36.
  cam.location=pt+Vector((-.039*(1.-f),-dist,.002+.015*f))
  cam.rotation_euler=(pt-cam.location).to_track_quat('-Z','Y').to_euler()
  dof.focus_distance=(a-cam.location).length+.00025
  cam.keyframe_insert('location',frame=i);cam.keyframe_insert('rotation_euler',frame=i);dof.keyframe_insert('focus_distance',frame=i)
 for q in list(s.timeline_markers):s.timeline_markers.remove(q)
 for i,lab in [(49,'眼窝 · 青黛'),(81,'睑缘 · 金线'),(95,'闭眼'),(102,'瞳光'),(132,'抬头')]:s.timeline_markers.new(lab,frame=i)
 s['制作']='网格显示取自面部细分前的 65,824 处顶点，沿行、列间隔抽线。眉骨、眼窝、鼻侧和唇缝随表情变形。'
 r=s.render;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=50 if test else 100
 r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
 r.image_settings.compression=32;r.use_persistent_data=True
 r.filepath='//试拍/眨眼-';r.use_motion_blur=False
 cy=s.cycles;cy.samples=7 if test else int(os.getenv('SAMPLES','24'))
 cy.use_adaptive_sampling=True;cy.adaptive_min_samples=3 if test else 11;cy.adaptive_threshold=.04;cy.use_animated_seed=False
 cy.max_bounces=3;cy.use_denoising=True
 if os.getenv('DEVICE')!='cpu':
  try:
   cfg=bpy.context.preferences.addons['cycles'].preferences
   cfg.compute_device_type='METAL';cfg.get_devices()
   for v in cfg.devices:v.use=v.type=='METAL'
   cy.device='GPU' if any(v.use for v in cfg.devices) else 'CPU'
  except Exception:cy.device='CPU'
 else:cy.device='CPU'
 s.frame_set(81);bpy.context.view_layer.update()
 return s
def take():
 args=sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else []
 test='看样' in args
 s=setup(test)
 if not test:
  target=ROOT/'眨眼.blend'
  if not target.exists():bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
  if '建场' in args:return
 output=ROOT/('检片' if test else '帧');output.mkdir(parents=True,exist_ok=True)
 seq=[49,74,94,99,109,120,144] if test else range(49,145)
 if os.getenv('PICK'):seq=list(map(int,os.getenv('PICK').split(',')))
 for f in seq:
  image=output/f'{f:04d}.png'
  if not test and image.exists():continue
  time0=time.monotonic()
  tmp=output/f'_{f:04d}.png'
  s.frame_set(f)
  s.render.filepath=str(tmp)
  bpy.ops.render.render(write_still=True)
  assert tmp.stat().st_size>5000
  tmp.replace(image)
  print('补拍',f,round(time.monotonic()-time0,2),flush=True)
if __name__=='__main__':take()
