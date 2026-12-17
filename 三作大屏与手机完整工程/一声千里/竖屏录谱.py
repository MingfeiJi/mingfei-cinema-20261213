"""沿用手机盲听的音符形状与琴键，跟随联映的 13 次起音重排为 200 帧。"""
from pathlib import Path
import subprocess as sp,base64,tempfile,os,time,json,sys
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
base=here.parent
stage=base/'08-手机盲听'/'src'/'stage.html'
def work(sample):
 start=time.monotonic()
 table=json.loads((base/'08-琴谱大屏'/'琴键核对.json').read_text())['逐音']
 events=[dict(kind=e['阶段'],m=e['MIDI'],at=e['时间']-455/30) for e in table if 15.2<e['时间']<23.365]
 assert len(events)==13
 pics=[6,16,32,50,65,82,90,109,118,139,144,159,166,178,189,198]
 target=here/'素材/竖屏琴谱.mp4'
 if target.exists() and not sample:raise FileExistsError(target)
 cache=here/'试片';cache.mkdir(exist_ok=True)
 with tempfile.TemporaryDirectory(dir=cache) as t,sync_playwright() as p:
  f=Path(t)/'临时.mp4'
  shots=sorted(Path.home().glob('Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))
  browser=p.chromium.launch(headless=True,executable_path=str(shots[-1]) if shots else None,args=['--no-zygote','--disable-background-networking','--disable-gpu','--mute-audio','--disable-extensions','--renderer-process-limit=1'])
  pg=browser.new_page(viewport={'width':1080,'height':1920},device_scale_factor=1,offline=True)
  pg.set_default_timeout(90000)
  errors=[];pg.on('pageerror',lambda err:errors.append(str(err)))
  pg.goto(stage.as_uri())
  obj=pg.evaluate('ready')
  assert obj['focus']==5 and obj['width']==1080
  pg.evaluate('v=>window.rowNotes=v',events)
  pg.add_script_tag(path=str(here/'技术/手机谱.js'))
  assert not errors,errors
  table=pg.evaluate('window.table')
  print('时间、琴键、序号与位置',table,flush=True)
  assert len(table)==13
  cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','1','-f','image2pipe','-framerate','24','-vcodec','mjpeg','-i','pipe:0','-filter_threads','1']
  if sample:cmd+=['-vf','scale=191:-2:flags=lanczos,tile=4x4:padding=1','-q:v','1','-frames:v','1',cache/'手机谱.jpg']
  else:cmd+=['-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-threads','2','-preset','fast','-c:v','libx264','-profile:v','high','-crf','12','-movflags','+faststart',f]
  with sp.Popen(cmd,stdin=sp.PIPE) as enc:
   for j in (pics if sample else range(200)):
    frame=pg.evaluate('(x)=>projectFrame(x)',j)
    enc.stdin.write(base64.b64decode(frame))
   enc.stdin.close();assert enc.wait()==0
  browser.close()
  assert not errors,errors
  if not sample:
   v=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',f]))['streams'][0]
   assert (v['width'],v['height'],int(v['nb_frames']),v['avg_frame_rate'])==(1080,1920,200,'24/1')
   (here/'素材/竖屏琴键.json').write_text(json.dumps(table,ensure_ascii=False,indent=1));f.replace(target)
 print('竖屏制谱用时',round(time.monotonic()-start,1),flush=True)
if __name__=='__main__':
 if len(sys.argv)<2 or sys.argv[1] not in ('试片','出片'):raise SystemExit(__doc__)
 work(sys.argv[1]=='试片')
