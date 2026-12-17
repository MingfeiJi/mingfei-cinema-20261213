"""《一眼汴京》宽银幕机位。保留演出和角膜上的反射落点，另排人物与纸灯。光学移轴在相机内完成。
Blender -b --factory-startup -t 4 --python-exit-code 1 --python 制作/横眼.py -- 看样
「建场」输出新的原生 4K 工程。拍摄用 制作/续镜.py -- 横眼。
"""
from pathlib import Path
import bpy,math,os,time,sys,json
from mathutils import Vector
M=Path(__file__).resolve().parents[1];L=M/'一眼汴京'
T=M/'检片/瞳里/横向';T.mkdir(parents=True,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
src=L/'一眼汴京.blend';dest=L/'一眼汴京-横屏.blend'
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
s=bpy.context.scene;r=s.render;C=s.camera;c=C.data
assert r.resolution_x==1080 and r.resolution_y==1920 and c.sensor_fit=='HORIZONTAL'
assert s.frame_start==1 and s.frame_end==146
C.name='移轴微距 · 虹桥月色';c.name='横幅 · 回身至映灯'
s.name='一眼汴京 · 横幅'
r.resolution_x=3840;r.resolution_y=2160;r.resolution_percentage=100
r.pixel_aspect_x=1.;r.pixel_aspect_y=1.;r.image_settings.compression=46;r.filepath='//重拍/广角-'
s['横幅构图']='回身时让右边留给花灯，移轴跟随目光。在第 146 帧让瞳孔上的灯影对齐横版第 21 镜里的纸灯。'
# 画格、相对感光宽度、水平移轴、垂直移轴。所有方向的推移保持连续的一阶速度。
knots=[
 (1,2.026,.092,.017),
 (25,1.945,.073,.031),
 (44,1.861,.029,.043),
 (65,1.732,.008,.048),
 (83,1.57,.009,.066),
 (105,1.602,.037,.057),
 (121,1.592,.038,.057),
 (134,1.697,.019,.054),
 (143,1.996,.039,.046),
 (146,2.149,.045,.034)]
def path(i,j):
 k=next((u for u in range(len(knots)-1) if i<=knots[u+1][0]),len(knots)-2)
 p,a,b,q=[knots[min(len(knots)-1,max(0,t))]for t in [k-1,k,k+1,k+2]]
 t=(i-a[0])/(b[0]-a[0])
 h=b[0]-a[0]
 l=(b[j]-p[j])/(b[0]-p[0])*h
 m=(q[j]-a[j])/(q[0]-a[0])*h
 return (1-t)*(1-t)*(a[j]*(1+2*t)+l*t)+t*t*(b[j]*(3-2*t)-m*(1-t))
for i in range(1,147):
 s.frame_set(i)
 c.sensor_width=36*path(i,1);c.shift_x=path(i,2);c.shift_y=path(i,3)
 for k in ('sensor_width','shift_x','shift_y'):c.keyframe_insert(k,frame=i)
# 细绢窗的反光以几块真的折光面组成，仅由角膜反射。原来的动画决定光点的方向。
def window():
 o=bpy.data.objects['眼前的小绢窗 1']
 cage=bpy.data.meshes.new('月照窗棂 · 六格')
 vertices=[];faces=[];codes=[]
 def beam(tag,rgb,pow):
  m=bpy.data.materials.new(tag);m.use_nodes=True
  root=m.node_tree;root.nodes.clear()
  v=root.nodes.new('ShaderNodeEmission');v.inputs[0].default_value=(*rgb,1);v.inputs[1].default_value=pow
  output=root.nodes.new('ShaderNodeOutputMaterial');output.location=(270,0)
  root.links.new(v.outputs[0],output.inputs[0])
  m.cycles.emission_sampling='NONE';cage.materials.append(m)
 for i,(col,power) in enumerate([((.667,.854,1.),26.91),((.843,.954,1.),35.4),((1.,.857,.68),13.85),((.97,.559,.265),2.73),((.52,.746,1.),.837),((.692,.863,1.),5.3)]):beam('窗 · 第 '+str(i+1)+' 色',col,power)
 def pane(x,y,dx,dy,j):
  k=len(vertices);rot=.078;co,si=math.cos(rot),math.sin(rot)
  for a,b in [(x-dx,y-dy),(x+dx,y-dy),(x+dx,y+dy),(x-dx,y+dy)]:
   vertices.append((a*co-b*si,a*si+b*co,-.017*a*a))
  faces.append((k,k+1,k+2,k+3));codes.append(j)
 for j in range(3):
  for n in range(2):pane(-.78+.81*j,-.596+1.09*n,.344,.485,[[0,2,3],[1,0,5]][n][j])
 pane(-1.319,-.01,.076,1.046,4);pane(.052,-1.232,1.172,.071,3);pane(1.681,.397,.269,.389,4)
 cage.from_pydata(vertices,[],faces);cage.update()
 for a,j in zip(cage.polygons,codes):a.material_index=j
 o.data=cage
window()
assert s.cycles.samples==32
s.frame_set(124)
for i in [1,45,83,117,146]:
 s.frame_set(i);bpy.context.view_layer.update()
 assert abs(c.sensor_width-36*path(i,1))<.001 and abs(c.shift_x-path(i,2))<1.e-5
 print('感光宽度和光轴',i,round(c.sensor_width,3),round(c.shift_x,4),round(c.shift_y,4),flush=True)
s.frame_set(118)
if '建场'in args:
 if dest.is_file():raise FileExistsError('请从副本中移开已有的横向工程再建场。')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 print('新场景',dest.name,dest.stat().st_size,flush=True)
if '看样'in args:
 tmp=T/os.getenv('LAYOUT','取景');tmp.mkdir(exist_ok=True)
 cfg=bpy.context.preferences.addons['cycles'].preferences;cfg.compute_device_type='METAL';cfg.get_devices()
 for d in cfg.devices:d.use=d.type=='METAL'
 s.cycles.device='GPU'if any(d.use for d in cfg.devices) else 'CPU'
 s.cycles.samples=int(os.getenv('SAMPLES','4'));s.cycles.adaptive_min_samples=2
 r.resolution_percentage=int(os.getenv('RES','20'))
 for i in map(int,os.getenv('PICK','1,27,44,59,68,78,83,95,105,120,133,142,146').split(',')):
  s.frame_set(i);bpy.context.view_layer.update()
  r.filepath=str(tmp/('%04d.png'%i));t=time.monotonic()
  bpy.ops.render.render(write_still=True)
  print('横幅试景',i,round(time.monotonic()-t,2),flush=True)
