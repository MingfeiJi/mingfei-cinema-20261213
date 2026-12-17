"""在断网浏览器里验证单片拖动、帧号定位、播放、投屏与文件。"""
from pathlib import Path
import sys,json,time,os
from playwright.sync_api import sync_playwright
T=Path(__file__).resolve().parent;M=Path(sys.argv[1])if len(sys.argv)>1 else T.parent.parent
E=M/'眼里有灯'
log={'网络':[],'错误':[],'播放':[],'视窗':[],'原始帧':[],'对照幅':[]}
labels=['眼里有灯.mp4','细节-无字.mp4']
def proof(w,h,action=False):
 p=browser.new_page(offline=True,viewport={'width':w,'height':h},has_touch=w<=410)
 p.set_default_timeout(55000)
 p.on('pageerror',lambda e:log['错误'].append(str(e)))
 p.on('request',lambda r:log['网络'].append(r.url) if r.url.startswith(('http:','https:'))else None)
 p.goto((E/'同帧对照.html').as_uri(),wait_until='domcontentloaded')
 def target(clip,n):
  p.wait_for_function("a=>box.dataset.clip==a[0]&&box.dataset.frame==a[1]&&v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-goal)<.02",arg=[clip,n])
  q=p.evaluate('[v.videoWidth,v.videoHeight,v.duration,idx,v.currentTime,x,done,document.documentElement.scrollWidth,innerWidth,box.getBoundingClientRect().height]')
  assert q[:3]==[1080,1920,15]and q[7]<=w+1 and q[9]>205,q
  log['原始帧'].append([w,clip,n,round(q[4],4)])
  return q
 a=target(0,33)
 log['视窗'].append([w,h,round(a[9]),a[7]])
 if w in (1440,390):p.screenshot(path=str(T/('同帧-'+str(w)+'.jpg')),quality=89,full_page=True)
 assert p.locator('a[download]').evaluate_all("a=>a.map(k=>k.getAttribute('href'))")==labels
 assert (E.parent/'看幕后.html').exists()
 if action:
  bb=p.locator('#lens').bounding_box();x0=bb['x'];y0=bb['y']+bb['height']*.4
  p.mouse.move(x0+bb['width']*.3,y0);p.mouse.down();p.mouse.move(x0+bb['width']*.67,y0,steps=5);p.mouse.up()
  assert abs(p.evaluate('x')-.67)<.012
  p.keyboard.press('ArrowRight');target(0,34)
  p.keyboard.press('ArrowLeft');target(0,33)
  p.locator('#next').click();target(0,34)
  p.locator('#prev').click();target(0,33)
  p.keyboard.press('r');p.wait_for_function("x<.01");log['对照幅'].append([w,0,'重放'])
  p.locator('#lip').click();target(1,28)
  if w==1440:p.screenshot(path=str(T/'嘴角-页面.jpg'),quality=87,full_page=True)
  p.locator('#seek').fill('25');target(1,45)
  p.locator('#next').click();target(1,20)
  p.locator('#prev').click();target(1,45)
  p.locator('#play').click();p.wait_for_function('playing&&idx>=3&&idx<24&&done>6')
  p.keyboard.press('Space');p.wait_for_function('!playing&&v.paused')
  p.keyboard.press('Digit1');target(0,33)
  p.keyboard.press('h');p.wait_for_function("document.body.classList.contains('clean')")
  assert p.locator('aside').count()==1 and not p.locator('aside').is_visible()
  p.keyboard.press('Escape');p.wait_for_function("!document.body.classList.contains('clean')")
  p.locator('#entry').click();p.wait_for_function('dialog.open&&master.currentTime>.05&&master.duration===15')
  log['播放'].append([w,round(p.evaluate('master.currentTime'),4)])
  p.keyboard.press('Escape');p.wait_for_function('master.paused&&!dialog.open')
 else:
  p.locator('#lip').click();target(1,28)
 assert not log['网络'] and not log['错误'],log
 p.close()
 print('通过',w,h,action,flush=True)
with sync_playwright()as pw:
 browser=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-extensions','--disable-background-timer-throttling','--mute-audio','--autoplay-policy=no-user-gesture-required'],timeout=65000)
 try:
  for w,h in [(1440,922),(390,844),(320,710),(840,670),(1024,768),(1920,1080)]:proof(w,h,w in(1440,390))
 finally:browser.close()
(T/('装箱复开.json'if len(sys.argv)>1 else'同帧交互.json')).write_text(json.dumps(log,ensure_ascii=False,indent=1))
print('全部通过',len(log['原始帧']),len(log['播放']),flush=True)
