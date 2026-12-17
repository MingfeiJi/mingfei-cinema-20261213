"""从白名单整理展映工程与取片清单，在新位置重新开片。"""
from pathlib import Path
import sys,shutil,subprocess as sp,tempfile,os,time,re,json,zipfile,csv,hashlib
D=Path(__file__).resolve().parent;S=D.parent
dest='三作大屏与手机完整工程'
def load(p):return json.loads(p.read_text())
def write(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=1))
def hashio(f):
 h=hashlib.sha256()
 for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def sha(p):
 with p.open('rb') as f:return hashio(f)
def contents():
 ext=set()
 for s in ('一声千里','04-行舟','08-听见错音','08-手机盲听','08-琴谱大屏','09-手机取景','09-冰环大屏','09-日蚀线','放映海报'):
  for f in (S/s).rglob('*'):
   if not f.is_file():continue
   parts=f.relative_to(S).parts
   if any(t.startswith('.') or t in ('__pycache__','试片','琴谱测试.jpg','work') for t in parts):continue
   if f.suffix in ('.log','.pyc','.blend1'):continue
   if '重剪-' in f.name or f.name.startswith('重录') or f.name.startswith('重拍.'):continue
   assert not f.is_symlink(),f
   ext.add(str(f.relative_to(S)))
 ext.update(['大屏放映.html','发布文案.txt','取片清单.json'])
 return sorted(ext)
