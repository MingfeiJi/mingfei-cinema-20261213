"""只接入确认的成片文件。保持飞书文档最上面始终有一支可播放的短片。"""
from pathlib import Path
import sys,json,subprocess as sp,os,re,shutil,html,time
D=Path(__file__).resolve().parent;os.chdir(D)
H=Path('/Users/temptrip/Documents/汴河人物-三视图重建-20261213')
url=(D.parent/'url').read_text().strip()
assert url=='https://my.feishu.cn/docx/HE4Xd6T39o7Vdrx8l0zcV7Vlnbh'
current='鸣飞放映室｜从汴河到星海 · 展示片、完整工程与首版对照'
new='鸣飞放映室｜一声千里 · 花过虹桥与三项完整工程'
def fresh(label):
 for i in range(4):
  p=sp.run(['lark-cli','docs','+fetch','--doc',url,'--as','user','--detail','full'],capture_output=True,text=True)
  Path(label+'.err').write_text(p.stderr)
  if p.returncode==0 or not any(t in (p.stderr+p.stdout) for t in ['network','transport','Bad Gateway','timeout']):break
 if p.returncode:raise RuntimeError(p.stderr[:291])
 Path(label+'.json').write_text(p.stdout)
 out=json.loads(p.stdout)['data']['document']
 return out['revision_id'],out['content']
def ftag(name,x):
 return re.search(r'<source\s+[^>]*name="'+re.escape(html.escape(name,quote=True))+r'"[^>]*/?>',x)
def tokens(x):
 return set(re.findall(r'(?:token|src)="([^"]+)"',x))
def anchor(phrase,doc):
 if not phrase:return '0'
 spots=[]
 for m in re.finditer(r'<(p|h[1-9])\s+id="([^"]+)"[^>]*>(.*?)</\1>',doc,flags=re.S):
  if phrase in html.unescape(re.sub('<[^>]*>','',m[3])):spots.append(m[2])
 assert len(spots)==1,(phrase,spots)
 return spots[0]
class Upload:
 def __init__(self,label,loc=None):
  self.part=label;self.loc=loc;self.files=[];self.photos=[];self.body=[]
 def add(self,*rows):self.body.extend(rows);return self
 def link(self,path):
  asset=H/path
  assert asset.exists() and asset.is_file() and asset.stat().st_size>1024,asset
  n=len(self.files)+len(self.photos)
  link=Path(self.part+str(n)+asset.suffix)
  if link.exists() and (link.stat().st_nlink!=1 or link.stat().st_size!=asset.stat().st_size or link.stat().st_mtime_ns<asset.stat().st_mtime_ns):link.unlink()
  if not link.exists():
   if sp.run(['cp','-c',str(asset),str(link)],capture_output=True).returncode:
    shutil.copyfile(asset,link)
  assert link.stat().st_nlink==1 and link.stat().st_size==asset.stat().st_size
  return link
 def film(self,path,name,card=False):
  asset=self.link(path);self.files.append((str(name),asset))
  return self.add('<figure view-type="'+('Card' if card else 'Preview')+'"><source path="@./'+str(asset)+'" name="'+html.escape(name,quote=True)+'"/></figure>')
 def image(self,path,w=920):
  image=self.link(path);self.photos.append(image)
  return self.add('<img path="@./'+str(image)+'" width="'+str(w)+'"/>')
 def test(self,x):
  for name,asset in self.files:
   m=ftag(name,x)
   assert m and ('size="'+str(asset.stat().st_size)+'"') in m[0] and re.search('token="[^"]+"',m[0]),name
   print('通过',name,asset.stat().st_size,flush=True)
 def do(self):
  assert self.body and self.files
  path=Path(self.part+'.xml');path.write_text('\n'.join(self.body))
  print(self.part,'文件',len(self.files),'图片',len(self.photos),flush=True)
  if '--dry' in sys.argv:return
  stamp=time.strftime('%m%d-%H%M%S')
  label=stamp+'-'+self.part
  rev,x=fresh('before-'+label)
  if any(ftag(name,x) for name,_ in self.files):self.test(x);print('同名已存在，跳过');return
  loc=anchor(self.loc,x)
  print('写入前',rev,x.count('<source'),x.count('<img'),flush=True)
  cmd=['lark-cli','docs','+update','--doc',url,'--as','user','--revision-id',str(rev),'--command','block_insert_after','--block-id',loc,'--doc-format','xml','--content','@./'+str(path)]
  check=sp.run(cmd+['--dry-run'],capture_output=True,text=True)
  if check.returncode:raise RuntimeError((check.stderr+check.stdout)[:612])
  response=sp.run(cmd,capture_output=True,text=True)
  Path(label+'.result').write_text(response.stdout+'\n'+response.stderr)
  print('返回',response.returncode,response.stderr[-230:],flush=True)
  newrev,y=fresh('after-'+label)
  print('回读',newrev,y.count('<source'),y.count('<img'),flush=True)
  assert tokens(x)<=tokens(y),'原有资源发生变化'
  assert all(t in y for t in re.findall(r' id="([^"]+)"',x)),'原有块发生变化'
  assert y.count('<img')>=x.count('<img')+len(self.photos)
  self.test(y)
  if not loc or loc=='0':
   assert self.files[0][0] in y[:570]
  print(self.part,'verified',flush=True)
def retake():
 p=Upload('retake')
 p.film('成片/从汴河到星海-人物重制.mp4','从汴河到星海 · 59 秒人物重制版.mp4')
 p.add('<p align="center"><b>00:06</b> 走到花摊　　<b>00:09</b> 花娘回头　　<b>00:17</b> 听错音　　<b>00:43</b> 冰环日出</p>',
       '<p>三个选题串成一条片。先看可以走动的汴河街景，再看同一角色在 Blender 里的近景。钢琴段先听原谱，再听改音版。五线谱散开后，光点聚成探测器的镜片。</p>',
       '<p>合辑发布时请保留片尾署名。钢琴采样来自 Alexander Holm 的 <a href="https://archive.org/details/SalamanderGrandPianoV3">Salamander Grand Piano v3</a>，按 <a href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a> 使用，做过裁剪、移调、编排、混响和混音。</p>',
       '<h1>汴河一日｜回到花摊前</h1>')
 p.film('成片/汴河一日-人物重制.mp4','汴河一日 · 39 秒游览重制版.mp4')
 p.add('<p>第 8 秒推近花娘，她把花递到胸前。想看侧脸和耳后，在离线放映室点「进城漫游」，按 <b>5</b> 后拖动画面。按 <b>6</b> 回到街上。按 <b>3</b> 登船，在桥下抬头看桅杆。</p>',
       '<p><b>同一机位，第 8.83 秒。</b> 上面是首版，下面是重制版。先找左边手里握花的摊主，再看右边提篮走过来的姑娘。两个人的眉眼、发髻和衣领已经分开做。</p>')
 p.image('对照/花摊原机位-首版与重制.jpg',880)
 p.add('<p>街上的行人按距离使用不同精度的模型。近处可以转动视角，远处会重复使用脸型。自由行走时如果贴得太近，可能看到衣袖和货担相互穿过。</p>',
       '<h1>早期版本｜首版录制、三项原始工程与试镜</h1>',
       '<p>下方保留改脸前的两次交付，方便对照。要看《听见错音》和《日蚀线》的独立长版，可按作品名从目录进入。</p>')
 p.do()
if __name__=='__main__':retake()

