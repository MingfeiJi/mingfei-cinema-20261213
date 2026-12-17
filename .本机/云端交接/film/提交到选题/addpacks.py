from packs import *
import fcntl
def clockid():return time.strftime('%H%M%S')+'-'+str(time.time_ns())[-6:]
def parts(n,d):
 ss=section(n,d['content'])
 assert names[n] in ss and 'href="'+room+'#'+points[n]+'"' in ss
 assert getsrc(ss,n)['token']==getsrc(rd('补交前原表')['data']['document']['content'],n)['token']
 return ss
def anchorfor(n,ss):
 if n=='08':return re.search(r'<p id="([^"]+)">钢琴采样取自 Alexander Holm',ss)[1]
 return re.search('<figure id="([^"]+)" view-type="Preview"><source [^>]*name="'+re.escape(names[n])+'"',ss)[1]
def ftag(s,name):
 tags=[i for i in re.findall('<source [^>]*>',s) if 'name="'+name+'"' in i]; assert len(tags)<=1
 return dict(re.findall('([a-z-]+)="([^"]*)"',tags[0])) if tags else {}
def upd(n,d,at,xml,kind='下载'):
 label='补交/'+kind+n+clockid()
 Path(label+'.xml').write_text(xml)
 args=['docs','+update','--doc',base,'--as','user','--command','block_insert_after','--block-id',at,'--revision-id',str(d['revision_id']),'--doc-format','xml','--content','-']
 cli(args+['--dry-run'],None,xml)
 print(n,'上传',kind,d['revision_id'],time.strftime('%T'),flush=True)
 try:
  res=cli(args,label,xml,timeout=1080)
  print(n,res.get('result'),clean(res.get('warnings'))[:220],flush=True)
 finally:
  new=fetch(base,'补交/写后'+n+clockid())
  print(n,'回读',clean(parts(n,new).split(names[n])[-1])[:490],flush=True)
 return new
def stage(n,pdf=False):
 f=pdfile(n) if pdf else arfile(n)
 assert f.is_file() and f.stat().st_size>1000
 if not pdf: assert sha(f)==rd('补交/分包校验'+n)['sha256']
 d=fetch(base,'补交/写前'+n+clockid())
 s1=parts(n,d)
 if ftag(s1,f.name):
  print('已在原表',n,f.name);return
 tag=anchorfor(n,s1)
 xml='<figure view-type="Card"><source path="@./'+str(f)+'" name="'+f.name+'"/></figure>'
 res=upd(n,d,tag,xml,'说明文档' if pdf else '工程包')
 got=ftag(parts(n,res),f.name)
 assert got.get('token') and int(got['size'])==f.stat().st_size
 print(n,'附件回读已成功',f.name,f.stat().st_size,time.strftime('%T'),flush=True)
if __name__=='__main__':
 for k in sys.argv[1:]:
  try:
   with (out/'写锁').open('a')as l:
    fcntl.flock(l,fcntl.LOCK_EX);stage(k[:2],k.endswith('pdf'))
  except Exception:traceback.print_exc()
