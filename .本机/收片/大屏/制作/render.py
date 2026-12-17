"""打开已经打包的 Blender 场景并补齐指定帧。仅写工作目录内的图像。"""
import bpy,os,time,sys,math
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from lens import *
import struct
def draw(work):
 path=H/work['scene']
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 dual=[x for x in bpy.data.scenes if x.name.endswith('  ·  竖屏') or x.name.endswith('  ·  横屏')]
 if len(dual)==2:
  wanted='  ·  竖屏' if work.get('upright') else '  ·  横屏'
  bpy.context.window.scene=next(x for x in dual if x.name.endswith(wanted))
 scene=bpy.context.scene;r=scene.render;cy=scene.cycles
 out=H/work['folder'];out.mkdir(parents=True,exist_ok=True)
 if work.get('upright') and len(dual)!=2:
  from phone import camera as set_vertical
  set_vertical(scene,int(work['key']))
 first=work.get('first',scene.frame_start);last=work.get('last',scene.frame_end)
 frames=work.get('frames',list(range(first,last+1)))
 gpu=use_gpu(scene,work.get('gpu',True))
 cy.samples=work.get('samples',cy.samples)
 cy.use_animated_seed=False
 # 演员转眼和眨眼时逐帧重读材质，保持虹膜与眼睑的细节。
 r.use_persistent_data=not any('虹膜与瞳孔' in obj.name for obj in scene.objects)
 cy.use_adaptive_sampling=work.get('adaptive',True)
 cy.adaptive_min_samples=work.get("min_samples",max(3,min(9,cy.samples//2)))
 cy.adaptive_threshold=work.get('threshold',.062)
 if 'size'in work:r.resolution_x,r.resolution_y=work['size']
 r.resolution_percentage=work.get('scale',100)
 r.image_settings.file_format='PNG';r.image_settings.compression=work.get('compression',10)
 r.image_settings.color_depth=str(work.get('depth',8))
 if work.get('rgba'):r.image_settings.color_mode='RGBA';r.film_transparent=True
 if work.get('blur'):
  r.use_motion_blur=True;r.motion_blur_shutter=work.get('blur',.341)
 print('SCENE',str(path),len(bpy.data.objects),gpu,cy.samples,len(frames),'missing',[(im.name,im.filepath) for im in bpy.data.images if im.type=='IMAGE' and im.source=='FILE' and not im.packed_file and not os.path.exists(bpy.path.abspath(im.filepath))],flush=True)
 for f in frames:
  target=out/('%05d.png'%f)
  if (H/'.暂停出图').exists():
   print('Paused at',f,flush=True);break
  if target.exists() and target.stat().st_size>1024:continue
  if __import__('shutil').disk_usage(out).free < int(os.getenv('SAFE_GB','9'))*2**30:raise RuntimeError('工作盘需要更多可用空间')
  tmp=out/('_%05d.png'%f)
  render(scene,f,tmp)
  os.replace(tmp,target)
if __name__=='__main__':
 opt=sys.argv[sys.argv.index('--')+1]
 param=json.loads(opt if opt.startswith('{') else (H/opt).read_text())
 for p in (param if isinstance(param,list) else [param]):draw(p)
