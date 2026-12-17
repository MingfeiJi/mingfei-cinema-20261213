from pathlib import Path
import os,sys,json,hashlib,subprocess as sp,shutil
T=Path(__file__).resolve().parent;P=T.parent;D=T/'明眸'
def patch(f,before,after):
 a=P/f;b=D/'修改前'/f
 if not b.exists():
  b.parent.mkdir(exist_ok=True,parents=True);sp.run(['cp','-c',a,b],check=True)
 old=b.read_text();assert old.count(before)==1,(f,before)
 new=old.replace(before,after)
 assert a.read_text() in [old,new]
 if f.endswith('.py'):compile(new,f,'exec')
 if f.endswith('.json'):json.loads(new)
 if a.read_text()!=new:
  tmp=a.with_suffix('.首次');tmp.write_text(new);tmp.replace(a)
 print('更新',f,flush=True)
for folder in ['制作/','片场/制作/','大屏/制作/']:
 st=" # 金线移动时让渲染器逐帧重读几何和材质。常规镜头继续沿用原缓存策略。\n r.use_persistent_data=not path.name.endswith('金线开妆.blend')" if folder=='制作/' else ' r.use_persistent_data=True'
 patch(folder+'render.py',st," # 演员转眼和眨眼时逐帧重读材质，保持虹膜与眼睑的细节。\n r.use_persistent_data=not any('虹膜与瞳孔' in obj.name for obj in scene.objects)")
 patch(folder+'lens.py','rd.use_persistent_data=True','rd.use_persistent_data=False')
patch('制作/dual.py',' r.use_persistent_data=True'," r.use_persistent_data=not any('虹膜与瞳孔' in obj.name for obj in s.objects)")
patch('制作/turn.py','r.use_persistent_data=True','r.use_persistent_data=False')
patch('镜头/定妆渲染.json','"samples":9','"samples":21,"min_samples":9,"threshold":0.046,"compression":45')
