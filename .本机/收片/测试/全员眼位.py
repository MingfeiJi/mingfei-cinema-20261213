"""对三维镜头按摄影机坐标测量主角的虹膜位置，不写入镜头工程。"""
import bpy,os,sys,json,collections
from pathlib import Path
T=Path(__file__).resolve().parent;P=T.parent
sys.path.insert(0,str(T))
from 眼部跟踪 import project
def size(x):
 a,b,c,d=x
 return max(0,min(1,c)-max(0,a))*max(0,min(1,d)-max(0,b))
def take(tag):
 p=next((P/'片场/镜头').glob(tag+'-*.blend'))
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 for s in list(bpy.data.scenes):
  if not s.name.endswith(('  ·  竖屏','  ·  横屏')):continue
  bpy.context.window.scene=s
  mode='竖屏' if s.name.endswith('竖屏')else '横屏'
  key=mode+tag
  eyes=[o for o in s.objects if '虹膜与瞳孔' in o.name and not o.hide_render]
  if not eyes:continue
  if key[-2:] in ['05','24','25','26']:continue
  groups=collections.defaultdict(list)
  for o in eyes:groups[o.name.split(' · ')[0]].append(o)
  one={};top=0
  for f in range(s.frame_start,s.frame_end+1):
   s.frame_set(f)
   es=sorted([[project(s,k) for k in group] for group in groups.values()],key=lambda g:max(size(a) for a in g),reverse=True)[0]
   if len(es)==1:es=es*2
   if len(es)>2:es=sorted(es,key=size,reverse=True)[:2]
   top=max(top,max(size(a) for a in es))
   one[str(f)]=dict(mouth=[0.,0.,0.,0.],eyes=es)
  print('主角',key,p.stem,len(eyes),len(one),'占位',round(top*1920*1080,1),list(groups)[:4],flush=True)
  if top*1920*1080>=22:
   (T/('眼与口-'+key+'.json')).write_text(json.dumps(one,ensure_ascii=False))
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 for t in args or ['23','19','15','14','13','11','10','09','08','07','04','06','18','17','16','01','02','03','12','20','21','22','27']:take(t)
