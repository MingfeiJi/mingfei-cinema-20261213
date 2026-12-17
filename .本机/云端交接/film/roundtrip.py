"""对新上传的附件逐个回读原文件并与交付端逐字节核对。每次只保留一个临时副本。"""
from assets import *
import tempfile,hashlib
report=D/'roundtrip.json'
def digest(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  while True:
   b=f.read(1024*1024)
   if not b:break
   h.update(b)
 return h.hexdigest()
def probe(labels):
 rev,x=fresh('asset-check-'+time.strftime('%m%d-%H%M%S')+'-'+str(os.getpid()))
 receipts=json.loads(report.read_text()) if report.exists() else {}
 for label in labels:
  xml=Path(label+'.xml').read_text()
  for file,name in re.findall('<source path="@(.*?)" name="(.*?)"',xml):
   name=html.unescape(name)
   v=ftag(name,x)
   assert v,(name,'未找到')
   token=re.search('token="([^"]*)"',v[0])[1]
   src=Path(file)
   size=src.stat().st_size
   assert str(size) in v[0]
   code=digest(src)
   who=hashlib.sha256(token.encode()).hexdigest()
   rec=dict(size=size,sha256=code,id_digest=who)
   if receipts.get(name)==rec:
    print('已核',name,flush=True);continue
   with tempfile.TemporaryDirectory(dir=D,prefix='restore-') as tmp:
    output=(Path(tmp)/('check'+src.suffix)).relative_to(D)
    cmd=['lark-cli','docs','+media-download','--as','user','--token',token,'--output','./'+str(output)]
    print('回读',name,size,flush=True)
    response=sp.run(cmd,capture_output=True,text=True)
    if response.returncode:
     err=(response.stderr+response.stdout).replace(token,'[文件]');print(err[:385],flush=True)
     continue
    paths=list(Path(tmp).glob('check*'))
    if not paths:raise RuntimeError('下载返回未写入 '+name)
    assert len(paths)==1 and paths[0].stat().st_size==size and code==digest(paths[0]),name
   import fcntl
   with (D/'.回执锁').open('a')as mutex:
    fcntl.flock(mutex,fcntl.LOCK_EX)
    receipts=json.loads(report.read_text())if report.exists() else {}
    receipts[name]=rec
    swap=report.with_suffix('.tmp-'+str(os.getpid()))
    swap.write_text(json.dumps(receipts,ensure_ascii=False,indent=1));os.replace(swap,report)
    fcntl.flock(mutex,fcntl.LOCK_UN)
   print('服务端原件一致',name,flush=True)
if __name__=='__main__':probe(sys.argv[1:])

