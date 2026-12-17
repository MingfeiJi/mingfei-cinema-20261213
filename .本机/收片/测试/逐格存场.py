"""为有眼睛动画的镜头关闭跨帧缓存。另存再打开，逐个对照转眼动画、物件、贴图、相机关键位与剪辑点。"""
from pathlib import Path
import bpy,sys,json,hashlib,struct,os,math,time
T=Path(__file__).resolve().parent;P=T.parent;D=T/'明眸'
sys.path[:0]=[str(P/'制作'),str(T)]
from dual import snapshot
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def openfile(p):
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=True,use_scripts=False)
def fingerprint():
 original=bpy.context.window.scene
 data={}
 def digest(obj):
  return hashlib.sha256(json.dumps(obj,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
 data['name']=original.name
 data['curves']=sorted((o.name,len(o.layers),len(o.slots)) for o in bpy.data.actions)
 data['meshes']=sorted((o.name,len(o.vertices),len(o.polygons),len(o.materials))for o in bpy.data.meshes)
 data['items']=sorted((o.name,o.type,o.parent.name if o.parent else None)for o in bpy.data.objects)
 imgs=[o for o in bpy.data.images if o.type=='IMAGE'and o.source=='FILE']
 print('贴图',[(im.name,im.users,im.use_fake_user)for im in imgs],flush=True)
 assert all(a.packed_file for a in imgs)
 data['pics']=sorted((o.name,hashlib.sha256(o.packed_file.data).hexdigest()) for o in imgs)
 details={}
 for s in list(bpy.data.scenes):
  bpy.context.window.scene=s
  frame=s.frame_current
  eye=[o.data.shape_keys for o in s.objects if '虹膜与瞳孔'in o.name and o.data.shape_keys]
  line=dict(cam=s.camera.name,frames=(s.frame_start,s.frame_end),res=(s.render.resolution_x,s.render.resolution_y),fps=s.render.fps,objects=len(s.objects),mode=s.view_settings.view_transform,marks=sorted((v.name,v.frame)for v in s.timeline_markers))
  grid=[]
  for n in sorted(set([s.frame_start,s.frame_end//4,s.frame_end//2,s.frame_end*3//4,s.frame_end])):
   s.frame_set(n)
   trk=sorted([[q.name,*[round(v.value,5)for v in q.key_blocks]] for q in eye])
   grid.append([n,[round(float(a),5) for a in snapshot(s)],trk])
  s.frame_set(frame)
  line['轨迹']=grid
  details[s.name]=line
 bpy.context.window.scene=original
 return dict(objects=len(data['items']),meshes=len(data['meshes']),images=len(imgs),scenes=len(details),**{k:digest(v) for k,v in data.items() if k not in ['meshes','curves']},shape=digest(data['meshes']),action=digest(data['curves']),cam=digest(details))
def make(src):
 part=src.relative_to(P)
 dest=D/'场景'/part
 report=dest.with_suffix('.json')
 if report.is_file():
  sig=json.loads(report.read_text());assert sha(dest)==sig['after'] and sha(src)==sig['before']
  print('已验',part,flush=True);return
 openfile(src)
 shots=list(bpy.data.scenes)
 if not any('虹膜与瞳孔'in o.name for o in bpy.data.objects):return
 if not any(s.render.use_persistent_data for s in shots):return
 for group in [bpy.data.images,bpy.data.meshes,bpy.data.actions,bpy.data.materials]:
  for data in group:
   if not data.users and (not isinstance(data,bpy.types.Image) or (data.type=='IMAGE' and data.source=='FILE')):data.use_fake_user=True
 old=fingerprint();expected=sha(src);dest.parent.mkdir(exist_ok=True,parents=True)
 for s in shots:
  r=s.render;r.use_persistent_data=False
  s['演员材质']='自动逐格更新眼部材质、灯光和动作。重新打光时请保留关闭「持久化数据」。'
  if src.name=='花娘-转身赠花.blend':
   r.use_motion_blur=True;r.motion_blur_shutter=.265
   c=s.cycles;c.samples=21;c.use_adaptive_sampling=True;c.adaptive_min_samples=9;c.adaptive_threshold=.046;c.use_animated_seed=False;c.use_denoising=True
 tmp=dest.with_name('核对-'+dest.name)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,relative_remap=False)
 openfile(tmp)
 new=fingerprint()
 if old!=new:
  print('不匹配',part,[k for k in old if old[k]!=new[k]],flush=True)
  raise RuntimeError('保留原场景')
 assert not any(s.render.use_persistent_data for s in bpy.data.scenes)
 assert expected==sha(src)
 tmp.replace(dest)
 report.write_text(json.dumps(dict(src=str(part),before=expected,after=sha(dest),size=dest.stat().st_size,verified=new),ensure_ascii=False))
 print('已验',part,new['objects'],new['images'],new['scenes'],flush=True)
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 todo=[]
 if '角色'in args:todo.extend(sorted((P/'Blender').glob('*.blend')))
 if '场景'in args:todo.extend(sorted((P/'片场/镜头').glob('*.blend')))
 if '选拍'in args:todo.extend((P/'片场/镜头').glob('11-*.blend'))
 for src in todo:make(src)
