from post import *
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
import urllib.parse,posixpath
out=Path('补交')
o=Path('../../../..').resolve()
s=o/'三作大屏与手机完整工程'
a=next(o.glob('01-*'))
b=next(o.glob('03-*'))
targets={'04':[(a,'汴河一日'),(b,'Blender'),(b,'定妆'),(b,'制作/三视图提示词.md')],'08':[(s,'08-听见错音'),(s,'08-手机盲听'),(s,'08-琴谱大屏')],'09':[(s,'09-日蚀线'),(s,'09-冰环大屏'),(s,'09-手机取景'),(s,'一声千里/素材/竖屏冰环.mp4')]}
stems={'04':'04-汴河一日-漫游与人物模型','08':'08-听见错音-扒谱与钢琴盲听','09':'09-日蚀线-电影与渲染源码'}
opening={'04':'打开「汴河一日/index.html」，在支持 WebGL 2 的浏览器中按 5 看花摊，按 2 上桥，按 3 登船。\n直接看片请打开「汴河一日/preview.mp4」。\n「Blender」存放四人转台和两段花娘表演，「定妆」存放角色参考图。','08':'打开「08-听见错音/index.html」，按空格播放，按 M 标出疑似错音，点「揭晓错音」对听。点「听吉他」切换到麦克风实录。\n4K 成片在「08-琴谱大屏」，手机短片和单独的验收说明在「08-手机盲听」。\n发布请保留两份验收文档中的采样及字体署名。','09':'4K 成片在「09-冰环大屏/日蚀线-4K.mp4」。原版、源码和运行说明在「09-日蚀线」。\n重新渲染需支持 Metal 的 Mac。请在工程副本内操作，依赖和示例见验收文档。\n「09-手机取景」供竖屏联映取景。重拍前请先把副本中「一声千里/素材/竖屏冰环.mp4」移到其他目录，保留素材目录。'}
masters={'04':'汴河一日/preview.mp4','08':'08-琴谱大屏/听见错音-4K.mp4','09':'09-冰环大屏/日蚀线-4K.mp4'}
docsrc={n:(t[0][0]/t[0][1]/'验收.md') for n,t in targets.items()}
def arfile(n):return out/(stems[n]+'.zip')
def pdfile(n):return out/(n+'-'+titles[n]+'-操作与验收.pdf')
def pack(n):
 files={}
 for root,folder in targets[n]:
  f=root/folder
  orig={x[66:]:x[:64] for x in (root/'SHA256SUMS.txt').read_text().splitlines()}
  for p in ([f] if f.is_file() else sorted(f.rglob('*'))):
   if p.is_dir():continue
   rel=str(p.relative_to(root))
   if any(z.startswith('.') or z=='__pycache__' for z in Path(rel).parts):continue
   assert not p.is_symlink() and p.resolve().is_relative_to(root) and p.stat().st_size
   assert rel not in files
   hashval=sha(p)
   assert hashval==orig.get(rel),(rel,'origin mismatch')
   files[rel]=(p,hashval)
 assert files[masters[n]][1]==rd('../roundtrip')[names[n]]['sha256']
 for k,(p,v) in files.items():
  if k.endswith('.md'):
   for ref in re.findall(r'\]\(([^)]+)\)',p.read_text()):
    if ref.startswith(('http:','https:','#')): continue
    tgt=posixpath.normpath(posixpath.join(posixpath.dirname(k),urllib.parse.unquote(ref.split('#')[0])))
    if tgt not in files:print(n,'本地引用',k,tgt)
 readme='《'+titles[n]+'》\n\n请先完整解压，保留同层目录。\n'+opening[n]+'\n\n操作与实测记录见「'+targets[n][0][1]+'/验收.md」。\n在线交付文档\n'+room+'#'+points[n]+'\n'
 rootname=stems[n]+'/'
 with ZipFile(arfile(n),'w',allowZip64=True) as z:
  z.writestr(rootname+'先读我.txt',readme)
  z.writestr(rootname+'SHA256SUMS.txt',''.join(h+'  '+k+'\n' for k,(_,h) in files.items()))
  for k,(p,_) in files.items():z.write(p,rootname+k,compress_type=ZIP_STORED if p.suffix.lower() in ('.mp4','.mov','.jpg','.png','.m4a','.webp') else ZIP_DEFLATED,compresslevel=4)
 with ZipFile(arfile(n)) as z:
  for k,(p,h) in files.items():
   assert hashlib.sha256(z.read(rootname+k)).hexdigest()==h,k
 data={'size':arfile(n).stat().st_size,'file':arfile(n).name,'files':len(files),'sha256':sha(arfile(n)),'original_files':{k:h for k,(_,h)in files.items()}}
 save('补交/分包校验'+n,data)
 print(n,'逐文件一致',len(files),data['size'],flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:
  futs=[pool.submit(pack,n)for n in sys.argv[1:] or names]
  for f in futs:f.result()
