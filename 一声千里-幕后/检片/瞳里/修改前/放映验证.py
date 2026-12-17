"""离线页面自检。在独立测试副本里验证六种宽度和解说轨切换。"""
from pathlib import Path
import json,os,shutil,tempfile,sys,time
from urllib.parse import unquote,urlsplit
from playwright.sync_api import sync_playwright
T=Path(__file__).resolve().parent
M=Path(os.environ.get('MOVIE_ROOT',T.parent))
test='--layout' in sys.argv
log={'只看排版':test,'页面':[],'封面与模型':[],'跳转':[],'资源':[],'网络':[],'报错':[],'切换':[]}
def shot(page,key,full=False):
 page.screenshot(path=str(T/(key+'.jpg')),type='jpeg',quality=86,full_page=full)
def verify(page,mode,clean):
 page.wait_for_function("v.readyState>=2&&!v.seeking&&v.videoWidth>0")
 page.evaluate('v.pause()')
 row=page.evaluate("[v.videoWidth,v.videoHeight,v.duration,v.currentTime,id('take').download,mode,clean]")
 assert row[5:]==[mode,clean]
 if not test:
  assert row[:3]==[1080,1920,72 if mode else 60],row
  assert row[4]==('第三声从哪儿来' if mode else '这一枝不卖')+('-换配音'if clean else '')+'.mp4'
 return row
def check(page,root):
 page.goto((root/'看幕后.html').as_uri(),wait_until='domcontentloaded')
 page.wait_for_function('v.readyState>=1 && Array.from(document.images).every(i=>i.complete&&i.naturalWidth>400)')
 for w,h in [(1440,922),(1152,730),(920,838),(768,1024),(390,844),(320,658)]:
  page.set_viewport_size(dict(width=w,height=h))
  row=page.evaluate("""[innerWidth,document.body.scrollWidth,document.body.scrollHeight,[...document.querySelectorAll('#intro,.ctrl,.tabset,#cues button,.links,.dl,.copy,header')].filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>x.textContent.slice(0,12))]""")
  log['页面'].append(row)
  if w in (1440,390,920):
   page.locator('body').evaluate('e=>document.fonts.ready')
   shot(page,'人物放映'+str(w),w>=900)
   if w==1440:
    page.locator('#sleeves').screenshot(path=str(T/'取封面.jpg'),type='jpeg',quality=92)
    page.locator('main').screenshot(path=str(T/'自选讲解.jpg'),type='jpeg',quality=92)
    page.evaluate('window.scrollTo(0,0)')
   if w==390:
    page.locator('#sleeves').scroll_into_view_if_needed()
    shot(page,'手机题签',False)
    page.evaluate("window.scrollTo(0,0)")
  assert w>=row[1] and not row[3],row
 for w,h in [(1330,832),(390,844)]:
  page.set_viewport_size(dict(width=w,height=h))
  for sel in (0,1):
   page.locator('[data-mode="'+str(sel)+'"]').click()
   page.wait_for_function("v.readyState>=1")
   if sel==1 and w>600:shot(page,'三作放映')
   page.locator('#go').click()
   page.wait_for_function('v.currentTime>.04')
   now=verify(page,sel,False)
   if not test:
    for u in page.evaluate("[...document.querySelectorAll('a[download],.dl a, .detail img, .lightbox a, .lightbox img')].map(e=>e.getAttribute('href')||e.getAttribute('src'))"):
     path=root/unquote(u)
     assert root in path.resolve().parents and path.is_file() and not path.is_symlink() and path.stat().st_size>85,path
     if u not in log['资源']:log['资源'].append(u)
   cues=page.evaluate('cues')
   assert len(cues)==10
   for k,(t,label) in enumerate(cues):
    page.locator('#cues button').nth(k).click()
    page.evaluate("v.pause()")
    page.wait_for_function("()=>v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-"+str(t)+")<.135")
    log['跳转'].append([w,sel,t,label])
    if test:break
   page.evaluate('v.currentTime=16.13;v.pause()')
   page.wait_for_function("!v.seeking&&v.readyState>=2&&v.currentTime>16.12")
   page.keyboard.press('a')
   z=verify(page,sel,True);assert abs(z[3]-16.13)<.055 and page.evaluate("v.paused")
   page.keyboard.press('ArrowRight')
   page.wait_for_function('v.readyState>=2&&!v.seeking&&v.currentTime>16.15')
   if w>600:shot(page,'切声'+str(sel))
   page.locator('#voice').click()
   y=verify(page,sel,False);assert abs(y[3]-z[3])<.064
   log['切换'].append([w,z,y])
   page.keyboard.press('h');assert not page.evaluate('v.controls');page.keyboard.press('Escape');assert page.evaluate('v.controls')
   if test:break
  if test:break
  for label,sec in [('取形',4.75),('眨眼',4),('眼里有灯/眼里有灯',15),('封面/这一枝不卖-动态封面',3),('封面/第三声从哪儿来-动态封面',3)]:
   page.locator('[data-clip="'+label+'"]').first.click()
   page.wait_for_function('d.open&&m.readyState>=2&&m.currentTime>.03')
   assert abs(page.evaluate('m.duration')-sec)<.01
   log['封面与模型'].append([w,label,sec])
   page.keyboard.press('Escape');page.wait_for_function('!d.open&&!m.getAttribute("src")')
 assert not log['报错'] and not log['网络'],log['报错']
def run():
 with tempfile.TemporaryDirectory(dir=T,prefix='排版预览') as temp:
  root=M
  if test:
   root=Path(temp)
   shutil.copy(M/'看幕后.html',root/'看幕后.html')
   (root/'封面').symlink_to(M/'封面',target_is_directory=True)
   (root/'画面').symlink_to(M/'画面',target_is_directory=True)
   for n in ['这一枝不卖','第三声从哪儿来']:
    for s in ['','-换配音']:(root/(n+s+'.mp4')).symlink_to(M.parent/'.本机/收片/成片/花过虹桥-竖屏.mp4')
  with sync_playwright()as pw:
   chrome=pw.chromium.launch(channel='chrome',headless=True,args=['--mute-audio','--disable-extensions','--disable-background-networking'])
   p=chrome.new_page(offline=True,viewport={'width':1440,'height':922})
   p.on('pageerror',lambda e:log['报错'].append(str(e)));p.set_default_timeout(60000)
   p.on('request',lambda r:log['网络'].append(r.url)if r.url.startswith(('http:','https:'))else None)
   try:check(p,root)
   finally:
    (T/('页面预排.json' if test else '两种结尾-离线.json')).write_text(json.dumps(log,ensure_ascii=False,indent=1));chrome.close()
 print('页面',len(log['页面']),'链接',len(log['资源']),'跳转',len(log['跳转']),'切换',len(log['切换']),flush=True)
if __name__=='__main__':run()
