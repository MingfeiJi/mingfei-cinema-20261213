"""离线录制。默认全片 39 秒。可设置 START=7.4 END=11.7 WIDTH=1280 OUTPUT=.check/test.mp4 只录某段。"""
from pathlib import Path
import os,subprocess,time,sys
from playwright.sync_api import sync_playwright
from base64 import b64decode
base=Path(__file__).resolve().parent.parent
os.chdir(base)
fps=30
width=int(os.environ.get('WIDTH','2560'));height=width*9//16
output_width=int(os.environ.get('OUTPUT_WIDTH',str(min(1920,width))))
if output_width<320 or output_width%32:raise ValueError('输出宽度请用 32 的倍数')
if width%2 or height%2:raise ValueError('WIDTH 需要得到偶数宽和高')
folder=base/'.check'
folder.mkdir(exist_ok=True)
start=int(round(float(os.environ.get("START","0"))*fps));stop=int(round(float(os.environ.get("END","39"))*fps))
output=Path(os.getenv('OUTPUT','preview.mp4'))
output.parent.mkdir(parents=True,exist_ok=True)
wav=folder/'sound/tour.wav'
if not wav.exists() and Path('src/游览原声.m4a').exists():
 wav=Path('src/游览原声.m4a')
if not wav.exists() and not os.getenv('COVERONLY'):
 subprocess.run([sys.executable,'src/sound.py'],check=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--enable-gpu','--ignore-gpu-blocklist','--use-angle=metal','--disable-background-timer-throttling'],timeout=120000)
 p=b.new_page(viewport={'width':width,'height':height});p.set_default_timeout(120000)
 failed=[]
 def report(error):
  print('webgl error',str(error)[:2000],flush=True);failed.append(str(error)[:1200])
 p.on("pageerror",lambda e:report(e.stack))
 p.on("console",lambda m:report(m.text) if m.type=='error' else None)
 p.goto((base/'index.html').as_uri()+'?capture'+('&wide' if os.getenv('WIDE') else ''),wait_until='domcontentloaded')
 p.wait_for_function("window.ready")
 p.evaluate("([w,h])=>adjust(w,h,true)",[width,height])
 def img(t,q=.968,pose=None):
  data=b64decode(p.evaluate('''([t,q,pose])=>{renderScene(t,pose);return renderer.domElement.toDataURL('image/jpeg',q).split(',')[1]}''',[t,q,pose]))
  if len(data)<3800 or failed:raise RuntimeError(f"frame {t} failed")
  return data
 a=time.time()
 if os.getenv('COVERONLY') or output.name in ('preview.mp4','重录.mp4') and start==0 and stop==1170:
  (folder/'cover.tmp').write_bytes(img(18.67,.978,[20.033,16.717,35.996,-3,7.691,-1.615,47.977]))
  os.replace(folder/'cover.tmp','poster.jpg')
 if not os.getenv('COVERONLY'):
  tmp=folder/(output.name+'.tmp')
  # 全片保留首版的声轨。新合成的无损音频或单独导出一段时才重新编码。
  audio_opts=['-c:a','copy'] if wav.suffix=='.m4a' and start==0 and stop==1170 else ['-c:a','aac','-b:a','192k','-ar','48000']
  clip=[] if audio_opts==['-c:a','copy'] else ['-ss',str(start/fps),'-t',str((stop-start)/fps)]
  cmd=['ffmpeg','-y','-v','error','-threads','2','-f','image2pipe','-framerate',str(fps),'-vcodec','mjpeg','-i','-',*clip,'-i',str(wav),'-vf',f'scale={output_width}:-2:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p','-c:v','libx264','-crf',os.getenv('CRF','17'),'-preset',os.getenv('PRESET','fast'),'-threads','3','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',*audio_opts,'-movflags','+faststart','-f','mp4',str(tmp)]
  proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  try:
   for i in range(start,stop):
    data=img(i/fps)
    proc.stdin.write(data)
    if i%45==0:print(i,stop,round(time.time()-a,2),flush=True)
  finally:
   proc.stdin.close();proc.wait()
  if proc.returncode:raise RuntimeError('ffmpeg failed')
  os.replace(tmp,output)
 print('file ready',output,round(time.time()-a,2),flush=True)
 p.close()
 b.close()
print('complete',round(time.time()-a,2),flush=True)