def prepare():
 out=S/'取片清单.json'
 q=load(D/'片单.json')
 record=dict(project='一声千里',recommended='一声千里/一声千里-4K.mp4',phone='一声千里/一声千里-竖屏.mp4',player='大屏放映.html',press='发布文案.txt',cover='一声千里/封面.jpg',playerKeys={'1–5':'选择作品','Space':'播放或暂停','H':'隐藏或恢复界面','B':'按当前时间切换版本','F':'全屏','V':'切换横竖屏','← →':'暂停并逐帧','Esc':'退出全屏或恢复界面'},files=[],opening='大屏放映.html?film=show&h=1&t=0.04',interactive='08-听见错音/index.html',speaking={'video':'一声千里/一声千里-配解说.mp4','bed':'一声千里/声音/一声千里-解说底乐.wav','copy':'一声千里/解说示例.srt','tip':'6 段解说时间内贴近人声的音量已收低，尚未配人声。底片已有底乐，使用单独音轨前先静音。'},credits={'piano':'Salamander Grand Piano v3 · Alexander Holm · CC BY 3.0 · edited, arranged, pitch-shifted and mixed','source':'https://github.com/sfzinstruments/SalamanderGrandPiano','license':'https://creativecommons.org/licenses/by/3.0/','team':'《听见错音》由可达鸭和鸣飞共同选题','AI':'角色与画面设定、远景、手卷和题字由 imagegen 辅助。女声与伴奏由 ACE-Step 合成。','guide':'发布文案.txt'},edit={'cuts':'一声千里/剪点.csv','original':'一声千里/声音/一声千里.wav','stems':['一声千里/声音/分轨/'+x for x in load(S/'一声千里/声音/分轨验证.json')['分轨']],'timing':'所有分轨从零秒开始，24 位，48 kHz 立体声','notes':'一声千里/验收.md','compare':'08-听见错音/验收.md','vertical':'08-手机盲听/验收.md','space':'09-日蚀线/验收.md'})
 c=contents()
 for t in q:
  poster='放映海报/'+t['pic']+'.jpg';assert poster in c
  for k in ('main','alt','phone'):
   if k not in t:continue
   f=S/t[k];assert t[k] in c and f.is_file() and not f.is_symlink()
   x=loadinfo(f);v,a=x['streams']
   assert v['codec_name']=='h264' and (a['codec_name'],a['channels'])==('aac',2)
   assert int(v['nb_frames'])==t['frames'] and v['avg_frame_rate']==str(t['fps'])+'/1'
   assert abs(float(a['duration'])-t['frames']/t['fps'])<.032
   with f.open('rb') as fp:
    h=fp.read(2**20);assert 0<h.find(b'moov')<h.find(b'mdat'),f
   ident=t['key'];alt=k=='alt';vertical=k=='phone'
   player=record['player']+'?film='+ident+('&v=phone' if vertical else '&v=alt' if alt else '')
   s=[{'t':j,'title':w,'cue':player+'&h=1&t='+str(j)} for j,w in t['cues']]
   item=dict(key=ident,version='竖屏' if vertical else t['other'] if alt else t['size'],title=t['name'],file=t[k],bytes=f.stat().st_size,poster=('一声千里/封面-竖屏.jpg' if ident=='show' and vertical else '放映海报/竖屏海棠.jpg' if vertical else poster),sha256=sha(f),player=player,width=v['width'],height=v['height'],fps=t['fps'],frames=t['frames'],seconds=round(t['frames']/t['fps'],5),audioHz=int(a['sample_rate']),tip=t['phoneHint'] if vertical else t['altHint'] if alt else t['hint'],cues=s)
   if k=='main' and ident in ('show','keys','orbit','guess'):
    p,b={'show':('一声千里/母片核对.json','校验和'),'keys':('08-琴谱大屏/琴键核对.json','SHA256'),'orbit':('09-冰环大屏/满幅检查.json','SHA256'),'guess':('08-手机盲听/src/verification.json','movieSHA256')}[ident]
    assert load(S/p)[b]==item['sha256'],p
   if alt and ident=='show':assert load(S/'一声千里/解说核对.json')['校验和']==item['sha256']
   if vertical and ident=='show':assert load(S/'一声千里/竖屏核对.json')['校验和']==item['sha256']
   assert item['poster'] in c
   record['files'].append(item)
 assert len(record['files'])==11
 identity=load(S/'一声千里/片头/片头核对.json')
 assert len(identity['片头'])==2 and identity['两条片的音轨相同']
 record['opening']={'seconds':3,'audio':'一声千里/片头/抬眸.wav','use':'可独立剪入片头，或仅取封面。联映原片未包含这三秒。','takes':[]}
 for im in identity['片头']:
  fn='一声千里/片头/'+im['名称'];poster='一声千里/片头/'+im['封面']
  assert fn in c and poster in c and record['opening']['audio'] in c
  assert sha(S/fn)==im['SHA256'] and sha(S/poster)==im['封面SHA256']
  record['opening']['takes'].append(dict(file=fn,poster=poster,sha256=im['SHA256'],width=im['宽度'],height=im['高度'],fps=24,frames=72))
 for key in ['recommended','player','press','cover','interactive']:assert record[key] in c
 for key in ['cuts','original','notes','compare','vertical','space']:assert record['edit'][key] in c
 assert all(t in c for t in record['edit']['stems'])
 for key in ['video','bed','copy']:assert record['speaking'][key] in c
 write(out,record)
 print('取片清单',len(record['files']),flush=True)
