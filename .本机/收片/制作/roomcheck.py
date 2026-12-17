"""以 file 协议离线测试放映室的实际导航、媒体、画面取样和局部听音。"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,os,shutil,math
from score import H
check=H/'测试'/'放映监看';check.mkdir(exist_ok=True)
test='--intro' in sys.argv
base=Path(sys.argv[sys.argv.index('--base')+1]).resolve() if '--base' in sys.argv else H
source=base/'放映室.html'
if test:
 data=source.read_text()
 data=data.replace('<html lang="zh-CN">','<html lang="zh-CN"><base href="'+base.as_uri()+'/">')
 data=data.replace("player.src=src;","player.src=(id==='mv'?'测试/卷首.mp4':src);")
 source=check/'序幕测试.html';source.write_text(data)
issues=[];network=[];tests=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-background-timer-throttling','--mute-audio','--disable-extensions'],timeout=90000)
 try:
  def run(w,h):
   p=b.new_page(viewport={'width':w,'height':h},offline=True)
   p.set_default_timeout(38000)
   p.on('pageerror',lambda e:issues.append(str(e)[:168]))
   p.on('request',lambda r:network.append(r.url) if r.url.startswith(('http:','https:')) else None)
   p.on('response',lambda r:issues.append([r.status,r.url]) if r.status>=400 else None)
   p.on('console',lambda e:issues.append(e.text[:156]) if e.type=='error' else None)
   p.goto(source.as_uri(),wait_until='domcontentloaded')
   def wait():
    p.evaluate('''new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(resolve))))''')
   def shot(title,full=False):
    wait();p.screenshot(path=str(check/(str(w)+'-'+title+'.jpg')),type='jpeg',quality=90,full_page=full)
   def ensure():
    p.wait_for_function("player.readyState>=2&&player.videoWidth>0&&player.videoHeight>0")
    return p.evaluate("""[chosen[0],player.duration,player.videoWidth,player.videoHeight,player.paused,document.documentElement.scrollWidth,Math.ceil(document.querySelector('#player').getBoundingClientRect().height)]""")
   info=ensure();tests.append(info);assert info[5]<=w
   shot('放映室');p.evaluate('document.documentElement.style.scrollBehavior="auto"')
   p.evaluate('''Array.from(document.images).forEach(m=>m.loading="eager")''')
   p.wait_for_function('Array.from(document.images).every(i=>i.complete&&i.naturalWidth)')
   if w>=1000:shot('全页',True)
   p.locator('#scrub').scroll_into_view_if_needed()
   p.locator('#scrub').focus();p.keyboard.press('Home');wait()
   for q,v in [('Home','0%'),('End','100%'),('Home','0%')]:
    p.keyboard.press(q);wait()
    assert p.locator('#compare').evaluate('(a)=>a.style.getPropertyValue("--pos")')==v
   for i in range(7):
    p.locator('#models button').nth(i).click();p.wait_for_function('get("plate").complete&&get("plate").naturalWidth')
    assert p.locator('#models button[aria-pressed="true"]').count()==1
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
   ids=['walk','spin','reel'] if test else (['mv','mobile','short','pocket','uhd','hook','make','gold','spin','reel','walk'] if w>800 else ['mobile','pocket','make','walk'])
   for k in ids:
    p.locator('[data-id="'+k+'"]').click()
    p.wait_for_function('chosen[0]==="'+k+'"')
    p.wait_for_function('player.readyState>=2&&!player.paused&&player.currentTime>.03')
    p.evaluate('player.pause()')
    data=ensure();tests.append(data)
    isportrait,expected=p.evaluate('[chosen[5],chosen[4]]')
    assert abs(data[1]-expected)<.05 and data[5]<=w and data[6]>=150 and (data[2]<data[3])==bool(isportrait),data
    if k=='uhd':assert tuple(data[2:4])==(3840,2160)
    if k in ('mobile','walk','make','uhd'):
     p.evaluate("get('stage').scrollIntoView({block:'start'})");shot(k)
    if k in ('mv','mobile','short','pocket','uhd','walk','make','reel'):
     n=p.locator('#marks button').count()
     for j in ([0,n-1] if w<800 else list(range(n))):
      p.locator('#marks button').nth(j).click()
      p.wait_for_function(f'!player.seeking&&player.readyState>=2&&Math.abs(player.currentTime-marks[{j}][1])<.72')
      p.evaluate('player.pause()');wait()
      assert p.evaluate("get('err').style.display!='block'")
    if k=='mv':
     p.evaluate("player.currentTime=17.427")
     p.wait_for_function('!player.seeking&&player.readyState>1')
     p.locator('[data-id="mobile"]').click();p.wait_for_function('chosen[0]=="mobile"&&player.readyState>=2&&!player.seeking&&player.currentTime>17')
     p.evaluate('player.pause()')
     assert abs(p.evaluate('player.currentTime')-17.427)<.86
   p.locator('[data-open=walk]').click()
   p.wait_for_function('!player.seeking&&player.readyState>1&&player.currentTime>7.39')
   p.evaluate('player.pause()')
   p.close()
  run(1432,938);run(390,844)
 finally:
  b.close()
  (check/('初查.json' if test else '播放核验.json')).write_text(json.dumps(dict(tests=tests,issues=issues,network=network),ensure_ascii=False,indent=1))
  print(len(tests),'cases',issues,network,flush=True)
assert not network and not issues

