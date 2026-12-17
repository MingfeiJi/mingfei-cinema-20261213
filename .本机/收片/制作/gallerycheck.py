"""检验双机位和剪辑台在断网、本地 file 协议与窄屏上的取片功能。"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,os,shutil
from score import H,cuts
draft='--draft' in sys.argv
test=H/'测试'
review=test/'选镜检查';review.mkdir(exist_ok=True)
stage=H/'片场';studio=H/'剪辑'
if draft:
 stage=test/'选镜验证';studio=test/'选段验证'
 (test/'配乐').mkdir(exist_ok=True)
 paths={stage/'镜头':H/'片场'/'镜头',test/'配乐'/'同步试听.m4a':H/'配乐'/'花过虹桥-试听.m4a'}
 for k in ('竖屏镜头','横屏镜头'):paths[studio/k]=test/'剪辑验证'/k
 for p,q in paths.items():
  if not p.exists():p.symlink_to(q)
problems=[];extra=[];checks=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-background-timer-throttling','--mute-audio','--disable-extensions'],timeout=99000)
 try:
  def run(root,w,h):
   scene=root==stage
   p=browser.new_page(viewport=dict(width=w,height=h),offline=True)
   p.set_default_timeout(24000)
   p.on('request',lambda r:extra.append(r.url) if r.url.startswith(('http:','https:')) else None)
   p.on('pageerror',lambda r:problems.append(str(r)))
   p.on('console',lambda r:problems.append(r.text[:130]) if r.type=='error' else None)
   p.goto((root/'选镜头.html').as_uri()+'#5',wait_until='domcontentloaded')
   p.evaluate('document.documentElement.style.scrollBehavior="auto"')
   def settle():
    p.wait_for_function("(isScene?still.complete&&still.naturalWidth>0:movie.readyState>=2&&movie.videoWidth>0&&!movie.paused)&&$('oops').hidden")
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
   def shot(name):
    p.evaluate('window.scrollTo(0,0)')
    p.screenshot(path=str(review/((('场景' if scene else '剪辑')+str(w))+name+'.jpg')),type='jpeg',quality=88)
   settle()
   assert p.locator('#list button').count()==27
   shot('横屏')
   p.locator('#up').click();settle()
   shot('竖屏')
   assert p.evaluate("portrait&&$('up').getAttribute('aria-pressed')=='true'")
   if not scene:
    p.locator('#sound').click()
    p.wait_for_function("withSound&&!song.paused&&song.readyState>=2")
    p.wait_for_timeout(380)
    shift=p.evaluate('Math.abs(song.currentTime-movie.currentTime-all[n].start/24)')
    assert shift<.27,shift
    p.locator('#sound').click()
   p.locator('#term').fill('千盏灯花')
   assert p.locator('#list button:visible').count()==1
   p.locator('#list button:visible').click();settle()
   assert p.evaluate('n===20')
   p.locator('#term').fill('');p.locator('#next').click();settle();assert p.evaluate('n===21')
   for k in (list(cuts) if w>1000 else [27,1,22,26]):
    opts=['land','up'] if w>1000 else ['up']
    for q in opts:
     p.evaluate('([k,q])=>{portrait=q==="up";go(k-1)}',[k,q]);settle()
     out=p.evaluate("[$('go').getAttribute('href'),isScene?still.naturalWidth:movie.videoWidth,isScene?still.naturalHeight:movie.videoHeight,isScene?0:movie.duration]")
     target=root/out[0]
     assert target.is_file() and target.stat().st_size>1000
     assert (out[1]>out[2])==(q=='land'),out
     if not scene: assert abs(out[3]-cuts[k]['frames']/24.)<.05
     checks.append([root.name,w,k,q,out[0],target.stat().st_size])
   p.close()
  for source in ([stage] if '--stage' in sys.argv else [stage,studio]):
   run(source,1440,900)
   run(source,390,844)
 finally:
  browser.close()
  (review/('版式测试.json' if draft else '片场检查.json' if '--stage' in sys.argv else '检查.json')).write_text(json.dumps(dict(tests=checks,network=extra,issues=problems),ensure_ascii=False,indent=1))
  print(len(checks),extra[:3],problems[:3],flush=True)
assert not problems and not extra

