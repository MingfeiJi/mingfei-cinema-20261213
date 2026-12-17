"""只更新本片自己生成的制作文件，所有首份素材按原相对路径留底。"""
from pathlib import Path
import os,sys,hashlib,shutil,subprocess as sp,csv,json,time
H=Path(__file__).resolve().parent.parent
B=H/'补拍'
old=B/'原水面'
def keep(file):
 save=old/file;src=H/file
 if save.exists():return
 assert src.is_file(),src
 save.parent.mkdir(parents=True,exist_ok=True)
 if sp.run(['cp','-c',str(src),str(save)],capture_output=True).returncode:shutil.copy2(src,save)
 assert save.stat().st_size==src.stat().st_size
def swap(src,rel):
 dest=H/rel
 if dest.is_file():keep(rel)
 assert src.is_file() and src.stat().st_size>100
 tmp=dest.with_suffix('.new')
 shutil.copy2(src,tmp);tmp.replace(dest)
def queue():
 for prefix in ['','片场/']:
  for name in ('出图队列','竖幅队列'):
   rel=prefix+'镜头/'+name+'.json';keep(rel)
   path=H/rel;x=json.loads((old/rel).read_text())
   assert len(x)==27
   for rec in x:
    if rec['key']==20:rec['blur']=.484;rec.pop('scene',None)
   assert not any('补拍' in str(q) for q in x)
   tmp=path.with_suffix('.new');tmp.write_text(json.dumps(x,ensure_ascii=False,indent=1));tmp.replace(path)
def scene():
 assert (H/'大屏'/'.暂停出图').is_file()
 assert len(list((B/'测试/抽检').glob('*.png')))==18
 for item in ['制作/impact.py','镜头/20-入水.blend']:swap(B/item,item)
 for item in ['核验/场景检查.csv','核验/摄影机检查.csv','片场/核验/摄影机检查.csv','片场/镜头/20-入水.blend']:keep(item)
 swap(B/'制作/impact.py','片场/制作/impact.py')
 queue()
 for n in (3,4):
  p='测试/已验%d.json'%n
  if not (old/p).exists():keep(p)
  keep('交付/'+json.loads((old/p).read_text())['name'])
 for label in ['花过虹桥','花过虹桥-无歌词','花过虹桥-十五秒横屏','花过虹桥-十五秒竖屏']:
  keep('成片/'+label+'.mp4')
 for side in ['横屏','竖屏']:keep('剪辑/配解说/十五秒-'+side+'-配解说.mp4')
 for file in ['花过虹桥.csv','帧序列.csv','花过虹桥-无歌词.csv','分镜逐帧一致性-横屏.csv','配解说.csv']:
  keep('核验/'+file)
 keep('剪辑/横屏镜头/20-入水.mp4')
 keep('剪辑/花过虹桥-横屏剪辑.blend')
 print('现有 03、04 工程、原画格构建参数、成片已保留',flush=True)
 work=dict(os.environ,THREADS='2')
 for args,env in [(['dual.py','20'],work),(['check_scenes.py'],work),(['dual.py','all'],dict(work,ONLY_CHECK='1'))]:
  sp.run(['nice','-n','10','bash','batch.sh']+args,cwd=H/'制作',check=True,env=env)
 swap(H/'核验/摄影机检查.csv','片场/核验/摄影机检查.csv')
 source=H/'片场/镜头/20-入水.blend'
 assert source.resolve()==(H/'大屏/镜头/20-入水.blend').resolve()
 assert source.stat().st_size>(old/'片场/镜头/20-入水.blend').stat().st_size*1.5
 data=list(csv.reader((H/'核验/场景检查.csv').open(encoding='utf-8-sig')))[1:]
 assert len(data)==30 and all(r[-1]=='通过' for r in data)
 print('模型核验完成',data[19],flush=True)
def footage():
 src=B/'帧/20-入水'
 assert len(list(src.glob('[0-9]*.png')))==60
 # 保留补拍原帧，原版本另存，主机位单独一套。保险起见先不动其他镜头。
 path=H/'帧/20-入水'
 if not (old/'帧/20-入水').is_dir():
  (old/'帧').mkdir(exist_ok=True)
  path.rename(old/'帧/20-入水')
  path.mkdir()
 for file in sorted(src.glob('[0-9]*.png')):
  dest=path/file.name
  if not dest.is_file():
   if sp.run(['cp','-c',str(file),str(dest)],capture_output=True).returncode:shutil.copy2(file,dest)
  assert dest.stat().st_size==file.stat().st_size
 print('入水 60 帧已接入横屏',flush=True)
if __name__=='__main__':
 if '工程' in sys.argv:scene()
 if '画格' in sys.argv:footage()

