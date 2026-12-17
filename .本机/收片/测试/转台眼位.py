import bpy,os,sys,json,math
from pathlib import Path
T=Path(__file__).resolve().parent;P=T.parent;D=T/'明眸'
sys.path[:0]=[str(P/'制作'),str(T)]
from 眼部跟踪 import project
from turn import choose
scans={}
p=P/'Blender/花娘-转身赠花.blend'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=bpy.context.scene;eyes=[o for o in s.objects if '虹膜与瞳孔'in o.name]
assert len(eyes)==2
a={}
for f in range(1,169):
 s.frame_set(f);a[str(f)]=[project(s,o)for o in eyes]
scans['赠花']=a
(D/'转台眼位.json').write_text(json.dumps(scans,ensure_ascii=False))
for name in ['花娘','罗娘','茶娘','船工','素胎']:
 s,obj=choose(name)
 r=s.render
 r.resolution_x=1080;r.resolution_y=1350;r.resolution_percentage=100
 s.frame_set(1)
 eyes=[o for o in s.objects if '虹膜与瞳孔'in o.name and not o.hide_render];assert len(eyes)==2
 a={}
 for f in range(96):
  obj.rotation_euler.z=math.tau*f/96.;bpy.context.view_layer.update()
  a[str(f)]=[project(s,o) for o in eyes]
 scans[name]=a
 (D/'转台眼位.json').write_text(json.dumps(scans,ensure_ascii=False))
 print('转台',name,len(a),flush=True)
