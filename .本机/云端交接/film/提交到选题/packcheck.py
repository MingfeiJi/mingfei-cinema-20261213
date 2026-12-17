from addpacks import *
import tempfile
def confirmfile(n,f,revision,meta):
 fname=f.name
 assert meta.get('token') and f.stat().st_size==int(meta.get('size','0'))
 typ='PDF' if fname.endswith('.pdf') else 'ZIP'
 digest=sha(f)
 receipt='补交/回读校验'+n+typ
 local=fingerprint(meta['token'])
 if Path(receipt+'.json').is_file() and rd(receipt).get('tokenDigest')==local and rd(receipt).get('sha256')==digest:
  print('确认',n,typ,'回执已匹配',flush=True);return
 print(n,typ,'开始从选题文档回读文件',time.strftime('%T'),flush=True)
 for attempt in range(3):
  try:
   with tempfile.TemporaryDirectory(dir=out,prefix='取回'+n+typ)as t:
    path=Path(t)/('original'+f.suffix)
    cli(['docs','+media-download','--as','user','--token',meta['token'],'--output','./'+str(path)],timeout=600)
    assert path.stat().st_size==f.stat().st_size and sha(path)==digest
    if typ=='ZIP':
     with ZipFile(path) as z:
      assert z.testzip() is None
      assert any(i.endswith('/验收.md')for i in z.namelist())
      assert hashlib.sha256(z.read(stems[n]+'/'+masters[n])).hexdigest()==rd('../roundtrip')[names[n]]['sha256']
    else:
     a=sp.run(['pdfinfo',str(path)],capture_output=True,text=True,check=True).stdout
     assert re.search('Pages:\\s+(\\d+)',a)[1]=={'04':'3','08':'8','09':'4'}[n]
   save(receipt,dict(name=fname,revision=revision,tokenDigest=local,sha256=digest,size=f.stat().st_size))
   print(n,typ,'文件完全一致',time.strftime('%T'),flush=True);return
  except Exception as e:
   if attempt>=2:raise
   print('将重试',n,typ,type(e),flush=True);time.sleep(5*2**attempt)
def check(once=False):
 pending={(n,t)for n in names for t in ('PDF','ZIP')}
 with cf.ThreadPoolExecutor(4)as pool:
  todo=[]
  for _ in range(45):
   try:d=fetch(base,'补交/最新检查')
   except Exception:time.sleep(10); continue
   for n,t in list(pending):
    f=(pdfile if t=='PDF'else arfile)(n)
    m=ftag(parts(n,d),f.name)
    if m.get('token') and m.get('size')==str(f.stat().st_size):
     todo.append(pool.submit(confirmfile,n,f,d['revision_id'],m))
     pending.remove((n,t))
   if once or not pending:break
   time.sleep(35)
  for q in todo:q.result()
 print('未就绪',sorted(pending))
if __name__=='__main__':check('--once' in sys.argv)
