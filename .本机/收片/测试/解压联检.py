"""把四个正式包解压到互不依赖的新位置。验证快捷入口、交付清单、资源路径和两套剪辑时间线。"""
from 打包 import H,names,filehash
from pathlib import Path
import os,sys,tempfile,subprocess as sp,json,zipfile,shutil,hashlib,re
from playwright.sync_api import sync_playwright
T=H/'测试'
vse="""
from pathlib import Path
import bpy,sys,os,collections,hashlib
args=sys.argv[sys.argv.index('--')+1:]
for f in args:
 root=Path(f).resolve().parent.parent
 bpy.ops.wm.open_mainfile(filepath=f,load_ui=True,use_scripts=False)
 sc=bpy.context.scene
 r=sc.render
 assert sc.frame_start==1 and sc.frame_end==2160 and r.fps==24
 width,height=r.resolution_x,r.resolution_y
 assert (width,height)==((1080,1920) if '竖屏' in f else (1920,1080))
 series=list(sc.sequence_editor.strips)
 counts=collections.Counter(st.type for st in series)
 assert counts==dict(TEXT=21,MOVIE=27,SOUND=4),counts
 for s in series:
  if s.type not in ('MOVIE','SOUND'):continue
  z=s.filepath if s.type=='MOVIE' else s.sound.filepath
  item=Path(bpy.path.abspath(z)).resolve()
  assert item.is_file() and root in item.parents and z.startswith('//'),(z,item)
 assert len(sc.timeline_markers)==27
 if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='IMAGE'
 r.image_settings.file_format='PNG'
 for frame in [397,766,1517,1689]:
  sc.frame_set(frame)
  dest=root.parent/(Path(f).stem+'-'+str(frame)+'.png')
  r.filepath=str(dest)
  bpy.ops.render.render(write_still=True)
  assert dest.stat().st_size>120000
 print('移动后复开并且试片通过',Path(f).name,dict(counts),flush=True)
"""
def validate():
 rec=[json.loads((T/('已验%d.json'%i)).read_text()) for i in range(1,5)]
 out=Path(os.getenv('VALIDATE_ROOT','/Users/temptrip/Movies/鸣飞放映室-20261213')).resolve()
 old=shutil.disk_usage(out).free
 assert old>int(2.1*2**30)  # 下方是克隆已验目录。仅新编码、试片和解码缓存占用物理空间。
 with tempfile.TemporaryDirectory(dir=out/'.本机',prefix='取片试机-') as folder:
  d=Path(folder)
  result={'包':{},'逐一载入':[],'网络':[],'操作异常':[]}
  for i,r in enumerate(rec,1):
   z=out/'压缩包'/r['name']
   with z.open('rb') as blob:assert filehash(blob)==r['sha256'],z
   with zipfile.ZipFile(z) as pack:
    for k in pack.namelist():assert k.startswith(names[i]+'/') and '..' not in Path(k).parts
    # 原包已解压并校验，下次使用本机独立的写时拷贝，防止云盘临时移除镜头。
    assert pack.testzip()==None
    for k in pack.namelist():
     source=out/k
     assert source.is_file() and not source.is_symlink() and source.stat().st_size==pack.getinfo(k).file_size,k
    assert pack.read(names[i]+'/SHA256SUMS.txt')==(out/names[i]/'SHA256SUMS.txt').read_bytes()
    sp.run(['cp','-cR',str(out/names[i]),str(d/names[i])],check=True)
   root=d/names[i]
   sums=(root/'SHA256SUMS.txt').read_text().strip().splitlines()
   assert len(sums)==r['files']
   for row in sums:
    sha,path=row.split('  ',1)
    with (root/path).open('rb') as fp:assert filehash(fp)==sha,path
   print('解压逐个校验',names[i],len(sums),flush=True)
   result['包'][names[i]]=r
  one,two,three,four=[d/names[i] for i in range(1,5)]
  la=json.loads((one/'发布/取片清单.json').read_text())
  for row in la['files']:
   root=d/la['packs'][row['kit']]
   with (root/row['file']).open('rb') as g:assert filehash(g)==row['sha256'],row
  for k in la['shots']:
   assert (two/k['wide']).is_file() and (two/k['tall']).is_file() and (four/k['scene04']).is_file()
  for k in la['narration']['files'].values():
   with (two/k['file']).open('rb') as z:assert filehash(z)==k['sha256']
  for path in re.findall(r'\]\(([^)]+)\)',(one/'验收.md').read_text()):
   assert path.startswith('https://') or (one/path).is_file(),path
  with sync_playwright() as pw:
   b=pw.chromium.launch(channel='chrome',headless=True,args=['--mute-audio','--disable-extensions'])
   p=b.new_page(viewport={'width':1432,'height':928},offline=True)
   p.on('pageerror',lambda e:result['操作异常'].append(str(e)))
   p.on('request',lambda r:result['网络'].append(r.url) if r.url.startswith(('http:','https:')) else None)
   p.set_default_timeout(45000)
   for cue in la['capture']['screenCues']:
    url=cue['player'];q=float(url.rsplit('=',1)[1])
    page,params=url.split('?',1)
    p.goto((one/page).as_uri()+'?'+params,wait_until='domcontentloaded')
    p.wait_for_function('player.readyState>=2&&!player.seeking&&Math.abs(player.currentTime-'+str(q)+')<0.1')
    v=p.evaluate("[chosen[0], player.videoWidth,player.videoHeight,player.currentTime,player.duration,get('take').download]")
    assert v[0]==params.split('&')[0].split('=')[1] and max(v[1],v[2]) in (1920,3840),v
    assert ('4K' not in cue['tip'] or v[1]==3840)
    result['逐一载入'].append(v)
   duo=la['capture']['beforeAfter']
   with (one/duo['stack']).open('rb') as rr:assert filehash(rr)==duo['stackSha256']
   for preset in duo['presets']:
    p.goto((one/duo['viewer']).as_uri()+preset,wait_until='domcontentloaded')
    p.wait_for_function("ready&&m.readyState>=2&&!m.seeking")
    if preset.startswith('?focus='):
     assert p.evaluate("paired&&look===q.get('focus')&&m.videoHeight===2160")
    else:
     p.wait_for_function("clean&&frame>=55&&wipe===0")
   result['街角入口']=len(duo['presets'])
   p.goto((one/'群像/index.html').as_uri())
   p.wait_for_function("document.images.length>2&&Array.from(document.images).filter(i=>i.complete&&i.naturalWidth>100).length>1")
   p.keyboard.press('h');p.keyboard.press('h')
   for site in (four,two/'剪辑'):
    p.goto((site/'选镜头.html').as_uri()+'#20')
    p.wait_for_function('isScene?still.complete&&still.naturalWidth>300:movie.readyState>=2&&movie.videoWidth>400')
    z=p.locator('#go').get_attribute('href')
    assert '20-' in z and (site/z).is_file(),z
   b.close()
  assert not result['网络'] and not result['操作异常']
  print('独立导航、选镜、取片',len(result['逐一载入']),flush=True)
  op=d/'可移植性.py';op.write_text(vse)
  sp.run(['bash','batch.sh',op,two/la['edit']['landscapeProject'],two/la['edit']['portraitProject']],cwd=two/'制作',check=True,env=dict(os.environ,THREADS='3'))
  for p in d.glob('*.png'):shutil.copyfile(p,T/('解压-'+p.name))
  result['时间线复开']=len(list(d.glob('*.png')))
  assert result['时间线复开']==8
  # 上面的复开和浏览只用原包。若要试重新印片，再接回工作盘保留的相机原始画格。
  if '--conform' in sys.argv:
   (four/'竖帧').symlink_to(H/'竖帧',target_is_directory=True)
   sp.run([sys.executable,'制作/合成交付版.py','副歌'],cwd=two,check=True)
   root=next(two.glob('重合成-副歌-*'))
   r=root/'成片/花过虹桥-竖屏副歌.mp4'
   s=one/'成片'/r.name
   assert r.with_suffix('.srt').read_text()==s.with_suffix('.srt').read_text()
   def avhash(f):
    return sp.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(f),'-map','0','-c','copy','-f','hash','-hash','sha256','-']).decode().strip()
   result['副歌音画流']=avhash(r)
   assert result['副歌音画流']==avhash(s)
   print('用打包脚本重新合成副歌，音画流与字幕一致',flush=True)
   sp.run([sys.executable,'制作/人物特写.py'],cwd=two,check=True)
   film=next((two/'成片').glob('画里卖花人-近看-*.mp4'))
   result['画里卖花人音画流']=avhash(film)
   assert result['画里卖花人音画流']==avhash(one/'成片/花娘-从首版到银幕.mp4')
   print('用交付版 02 和 03 原始内容重新导出画里卖花人，音画流一致',flush=True)
  (T/'移机核验.json').write_text(json.dumps(result,ensure_ascii=False,indent=1))
  print('解压联检通过',flush=True)
if __name__=='__main__':validate()

