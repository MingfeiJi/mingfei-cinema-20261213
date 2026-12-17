"""从磁盘里的 Blender 工程核验、续拍，只填写缺少的画格。
在同包目录下运行 Blender --background --factory-startup -t 4 --python-exit-code 1 --python 制作/续镜.py -- 过灯。
「原光」拍 72 帧的单独微距。「横眼」从独立机位拍摄 146 帧 3840 × 2160。追加「只查」只核对镜头、灯位、资源和相机。
"""
import bpy,json,sys,time,hashlib,os,struct
from pathlib import Path
from mathutils import Vector
M=Path(__file__).resolve().parents[1]
T=M/'检片'/'瞳里';T.mkdir(parents=True,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else[]
wide='横眼' in args
travel='过灯' in args or wide
wh=(3840,2160) if wide else(1080,1920)
label='横眼' if wide else '过灯' if travel else'原光'
file=M/('一眼汴京/一眼汴京.blend' if travel else '封面/瞳里.blend')
if wide:file=M/'一眼汴京/一眼汴京-横屏.blend'
path=T/('横向/穿桥' if wide else '穿桥' if travel else '底片');path.mkdir(exist_ok=True,parents=True)
def hashfile(f):
 h=hashlib.sha256()
 with f.open('rb')as g:
  for b in iter(lambda:g.read(2**20),b''):h.update(b)
 return h.hexdigest()
def img(n):return path/('%04d.png'%n)
def check(p):
 with p.open('rb')as a:
  header=a.read(24);a.seek(-12,2);end=a.read()
 assert header[:4]==b'\x89PNG' and struct.unpack('>II',header[16:24])==wh and end[4:8]==b'IEND'
bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
s=bpy.context.scene;r=s.render;c=s.camera
assert (r.resolution_x,r.resolution_y,r.resolution_percentage,r.fps)==(*wh,100,24)
assert r.use_persistent_data==False and r.engine=='CYCLES'
assert s.cycles.samples==32
pup=bpy.data.objects['花娘 · 瞳中虹桥']
assert len(pup.data.vertices)==89040
assert not list(bpy.data.libraries)
assets=[a for a in bpy.data.images if a.source=='FILE' and a.users]
for a in assets: assert a.packed_file or not a.filepath,a.name
frames=list(range(s.frame_start,s.frame_end+1));assert len(frames)==(146 if travel else 72)
extras=[o.name for o in s.objects if '眼 · 沿下睑' in o.name or '眼角微红'in o.name or o.name=='睫毛 · 细绒']
assert len(extras)==3
anchor=[z for z in s.objects if '花火' in z.name]
assert len(anchor)>=40
source=hashfile(file)
checklog=dict(场景=file.name,SHA256=source,画格=len(frames),原生尺寸=list(wh),网格顶点数=len(pup.data.vertices),摄影机=c.name,采样=s.cycles.samples,倒影中的灯=len(anchor)+1,细节=extras,打包贴图=len(assets),镜头=[])
for n in ([1,24,49,78,83,95,104,105,122,139,142,143,144,145,146] if travel else [83,95,121,126,154]):
 s.frame_set(n);bpy.context.view_layer.update()
 data=pup.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 eye=pup.matrix_world@data.vertices[0].co
 z=dict(帧=n,镜头毫米=round(c.data.lens,4),焦平面毫米=round(c.data.dof.focus_distance*1000.,4),瞳孔中心=list(eye),相机位置=list(c.location))
 assert c.data.dof.focus_distance>c.data.clip_start and c.data.dof.use_dof
 if travel and n>=142:
  v=data.vertices[13939];a=pup.matrix_world@v.co
  normal=(pup.matrix_world.to_3x3()@v.normal).normalized()
  lamp=(bpy.data.objects['花火 02'].matrix_world.translation-a).normalized()
  ref=normal*2*lamp.dot(normal)-lamp
  dot=ref.dot((c.location-a).normalized())
  z['灯芯的反射方向与镜头方向点积']=dot
  assert abs(dot-1.)<1.2e-6,(n,dot)
 checklog['镜头'].append(z)
(T/(label+'重开.json')).write_text(json.dumps(checklog,ensure_ascii=False,indent=1))
print('核过',label,len(frames),len(checklog['镜头']),len(assets),source[:12],flush=True)
if '只查' not in args:
 cy=s.cycles;cy.device='CPU'
 if os.getenv('DEVICE')!='cpu':
  try:
   cfg=bpy.context.preferences.addons['cycles'].preferences;cfg.compute_device_type='METAL';cfg.get_devices()
   for d in cfg.devices:d.use=d.type=='METAL'
   if any(d.use for d in cfg.devices):cy.device='GPU'
  except:pass
 if travel:frames=list(range(105,147))+list(range(1,105))
 picks=os.getenv('PICK')
 if picks:frames=list(map(int,picks.split(',')))
 print('拍摄',cy.device,len(frames),flush=True)
 for n in frames:
  dest=img(n)
  if dest.is_file():check(dest);continue
  if __import__('shutil').disk_usage(path).free < float(os.getenv('SAFE_GB','4.5'))*2**30:raise OSError('磁盘空间不足，释放工作盘后执行相同命令续拍。')
  start=time.monotonic();tmp=path/('_%04d.png'%n)
  s.frame_set(n)
  r.filepath=str(tmp);bpy.ops.render.render(write_still=True)
  check(tmp);tmp.replace(dest)
  print(label,n,round(time.monotonic()-start,3),flush=True)
 assert hashfile(file)==source
 for n in frames:check(img(n))
 if not picks:
  hashes={n:hashfile(img(n))for n in frames}
  assert len(set(hashes.values()))==len(frames)
  (T/(label+'逐格.json')).write_text(json.dumps(hashes,indent=1))
 print('完成',label,len(frames),flush=True)
