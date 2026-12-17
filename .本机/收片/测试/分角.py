import bpy,os,sys,json,collections
from pathlib import Path
T=Path(__file__).resolve().parent;P=T.parent;D=T/'明眸'
sys.path.insert(0,str(T))
from 眼部跟踪 import project
def take(tag):
 p=next((P/'片场/镜头').glob(tag+'-*.blend'));bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 for s in list(bpy.data.scenes):
  if not s.name.endswith(('  ·  竖屏','  ·  横屏')):continue
  bpy.context.window.scene=s;mode='竖屏' if s.name.endswith('竖屏')else '横屏'
  key=mode+tag;eyes=[o for o in s.objects if '虹膜与瞳孔' in o.name and not o.hide_render]
  groups=collections.defaultdict(list)
  for o in eyes:groups[o.name.split(' · ')[0]].append(o)
  one={}
  for f in range(s.frame_start,s.frame_end+1):
   s.frame_set(f)
   one[str(f)]={k:[project(s,o)for o in v]for k,v in groups.items()}
  (D/('群像-'+key+'.json')).write_text(json.dumps(one,ensure_ascii=False))
  print(key,[(a,[k[0].name for _ in [0]]) for a,k in groups.items()],flush=True)
for t in ['08','04','19']:take(t)
