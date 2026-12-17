"""在新目录中按镜号重新生成可编辑双机位场景。Mac 脚本，使用本机 Blender。"""
from pathlib import Path
from score import cuts
import os,sys,shutil,tempfile,subprocess as sp
D=Path(__file__).resolve().parent
H=D.parent
sources={'scroll':[1,2,27],'festival':[3,16,17,19,21,22],'market':[4,5,6,8,9,10,11,15],
         'tea':[7],'oars':[12,13,14,24],'lanterns':[18,23,25,26],'impact':[20]}
def listing():
 print('在编号 03 的包里使用。每次重建均另存，不改原工程。')
 print('python3 制作/重建.py 5,15     重建第 5、15 镜的横竖两台摄影机')
 print('python3 制作/重建.py 人物      重建转台、回眸、开妆三个工程')
 print('python3 制作/重建.py 全片      重建全片 27 个镜头，不跑长时间渲染')
 for fn,ns in sources.items():print(fn+'.py',' '.join(cuts[i]['slug'] for i in ns))
def prep():
 path=Path(tempfile.mkdtemp(prefix='重建-',dir=H))
 print('另存到',path,flush=True)
 base=path/'制作';base.mkdir()
 for f in D.iterdir():
  if f.is_file() and f.suffix in ('.py','.sh','.tsv','.mm','.metal','.template'):
   shutil.copy2(f,base/f.name)
 shutil.copytree(H/'设定',path/'设定')
 for name in ('Blender','镜头','测试','核验','片场/镜头','成片'):
  (path/name).mkdir(parents=True,exist_ok=True)
 for name in ('出图队列.json','竖幅队列.json','剪辑表.csv','金线渲染.json','定妆渲染.json'):
  shutil.copy2(H/'镜头'/name,path/'镜头'/name)
 return path
def run():
 if len(sys.argv)!=2 or sys.argv[1] in ['--help','-h']:
  listing();return
 actors=sys.argv[1]=='人物'
 which=[] if actors else sorted(cuts) if sys.argv[1]=='全片' else sorted(set(map(int,sys.argv[1].split(','))))
 if set(which)-set(cuts):raise SystemExit('镜号取 1 到 27，多个镜号用英文逗号隔开。')
 if not Path('/Applications/Blender.app/Contents/MacOS/Blender').is_file():raise SystemExit('请检查 Blender 安装位置。')
 path=prep()
 def build(script,*args,**opts):
  env=os.environ.copy()
  for key in ['SAVE','TEST','SAMPLES','PREVIEW','H','W','ONLY_CHECK','STEM','PUBLISH','GPU']:env.pop(key,None)
  env.update(FRAMES='-',**opts)
  sp.run(['bash','batch.sh',script+'.py',*args],cwd=path/'制作',env=env,check=True)
 if actors:
  build('studio')
  build('proof',SAVE='Blender/花娘-转身赠花.blend')
  build('rouge',PUBLISH='1')
  items=list((path/'Blender').glob('*.blend'))
  assert len(items)==3
 else:
  for k,ns in sources.items():
   use=[i for i in ns if i in which]
   if use:build(k,','.join(map(str,use)),PUBLISH='1')
  build('dual',','.join(map(str,which)))
  items=list((path/'片场'/'镜头').glob('*.blend'))
  assert len(items)==len(which)
 for f in sorted(items):print(f)
if __name__=='__main__':run()
