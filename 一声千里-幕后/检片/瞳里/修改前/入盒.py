"""校验两支剪辑、场景和题签。每次只取已选中的文件。"""
from pathlib import Path
import os,subprocess as sp,hashlib,zipfile,datetime,time,sys,re,tempfile,stat,json,shutil,ast
T=Path(__file__).resolve().parent;M=T.parent;O=M.parent
P=O/'.本机/收片'
D=P/'交付'
K=M/'核验';K.mkdir(exist_ok=True)
names=['这一枝不卖','第三声从哪儿来']
def hashStream(s):
 h=hashlib.sha256()
 while True:
  b=s.read(1048576)
  if not b:break
  h.update(b)
 return h.hexdigest()
def sha(f):
 with f.open('rb')as s:return hashStream(s)
def rd(path):return json.loads(path.read_text())
def write(f,d):f.write_text(json.dumps(d,ensure_ascii=False,indent=1))
def clone(a,b,owned=False):
 if b.is_file():
  if sha(a)==sha(b):return
  assert owned and not b.is_symlink() and K in b.parents,'保留已有文件 '+str(b)
 tmp=b.with_name('.待收-'+b.name)
 if tmp.exists():tmp.unlink()
 sp.run(['cp','-c',str(a),str(tmp)],check=True)
 assert sha(tmp)==sha(a)
 tmp.replace(b)
