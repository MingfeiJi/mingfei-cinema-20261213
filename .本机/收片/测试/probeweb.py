"""离线录制。默认全片 39 秒。可设置 START=7.4 END=11.7 WIDTH=1280 OUTPUT=.check/test.mp4 只录某段。"""
from pathlib import Path
import os,subprocess,time,sys
from playwright.sync_api import sync_playwright
from base64 import b64decode
base=Path(__file__).resolve().parent.parent/"汴河一日"
os.chdir(base)
fps=30
width=int(os.environ.get('WIDTH','1920'));height=width*9//16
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
 p.on("requestfailed",lambda q: print("missing",q.url,flush=True))
 p.on("console",lambda m:report(m.text) if m.type=='error' else None)
 p.goto((base/'index.html').as_uri()+'?capture',wait_until='domcontentloaded')
 p.wait_for_function("window.ready")
 p.evaluate("([w,h])=>adjust(w,h,true)",[width,height])
 def img(t,q=.96,pose=None):
  data=b64decode(p.evaluate('''([t,q,pose])=>{renderScene(t,pose);return renderer.domElement.toDataURL('image/jpeg',q).split(',')[1]}''',[t,q,pose]))
  if len(data)<3800 or failed:raise RuntimeError(f"frame {t} failed")
  return data
 a=time.time()
 folder=base.parent/'测试'
 stem=os.getenv('STEM','rw')
 (folder/(stem+'view.jpg')).write_bytes(img(8.15))
 print('position',p.evaluate("""()=>[147,138,139,109,0,1].map(i=>{let c=cast[i];return [i,c.pivot.getWorldPosition(V(0,0,0)).toArray(),V(0,0,1).applyQuaternion(c.pivot.getWorldQuaternion(new T.Quaternion())).toArray(),c.dist,c.angle]})"""))
 for t in [7.51,7.8,8.31,8.62,8.99,9.36,10.60,12.4,14.31,17.66,22.6]:
  (folder/(stem+str(round(t*100))+".jpg")).write_bytes(img(t))
 for j,t in enumerate([7.555,7.91,8.15,8.7,9.1]):
  pos=p.evaluate("""([t,j])=>{renderScene(t);let c=cast[147],o=c.pivot.getWorldPosition(V(0,0,0)),z=V(-.34+j*.143,.069,.968).applyQuaternion(c.pivot.getWorldQuaternion(new T.Quaternion())).multiplyScalar(.93+j*.038);return [o.x+z.x,o.y+z.y+.086,o.z+z.z,o.x,o.y-(j-1)*.018,o.z,24.+j*2.6]}""",[t,j])
  (folder/(stem+'face'+str(j)+".jpg")).write_bytes(img(t,.985,pos))
 b.close()
 print('done',time.time()-a)
