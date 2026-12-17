"""只在上传失败、刚建的块被清掉时，按同一份记录把刚才的媒体插回原位。
核对删除前后的修订版本，保护前后相邻的正文、全部旧附件与图片。"""
from retouch import *
def restore(part):
 source=local[part];sha=digest(source)
 log=Path('record-'+part+'-'+sha[:15]+'.json')
 rec=json.loads(log.read_text());tag=rec['tag']
 assert rec['sha']==sha and rec['bytes']==source.stat().st_size
 main=Path('sub-'+tag+'.xml')
 xml=main.read_text()
 nm=html.unescape(re.search(' name="([^"]+)"',xml)[1])
 assert digest(Path(re.search('path="@(.*?)"',xml)[1]))==sha
 orig=json.loads(Path('see-'+tag+'.json').read_text())['data']['document']
 result=json.JSONDecoder().raw_decode(Path(tag+'.result').read_text().lstrip())[0]
 assert not result.get('ok') and 'upload_failed' in json.dumps(result) and 'succeeded'in json.dumps(result)
 x=orig['content'];assert orig['revision_id']==rec['rev'] and x.count(nm)==1
 fig=re.search('<figure[^>]*>\\s*<source[^>]*name="'+re.escape(html.escape(nm,quote=True))+'"[^>]*/>\\s*</figure>',x)
 assert fig and hashlib.sha256(re.search('token="([^"]+)"',fig[0])[1].encode()).hexdigest()==rec['prev']
 ids=lambda text:set(re.findall(' id="([^"]+)"',text))
 was=x[:fig.start()];after=x[fig.end():]
 lead=part=='first' and re.fullmatch(r'<title\b.*?</title>\s*',was,re.S)
 if lead:
  anchorID='0';left=was
 else:
  neighbor=list(re.finditer('<(p|h[1-6]|figure|img) id="([^"]+)"',was))[-1]
  anchorID=neighbor[2];left=was[neighbor.start():]
  assert re.search(r'(</(p|h[1-6]|figure)>|<img\b[^>]*?/>)\s*$',was)
 for attempt in range(3):
  stamp='补入-'+part+'-'+time.strftime('%m%d-%H%M%S')+'-'+str(attempt)
  rev,y=fresh(stamp+'-前')
  if ftag(nm,y):return refresh(part)
  assert ids(x)-ids(y)==ids(fig[0]) and tokens(x)-tokens(fig[0])<=tokens(y)
  assert left+after[:37] in y
  cmd=['lark-cli','docs','+update','--doc',url,'--as','user','--revision-id',str(rev),'--command','block_insert_after','--block-id',anchorID,'--doc-format','xml','--content','@./'+str(main)]
  trial=sp.run(cmd+['--dry-run'],capture_output=True,text=True)
  assert trial.returncode==0
  print('确认重传',part,rev,nm,attempt+1,flush=True)
  ans=sp.run(cmd,capture_output=True,text=True)
  Path(stamp+'.result').write_text(ans.stdout+'\n'+ans.stderr)
  r,z=fresh(stamp+'-后')
  assert tokens(y)<=tokens(z) and ids(y)<=ids(z)
  print('修订',r,ans.returncode,z.count(nm),flush=True)
  if ftag(nm,z):
   assert z.count(nm)==1 and z.index(left)<z.index(nm)<z.index(after[:37])
   if 'token=' not in ftag(nm,z)[0]:raise RuntimeError('未完成绑定 '+stamp)
   assert 'size="'+str(rec['bytes'])+'"'in ftag(nm,z)[0]
   return refresh(part)
 raise RuntimeError('文件仍未成功传入')
if __name__=='__main__':restore(sys.argv[1])