def loadinfo(f):return json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams','-show_format',f]))
def package():
 files=contents()
 assert all((S/x).stat().st_size>0 for x in files),[x for x in files if not (S/x).stat().st_size]
 assert len([o for o in files if o.endswith('.mp4')])==16
 assert len([o for o in files if o.endswith('验收.md')])==4
 assert '08-听见错音/src/samples.zip' in files
 need=sum((S/k).stat().st_size for k in files)
 print('待打包',need,len(files),flush=True)
 if '--list' in sys.argv:return
 assert shutil.disk_usage(S).free-need>4*2**30
 tmp=S/(dest+'.partial')
 final=S/(dest+'.zip')
 receipt={}
 with zipfile.ZipFile(tmp,'w',allowZip64=True) as z:
  for k in files:
   f=S/k
   assert not f.is_symlink() and not k.startswith('.') and not '..' in Path(k).parts
   if f.suffix in ('.md','.txt','.json','.py','.cjs','.js','.csv','.cpp','.mm','.metal','.html'):
    text=f.read_text()
    assert not re.search(r'(/Users/|/private/var|Bearer [A-Za-z0-9_\-]{8,}|sk-\w{16,}|https?://[a-z0-9.]+\.feishu\.cn/)',text),k
   store=f.suffix in ('.mp4','.m4a','.jpg','.gz','.zip','.png')
   z.write(f,dest+'/'+k,compress_type=zipfile.ZIP_STORED if store else zipfile.ZIP_DEFLATED,compresslevel=None if store else 3)
   receipt[k]=sha(f)
  z.writestr(dest+'/SHA256SUMS.txt',''.join(v+'  '+k+'\n' for k,v in receipt.items()),compress_type=zipfile.ZIP_DEFLATED)
 with zipfile.ZipFile(tmp,'r') as z:
  assert len(z.namelist())==len(receipt)+1
  for path,code in receipt.items():
   with z.open(dest+'/'+path) as fp:assert hashio(fp)==code,path
 tmp.replace(final)
 write(D/'打包结果.json',dict(bytes=final.stat().st_size,name=final.name,sha256=sha(final),files=len(receipt)))
 print('打包完成',final.stat().st_size,flush=True)
def verify():
 data=load(D/'打包结果.json')
 pkg=S/data['name']
 assert data['bytes']==pkg.stat().st_size and data['sha256']==sha(pkg)
 assert shutil.disk_usage(D).free-data['bytes']>3*2**30
 with tempfile.TemporaryDirectory(dir=D,prefix='影厅-') as temp:
  base=Path(temp)/dest
  with zipfile.ZipFile(pkg) as z:
   assert all(k.startswith(dest+'/') and '..' not in Path(k).parts for k in z.namelist());z.extractall(temp)
  ledger=(base/'SHA256SUMS.txt').read_text().splitlines()
  assert len(ledger)==data['files']
  for h in ledger:
   sig,path=h.split('  ',1)
   assert sha(base/path)==sig,path
  take=load(base/'取片清单.json')
  for m in take['files']:assert sha(base/m['file'])==m['sha256']
  for md in base.rglob('验收.md'):
   for link in re.findall(r'\]\(([^)]+)\)',md.read_text()):
    if link.startswith(('https://','http://')):continue
    destfile=(md.parent/link).resolve()
    assert destfile.is_file() and base in destfile.parents,(md,link)
  print('解压核验',len(ledger),'项',flush=True)
  sp.run([sys.executable,D/'影院检查.py'],env=dict(os.environ,THEATRE=str(base)),check=True)
  sp.run([sys.executable,'检查片头.py'],cwd=base/'一声千里/片头',check=True)
  sp.run([sys.executable,'敲玉.py'],cwd=base/'一声千里/片头',check=True)
  assert sha(base/take['opening']['audio'])==sha(S/take['opening']['audio'])
  sp.run([sys.executable,'出片.py','看样'],cwd=base/'一声千里',check=True)
  shutil.copyfile(base/'一声千里/全片试镜.jpg',D/'解压后试镜.jpg')
  sp.run([sys.executable,'再拍.py','试片'],cwd=base/'09-冰环大屏',check=True)
  sp.run([sys.executable,'再录.py','试片'],cwd=base/'08-琴谱大屏',check=True)
  sp.run([sys.executable,'声音设计.py'],cwd=base/'一声千里',check=True)
  assert sha(base/take['edit']['original'])==sha(S/take['edit']['original'])
  for k in take['edit']['stems']:assert sha(base/k)==sha(S/k)
  data.update(dict(verified=True,网页检查=31,原件=11,三项试看=True,母带四轨复现=True,两版片头和原声核对=True))
  write(D/'整包核对.json',data);print(data,flush=True)
if __name__=='__main__':
 if '清单' in sys.argv:prepare()
 if '打包' in sys.argv:package()
 if '核对' in sys.argv:verify()
