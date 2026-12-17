"""验证展台的画格、同帧来源、交互、净画面和特殊入口。"""
from pathlib import Path
import json,subprocess as sp,sys,re
from playwright.sync_api import sync_playwright
H=Path(__file__).resolve().parent.parent
BASE=Path(sys.argv[sys.argv.index('--base')+1]).resolve() if '--base' in sys.argv else H
T=H/'测试/街景对照';T.mkdir(exist_ok=True)
site=(BASE/'对照/街角.html').as_uri()
net=[];errors=[];tests=[]
def run(w,h):
 p=b.new_page(viewport=dict(width=w,height=h),device_scale_factor=1)
 p.set_default_timeout(25000)
 p.on('request',lambda r:net.append(r.url) if r.url.startswith(('http:','https:')) else None)
 p.on('pageerror',lambda e:errors.append(str(e)))
 def check(name,expr):
  assert p.evaluate('()=>!!('+expr+')'),(name,p.evaluate("()=>[frame,look,wipe,m.currentTime,m.readyState,m.seeking,m.paused,m.ended]"))
  tests.append((w,name))
 def wait():p.wait_for_function('ready&&!m.seeking&&m.readyState>=2')
 def snap(key):
  wait();p.wait_for_timeout(115);p.screenshot(path=T/(key+str(w)+'.jpg'),quality=94)
 def click(s):p.locator(s).click()
 try:
  p.goto(site,wait_until='domcontentloaded');wait();snap('同帧')
  check('载入','frame===43&&Math.abs(m.duration-4.3)<.001&&m.videoWidth===1920&&m.videoHeight===2160')
  check('适配','document.documentElement.scrollWidth<=innerWidth+1 && !v.hidden')
  r=p.locator('#view').bounding_box()
  p.mouse.move(r['x']+r['width']*.7,r['y']+r['height']*.7);p.mouse.down();p.mouse.move(r['x']+r['width']*.19,r['y']+r['height']*.7,steps=4);p.mouse.up()
  check('拖动','wipe>.18&&wipe<.2')
  for k,f in [('basket',55),('boat',110),('flower',43),('full',43)]:
   click('[data-look="'+k+'"]');wait();check(k,'frame==='+str(f));snap(k)
   if k in ('basket','flower'):
    check(k+'并排','paired&&wipe===.5')
    p.keyboard.press('b');check(k+'还原','!paired')
  for k,edge in [('old',1),('new',0),('mix',.48)]:
   click('[data-compare="'+k+'"]');check(k,'Math.abs(wipe-'+str(edge)+')<.0001')
  p.keyboard.press('b');check('左右贴齐','paired')
  p.keyboard.press('b');check('恢复拖动金线','!paired')
  p.keyboard.press('ArrowRight');wait();check('往后一格','frame===44&&Math.floor(m.currentTime*30)===44')
  p.keyboard.press('ArrowLeft');wait();check('回到花摊','frame===43')
  click('#audio');check('原声','!m.muted');click('#audio')
  click('#hide');check('净画面','clean&&!el("time").offsetWidth&&!el("exit").offsetWidth')
  snap('净画面')
  p.keyboard.press('h');check('恢复','!clean&&el("time").offsetWidth>0')
  click('#sweep');p.wait_for_function('frame>=61&&wipe===0');p.wait_for_function('m.ended&&frame===128')
  check('走完','wipe===0&&!riding')
  p.keyboard.press('Space');p.wait_for_function('!m.paused&&frame>=3&&frame<127');p.keyboard.press('Space')
  check('重播','m.paused&&!m.ended')
  p.goto(site+'?focus=flower&frame=43&wipe=0&clean=1');wait()
  check('录屏入口','frame===43&&look==="flower"&&wipe===0&&clean')
  p.keyboard.press('r');p.wait_for_function('riding&&frame>5');check('快捷揭幕','look==="full"&&clean')
 finally:p.close()
def pair():
 result=[]
 for ix,src in enumerate([BASE/'对照/首版街道.mp4',BASE/'汴河一日/原机位-花摊.mp4']):
  stat=T/('同帧'+str(ix)+'.txt')
  cmd=['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(BASE/'对照/街角同帧.mp4'),'-threads','1','-i',str(src),'-filter_complex_threads','1','-filter_complex',f'[0:v]crop=1920:1080:0:{1080*ix}[v];[v][1:v]ssim=stats_file={stat}[out]','-map','[out]','-f','null','-']
  sp.run(cmd,check=True);q=[float(x) for x in re.findall('All:([\\d.]+)',stat.read_text())]
  assert len(q)==129 and min(q)>.97,(len(q),min(q))
  result.append({'来源':src.name,'帧数':len(q),'最低结构相似度':min(q),'平均结构相似度':round(sum(q)/len(q),6)})
 return result
if __name__=='__main__':
 with sync_playwright() as a:
  b=a.chromium.launch(channel="chrome",headless=True,args=['--mute-audio','--disable-extensions','--disable-background-timer-throttling'],timeout=90000)
  try:
   for w,h in ((1440,920),(390,844)):run(w,h)
  finally:b.close()
 assert not net and not errors,(net,errors)
 detail={'网络请求':net,'脚本错误':errors,'操作核对':tests,'上下画面对照':pair()}
 out=H/'核验/街角同帧.json' if BASE==H else T/'换机.json'
 out.write_text(json.dumps(detail,ensure_ascii=False,indent=2))
 print(len(tests),detail['上下画面对照'],flush=True)