def elapsed(q):
 v=round(q)
 return ('%d 分 %02d 秒'%(v//60,v%60)) if v>=60 else ('%d 秒'%v)
def note():
 ref=rd(T/'建模复核.json');assert ref[0]['核过坐标的画格数']==114
 res=[]
 past=[]
 for f in ['建模复核.json','花雨复开.json']:
  clone(T/f,K/f,True)
 for j,(lab,src,amount,act) in enumerate([('眼睑','网格出片',96,'从面部网格取金线，保留眨眼'),('素胎','白瓷',114,'按同一张脸的三种角度追踪眼、鼻和下巴'),('封面','花雨全',72,'重排视线、光源、落瓣和题签')],1):
  times=re.findall(r'^(?:取形|花雨|补拍) [0-9]+ ([0-9.]+)$',(T/(src+'.log')).read_text(),re.M)
  assert len(times)>=amount,(lab,len(times))
  if lab=='素胎':
   more=re.findall(r'^取形 [0-9]+ ([0-9.]+)$',(T/'瓷瞳.log').read_text(),re.M)
   assert len(more)==26 and len(rd(T/'瓷面核对.json'))==114
   times[-1]=str(float(times[-1])+sum(float(k) for k in more))
   act+='。重算最后一秒的瓷料，另验两帧衔接'
  past.append('| %d　%s | %d 帧 | %s | 本机渲染 | %s |'%(j,lab,amount,elapsed(sum(float(n)for n in times[-amount:])),act))
 for i,nm in enumerate(names):
  for s in ('-封面.json','-核验.json','-时间线.json','-逐帧.csv','-换配音-逐帧.csv'):clone(T/(nm+s),K/(nm+s),True)
  b=rd(K/(nm+'-核验.json'));e=rd(K/(nm+'-时间线.json'));z=rd(K/(nm+'-封面.json'))
  assert e['工程SHA256']==sha(M/(nm+'-剪辑.blend'))
  assert e['画面段']==b['剪辑点'] and min(e['左右相关系数'])>.99
  assert sha(M/'封面'/(nm+'-动态封面.mp4'))==z['文件校验']
  for kind in ('竖版','三比四'):assert z[kind]==sha(M/'封面'/(nm+'-'+kind+'.jpg'))
  for v in b['输出']:
   assert v['完整解码'] and sha(M/v['文件'])==v['SHA256']
  movie=b['输出'][0]
  res.append('- **《%s》**　[解码与混音](核验/%s-核验.json)　·　[剪辑复开](核验/%s-时间线.json)　·　[封面](核验/%s-封面.json)\n  成片 %d 帧，响度 %.1f LUFS，真峰值 %.1f dBTP。剪辑工程里有 %d 段画面、%d 句可独立修改的解说、%d 条声音轨。'%(nm,nm,nm,nm,movie['画格'],movie['响度'],movie['真峰值'],e['画面段'],e['可改解说'],e['音轨']))
  log=(T/('收片-'+('人物'if i==0 else'幕后')+'.log')).read_text()
  times=re.findall('耗时 ([0-9.]+) 秒',log)
  if not times:
   timed=next((p for p in sorted(T.glob('耗时*.json')) if nm in p.stem),None)
   times=[rd(timed)['duration']] if timed else []
  duration=elapsed(float(times[-1])) if times else '未单独计时'
  past.append('| %d　%s | 成片与换声版通过 | %s | 本机合成 | %s |'%((5 if i==0 else 4),nm,duration,('花瓣落水以后，让出整段演唱'if i==0 else'敲船接到钢琴和冰环，保留听辨的停顿')))
 eye=M/'眼里有灯'
 info=rd(eye/'同帧核验.json')
 assert all(info[k]['sha256']==sha(eye/(k+'.mp4')) for k in ['眼里有灯','细节-无字']) and info['两版音轨相同']
 points=rd(T/'眼里有灯/同帧交互.json')
 assert not points['网络'] and not points['错误'] and len(points['播放'])==2 and len(points['视窗'])==6
 clone(T/'眼里有灯/同帧交互.json',K/'同帧交互.json',True)
 took=elapsed((eye/'眼里有灯.mp4').stat().st_mtime-(T/'眼里有灯/取细节.py').stat().st_birthtime)
 past.append('| 6　眼里有灯 | 360 帧 | '+took+' | 本机合成 | 加入眼神与微笑的同帧对照，两条解说片换入精修镜头。 |')
 res.append('- **《眼里有灯》**　[短片和无字版](眼里有灯/同帧核验.json)　·　[六种屏幕的拖动和播放](核验/同帧交互.json)\n  有字与无字两版的解码音轨相同。微笑段放慢到一半，横线两侧的动作与帧号一致。')
 res.append('- [人物场景](核验/建模复核.json)　·　[花雨场景](核验/花雨复开.json)　·　[放映页](核验/两种结尾-离线.json)\n  实测结果保留在「核验」内。轮次表里的三维耗时是各帧计算耗时之和，视频耗时含合成和编码，不含排队。')
 res.append('- 在终端进入这个文件夹，运行 `shasum -a 256 -c SHA256SUMS.txt` 核对所有文件。')
 doc=(T/'版记模板.txt').read_text().replace('@results','\n'.join(res)).replace('@history','\n'.join(sorted(past)))
 assert '@results' not in doc
 output=M/'验收.md'
 known=T/'已写说明.txt'
 if output.exists():assert known.exists() and known.read_text()==sha(output),'说明有新修改'
 output.write_text(doc)
 known.write_text(sha(output))
 print('说明与证据',len(doc),flush=True)
def assets():
 paths={}
 def use(p):
  q=M/p
  name=q.relative_to(M).as_posix()
  assert q.is_file() and q.stat().st_size>12 and not q.is_symlink() and M in q.resolve().parents,name
  assert not name.startswith('.') and '/.' not in name and '..' not in name
  if q.suffix in ['.md','.py','.mm','.html','.txt','.csv','.json','.metal','.sh']:
   src=q.read_text(encoding='utf-8-sig')
   assert not any(s in src for s in ('/Users/temptrip/','YUNWU_API','/private/tmp/','/var/folders/','ou_fe0','feishu.cn/docx')) and '\x00' not in src,name
   if q.suffix=='.py':ast.parse(src)
  paths[name]=q
 for s in ('验收.md','看幕后.html','发布文案.txt','眨眼.mp4','眨眼.blend','取形.mp4','取形.blend'):use(s)
 for nm in names:
  for suff in ['.mp4','-换配音.mp4','.srt','-解说.srt','-剪辑点.csv','-剪辑.blend']:use(nm+suff)
  for suff in ['-竖版.jpg','-三比四.jpg','-动态封面.mp4']:use('封面/'+nm+suff)
  for suff in ['-逐帧.csv','-换配音-逐帧.csv','-核验.json','-封面.json','-时间线.json']:use('核验/'+nm+suff)
 for rep in ['建模复核.json','花雨复开.json','两种结尾-离线.json']:use('核验/'+rep)
 for s in ['花雨.blend','底片/花雨.mp4','底片/仰望.mp4','底片/花雨.wav','底片/星河.wav']:use('封面/'+s)
 use('核验/同帧交互.json')
 for name in ('眼里有灯.mp4','细节-无字.mp4','同帧对照.html','窗光.jpg','重出.py','题字.mm','同帧核验.json'):use('眼里有灯/'+name)
 for part in ('声音','画面'):
  for f in sorted((M/part).rglob('*')):
   if f.suffix in ('.jpg','.wav') and not f.name.startswith('.'):use(f)
 assert sum(n.startswith('声音/录音/')for n in paths)==14
 for name in ('人物混音.py 剪辑.py 取形.py 取形坐标.json 旁白.py 混音.py 眨眼.py 眨眼出片.sh 补拍.sh 解说时间.json 镜内字.mm 重剪.py 拆解说.py 花雨.py 花雨配乐.py 星河底片.py 题签.py 题签.mm 题签.metal').split():use('制作/'+name)
 for src in re.findall(r'\]\(([^)]+)\)',(M/'验收.md').read_text()):
  if not src.startswith('https:'):assert src in paths,src
 return paths
def report():
 summary=rd(T/'两种结尾-离线.json')
 assert not summary['只看排版'] and len(summary['跳转'])==40 and not(summary['网络']or summary['报错'])
 assert len(summary['封面与模型'])==10 and len(summary['切换'])==4
 clone(T/'两种结尾-离线.json',K/'两种结尾-离线.json',True)
def verify_archive(zipfilep,records,paths):
 with zipfile.ZipFile(zipfilep)as z:
  assert len(records)==len(z.infolist()) and len(set(z.namelist()))==len(records)
  for name,checksum in records.items():
   member=M.name+'/'+name
   with z.open(member,'r')as f:assert hashStream(f)==checksum,name
   info=z.getinfo(member)
   assert info.file_size==paths[name].stat().st_size and not stat.S_ISLNK(info.external_attr>>16)
   assert not info.flag_bits&1
 print('文件复读',len(records),flush=True)
def bundle():
 report()
 paths=assets()
 hashes={n:sha(paths[n])for n in sorted(paths)}
 index=M/'SHA256SUMS.txt'
 text=''.join(v+'  '+k+'\n' for k,v in hashes.items())
 if index.exists()and index.read_text()!=text:
  backup=T/('原清单-'+sha(index)[:9]+'.txt');clone(index,backup)
 index.write_text(text)
 paths[index.name]=index;hashes[index.name]=sha(index)
 zpath=D/(M.name+'.zip');building=T/(M.name+'.zip.partial')
 if not zpath.is_file():
  assert shutil.disk_usage(D).free>sum(p.stat().st_size for p in paths.values())+2900000000
  with zipfile.ZipFile(building,'w',allowZip64=True)as z:
   for rel,path in sorted(paths.items()):
    plain=path.suffix in ('.jpg','.mp4','.blend','.png')
    z.write(path,M.name+'/'+rel,compress_type=(zipfile.ZIP_STORED if plain else zipfile.ZIP_DEFLATED),compresslevel=(None if plain else 3))
  verify_archive(building,hashes,paths)
  building.replace(zpath)
 else:verify_archive(zpath,hashes,paths)
 ident=sha(zpath)
 print('归档',len(paths),zpath.stat().st_size,ident[:12],flush=True)
 write(T/'待验幕后.json',dict(bytes=zpath.stat().st_size,sha256=ident,files=len(paths),films={n:hashes[n+'.mp4']for n in names},edits={n:hashes[n+'-剪辑.blend']for n in names},offline=False))
def consume():
 receipt=rd(T/'待验幕后.json')
 zpath=D/(M.name+'.zip')
 ident=sha(zpath)
 assert receipt['sha256']==ident
 with tempfile.TemporaryDirectory(prefix='重开',dir=T)as tmp:
  folder=Path(tmp)
  with zipfile.ZipFile(zpath)as z:z.extractall(folder)
  film=folder/M.name
  assert len([t for t in film.rglob('*') if t.is_file()])==receipt['files']
  sp.run(['shasum','-a','256','-c','SHA256SUMS.txt'],cwd=film,check=True,stdout=sp.DEVNULL)
  print('解压与校验通过',flush=True)
  sp.run(['python3','-u',T/'放映验证.py'],cwd=film,env=dict(os.environ,MOVIE_ROOT=str(film)),check=True)
  sp.run(['python3','-u',T/'眼里有灯/放映检查.py',film],cwd=film,check=True)
  blender='/Applications/Blender.app/Contents/MacOS/Blender'
  for i,nm in enumerate(names):
   sp.run([blender,'--background','--factory-startup','-t','3','--python-exit-code','1','--python',film/'制作/重剪.py','--','联映' if i else '人物','复开','听音'],cwd=film,check=True)
   copied=film/'检片/时间线对照.py';shutil.copyfile(T/'时间线对照.py',copied)
   sp.run(['python3','-u',copied,'联映'if i else'人物'],cwd=film,check=True)
   check=rd(film/('检片/'+nm+'-时间线.json'))
   assert check['工程SHA256']==receipt['edits'][nm] and check['音轨混合样本数']>=check['画格']*2000
   verifyFile=film/(nm+'.mp4')
   assert sha(verifyFile)==receipt['films'][nm]
  sp.run(['shasum','-a','256','-c','SHA256SUMS.txt'],cwd=film,check=True,stdout=sp.DEVNULL)
 receipt['offline']=True
 clone(zpath,O/'压缩包'/zpath.name)
 write(P/'测试/已验幕后.json',receipt)
 print('重开成功',zpath.name,receipt['files'],receipt['bytes'],ident[:19],flush=True)
if __name__=='__main__':
 for label in sys.argv[1:]:
  if label=='说明':note()
  elif label=='网页':sp.run(['python3','-u',T/'放映验证.py'],cwd=M,check=True)
  elif label=='打包':bundle()
  elif label=='复验':consume()
  else:raise ValueError(label)
