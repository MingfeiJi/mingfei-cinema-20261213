"""从活动摄像机和眼睛、口腔模型直接输出逐帧的检验范围。"""
import bpy,os,sys,json,time,math
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
T=Path(__file__).resolve().parent;P=T.parent
def project(sc,o):
 arr=[]
 for v in o.bound_box:
  w=world_to_camera_view(sc,sc.camera,o.matrix_world@Vector(v))
  arr.append([round(float(w.x),6),round(float(1-w.y),6)])
 return [min(a[0]for a in arr),min(a[1]for a in arr),max(a[0]for a in arr),max(a[1]for a in arr)]
def produce(p,tag):
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 for s in list(bpy.data.scenes):
  if len(bpy.data.scenes)>1 and not s.name.endswith(('  ·  竖屏','  ·  横屏')):continue
  bpy.context.window.scene=s
  mode='竖屏' if s.name.endswith('竖屏')else '横屏'
  key=tag if tag=='金线' else mode+tag
  oral=[o for o in s.objects if '口腔' in o.name and '唇内'in o.name]
  assert len(oral)>0
  who='花娘' if tag!='24' else '船工'
  obj=next((o for o in oral if who in o.name),oral[0]);who=obj.name.split(' · ')[0]
  eyes=[o for o in s.objects if '虹膜与瞳孔' in o.name and who in o.name]
  print(key,s.name,obj.name,len(eyes),flush=True)
  assert len(eyes)==2
  one={}
  for f in range(s.frame_start,s.frame_end+1):
   s.frame_set(f);bpy.context.view_layer.update()
   one[str(f)]=dict(mouth=project(s,obj),eyes=[project(s,k)for k in eyes])
  print('采样',len(one),one[str(s.frame_start)],flush=True)
  (T/('眼与口-'+key+'.json')).write_text(json.dumps(one,ensure_ascii=False))
if __name__=='__main__':
 tags=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else[]
 for t in (tags or ['金线','26','24','25','05']):
  produce((P/'Blender/花娘-金线开妆.blend') if t=='金线' else next((P/'片场/镜头').glob(t+'-*.blend')),t)
