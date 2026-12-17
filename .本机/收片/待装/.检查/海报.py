from pathlib import Path
import json,sys,shutil,subprocess as sp,os
day=Path(__file__).resolve().parent
root=day.parent
d=day/'放映试台' if '--test' in sys.argv else root
screen=json.loads((day/'片单.json').read_text())
if d!=root:
 d.mkdir(exist_ok=True)
 shutil.copyfile(root/'大屏放映.html',d/'大屏放映.html')
 for a in screen:
  for k in ['main','alt','phone']:
   if k not in a:continue
   dst=d/a[k]
   if dst.is_file():continue
   dst.parent.mkdir(parents=True,exist_ok=True)
   y=root/a[k]
   if not y.exists():
    y=day/'星河/试剪.mp4' if a['key']=='show' else day/'样片'/('09.mp4' if a['key']=='orbit' else '04.mp4')
   assert y.exists()
   dst.symlink_to(y)
out=d/'放映海报'
out.mkdir(exist_ok=True)
for a in screen:
 f=(d/a['main'])
 if not f.exists():continue
 if d==root:assert not f.is_symlink()
 file=out/(a['pic']+'.jpg')
 if file.exists() and '--replace' not in sys.argv:continue
 print(f.name,'→',file.name,flush=True)
 if a['key']=='guess':
  shutil.copyfile(root/'08-手机盲听/poster.jpg',file)
  continue
 sp.run(['ffmpeg','-v','error','-nostdin','-y','-xerror','-threads','2','-ss',str(a['still']),'-i',f,'-an','-filter_threads','2','-frames:v','1','-vf',('scale=1920:1080:flags=lanczos' if d==root else 'scale=1280:720:flags=lanczos'),' -q:v'.lstrip(),'1',file],check=True)
