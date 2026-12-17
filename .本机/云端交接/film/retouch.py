"""仅替换本次新生成并已核对过的单个附件。保留其他块、人工调整和首版附件。"""
from assets import *
import hashlib,time,subprocess
from roundtrip import digest,probe,report
P=Path('/Users/temptrip/Movies/鸣飞放映室-20261213/.本机/收片')
L=P/'待装/一声千里'
T=P/'测试'
local={
 'portal':P/'打开鸣飞放映室.html',
 'kit3':P/'交付/03-花过虹桥-人物建模与音乐制作.zip',
 'kit4':P/'交付/04-花过虹桥-27个双机位场景.zip',
 'bundle':P/'交付/三作大屏与手机完整工程.zip',
 'backstage':P/'成片/花娘-金线开妆.mp4',
 'hero':P/'成片/花过虹桥.mp4',
 'pocket':P/'成片/花过虹桥-十五秒竖屏.mp4',
 'gesture':P/'成片/花娘-转身赠花.mp4',
 'mobile':P/'成片/花过虹桥-竖屏.mp4',
 'process':P/'成片/花娘-从首版到银幕.mp4',
 'hook':P/'成片/花过虹桥-竖屏副歌.mp4',
 'landscape':P/'成片/花过虹桥-十五秒横屏-4K.mp4',
 'first':L/'一声千里-4K.mp4','pair':L/'一声千里-配解说.mp4','phone':L/'一声千里-竖屏.mp4'
}
def refresh(part,dry=False):
 source=local[part]
 shelf={'process':'mobile','gesture':'backstage'}.get(part,part)
 plate=Path(shelf+'.xml')
 old=plate.read_text()
 entries=re.findall('<source path="@(.*?)" name="(.*?)"',old)
 path,n=entries[1 if part in ('process','gesture') else 0];name=html.unescape(n)
 rx=r'<figure\b[^>]*>\s*<source\b[^>]*name="'+re.escape(n)+r'"[^>]*/>\s*</figure>'
 prev=json.loads(report.read_text())[name]
 stamp=part+'-'+time.strftime('%m%d-%H%M%S')
 newhash=digest(source)
 newsize=source.stat().st_size
 assert newsize>(20000 if part=="portal" else 3000000) and abs(prev['size']-newsize)<max(prev['size']*.65,14000000),newsize
 if source.suffix=='.zip':
  lock=T/('已验'+part[-1]+'.json' if part.startswith('kit')else'已验合辑.json')
  assert json.loads(lock.read_text())['sha256']==newhash
 elif part=='portal':
  assert source.suffix=='.html' and '一声千里-幕后/看幕后.html' in source.read_text()
  assert newsize<55000
 else:
  nframes=dict(gesture=168,mobile=2160,process=636,backstage=144,hero=2160,pocket=360,hook=936,landscape=360,first=936,pair=936,phone=936)
  work=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(source)]))['streams']
  assert len(work)==2 and work[1]['codec_name']=='aac' and int(work[0]['nb_frames'])==nframes[part]
  assert work[0]['r_frame_rate']=='24/1'
 local_name='revised-'+part+'-'+newhash[:15]+source.suffix
 ready=Path(local_name)
 if not ready.exists():sp.run(['cp','-c',str(source),str(ready)],check=True)
 assert digest(ready)==newhash
 rev,x=fresh('see-'+stamp)
 found=re.findall(rx,x)
 assert len(found)==1 and x.count('name="'+n+'"')==1,(part,'请检查文件是否仍为上次产物')
 figure=found[0];ids=re.findall(r' id="([^"]+)"',figure)
 m=ftag(name,x)[0]
 match=re.search('token="([^"]+)"',m)
 key=hashlib.sha256(match[1].encode()).hexdigest() if match else None
 size=int(re.search('size="([0-9]+)"',m)[1])
 print('找到',part,name,'版本',rev,'旧',size,'新',newsize,flush=True)
 if prev['id_digest']==key and prev['sha256']==newhash:
  assert size==newsize
  print('云端已校验，跳过',part,flush=True)
  return
 record=Path('record-'+part+'-'+newhash[:15]+'.json')
 ownempty=False
 if key is None and size<=1 and record.is_file():
  last=json.loads(record.read_text())
  if last['sha']==newhash and last['prev']==prev['id_digest']:
   reply=Path(last['tag']+'.result')
   result=json.JSONDecoder().raw_decode(reply.read_text().strip())[0]
   newids=[a['block_id']for a in result.get('data',{}).get('document',{}).get('new_blocks',[])]
   ownempty=(len(ids)==2 and ids[-1] in newids)
  if not ownempty:raise RuntimeError('中断时的新占位未获确认')
  print('此前上传中断，原版本号和本次创建的空文件块已核对，重试',part,flush=True)
 if key!=prev['id_digest'] and not ownempty:
  if not record.exists():raise RuntimeError('保留未识别的人工改动 '+part)
  operation=json.loads(record.read_text())
  assert operation['prev']==prev['id_digest'] and operation['sha']==newhash and size==newsize
  print('恢复上次操作的原件回读',flush=True)
 else:
  assert (ownempty or size==prev['size']) and ids and len(ids)<=2
  assert ' view-type="' in figure
  view=re.search('view-type="([^"]+)"',figure)[1]
  body='<figure view-type="'+view+'"><source path="@./'+local_name+'" name="'+n+'"/></figure>'
  request=Path('sub-'+stamp+'.xml');request.write_text(body)
  args=['lark-cli','docs','+update','--doc',url,'--as','user','--revision-id',str(rev),'--command','block_replace','--block-id',ids[0],'--doc-format','xml','--content','@./'+str(request)]
  valid=sp.run(args+['--dry-run'],capture_output=True,text=True)
  if valid.returncode:raise RuntimeError((valid.stderr+valid.stdout)[:194])
  if dry:return
  if ownempty:Path('before-'+stamp+'-'+record.name).write_text(record.read_text())
  record.write_text(json.dumps(dict(prev=prev['id_digest'],sha=newhash,bytes=newsize,rev=rev,sourceSha=prev['sha256'],tag=stamp)))
  target=sp.run(args,capture_output=True,text=True)
  Path(stamp+'.result').write_text(target.stdout+'\n'+target.stderr)
  afterrev,y=fresh('see-finish-'+stamp)
  assert len(re.findall(rx,y))==1 and y.count('name="'+n+'"')==1,(part,target.returncode)
  miss=(set(re.findall(r' id="([^"]+)"',x))-set(ids))-set(re.findall(r' id="([^"]+)"',y))
  assert not miss,(len(miss),'有其他块变化，需要复核')
  assert tokens(x)-tokens(figure)<=tokens(y) and x.count('<source')==y.count('<source')
  assert y.count('<img')>=x.count('<img')
  q=ftag(name,y)[0]
  if not 'token="' in q:raise RuntimeError('服务端未完成文件绑定，保留对应记录 '+stamp)
  token=re.search('token="([^"]+)"',q)[1]
  assert hashlib.sha256(token.encode()).hexdigest()!=key and 'size="'+str(newsize)+'"'in q,(part,target.returncode)
  assert part!='first' or name in y[:592]
  print('更新完成',afterrev,'其他附件、块和图片全部保留',flush=True)
 if dry:return
 if path!='./'+local_name:
  Path('sub-original-'+stamp+'.xml').write_text(old)
  plate.write_text(old.replace('path="@'+path+'"','path="@./'+local_name+'"',1))
 for i in range(3):
  probe([shelf])
  if json.loads(report.read_text())[name]['sha256']==newhash:break
 assert json.loads(report.read_text())[name]['sha256']==newhash,part
 print('核对已完成',name,flush=True)
if __name__=='__main__':
 for q in sys.argv[1:]:
  if not q.startswith('--'):refresh(q,'--dry'in sys.argv)
