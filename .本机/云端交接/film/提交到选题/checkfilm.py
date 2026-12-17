from post import *
import tempfile
def verifyfilm(n):
 d=rd('写后'+n)['data']['document']; s=section(n,d['content'])
 src=getsrc(s,n)
 assert src['token'] and src['size']==str(Path(n+'.mp4').stat().st_size)
 orig=getsrc(rd('放映室')['data']['document']['content'],n)
 print(n,'独立的附件',src['token']!=orig['token'],flush=True)
 with tempfile.TemporaryDirectory(dir='.',prefix='核对'+n+'-') as tmp:
  dest=Path(tmp)/'copy.mp4'
  for k in range(2):
   try:
    cli(['docs','+media-download','--as','user','--token',src['token'],'--output','./'+str(dest)],timeout=405)
    break
   except Exception:
    if k==1:raise
    time.sleep(3)
    dest=Path(tmp)/'retry.mp4'
  assert dest.stat().st_size==int(src['size'])
  sig=sha(dest)
  assert sig==sha(n+'.mp4')==rd('../roundtrip')[names[n]]['sha256']
  summary=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,duration','-of','json',str(dest)],text=True))
  assert len(summary['streams'])==2
  print(n,'原表云端回下载一致',clean(summary),flush=True)
  save('原表附件校验'+n,dict(name=names[n],rev=d['revision_id'],hash=sig,asset=fingerprint(src['token']),video=summary,size=dest.stat().st_size))
  p=sp.run(['ffmpeg','-nostdin','-loglevel','error','-xerror','-threads','3','-i',str(dest),'-map','0:v','-map','0:a','-f','null','-'],capture_output=True,text=True,timeout=300)
  assert p.returncode==0 and not p.stderr,p.stderr[:200]
  print(n,'全片视音频解码正常',flush=True)
  save('解码'+n,dict(hash=sig,ok=True))
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:
  fs=[pool.submit(verifyfilm,n) for n in sys.argv[1:]]
  for f in fs:f.result()
