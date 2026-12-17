"""按 03 的交付清单抽出建模必需文件，检验能否移到临时目录独立使用。"""
from 打包 import take,H
from pathlib import Path
import shutil,ast,tempfile,os,sys,subprocess as sp
fs=take(3)
print('总数',len(fs),'总字节',sum(q.stat().st_size for q in fs.values()),flush=True)
for file,path in fs.items():
 if not file.endswith('.py'): continue
 src=ast.parse(path.read_text())
 for q in ast.walk(src):
  if isinstance(q,ast.ImportFrom) and q.module and (H/'制作'/(q.module+'.py')).exists():
   assert '制作/'+q.module+'.py' in fs,(file,q.module)
with tempfile.TemporaryDirectory(dir=H/'测试',prefix='移机-') as work:
 wd=Path(work)
 for f,v in fs.items():
  if not f.startswith(('制作/','设定/','镜头/')):continue
  dest=wd/f;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(v,dest)
 for part in sys.argv[1:] or ['5,15','人物']:
  sp.run(['python3','制作/重建.py',part],cwd=wd,check=True,env=dict(os.environ,THREADS='2'))
 print('独立生成',len(list(wd.rglob('*.blend'))),flush=True)
