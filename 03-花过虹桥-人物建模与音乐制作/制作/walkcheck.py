"""验证从本地打开的花摊、街景、登船、暂停及静音。"""
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,sys
from score import H
out=H/'测试'/'漫游精绘';out.mkdir(parents=True,exist_ok=True)
user=Path(sys.argv[1]).expanduser().resolve() if len(sys.argv)>1 else H/'汴河一日'
file=(user/'index.html').as_uri()
def run():
 tests=[];errors=[];web=[]
 with sync_playwright() as pw:
  b=pw.chromium.launch(channel='chrome',headless=True,args=['--enable-gpu','--ignore-gpu-blocklist','--use-angle=metal','--disable-background-timer-throttling'],timeout=100000)
  try:
   def probe(w,h):
    p=b.new_page(viewport={'width':w,'height':h},offline=True)
    p.set_default_timeout(55000)
    p.on('pageerror',lambda e:errors.append(str(e)[:220]))
    p.on('request',lambda q:web.append(q.url) if q.url.startswith(('http:','https:')) else None)
    p.on('console',lambda m:errors.append(m.text[:215]) if m.type=='error' else None)
    p.goto(file,wait_until='load');p.wait_for_function('window.ready && frameNo>6')
    p.wait_for_function("parseFloat(getComputedStyle(document.getElementById('load')).opacity)<.01")
    def wait():
     p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(r))))')
    def report(name,pic=False):
     wait()
     state=p.evaluate("""()=>({mode,time,paused,onPier,px,pz,
     angle:faceAngle,fov:cam.fov,up:faceLift,guide:!document.querySelector('#panel').hidden,
     focus:U.irisFocus.value,cast:cast.length,model:facesOnScene.length,
     sound:music.length,music:enabled,ready:music.map(q=>q.readyState),clean:document.body.classList.contains('clean'),
     max:Math.max(...[...document.querySelectorAll('header button,nav button')].map(q=>q.getBoundingClientRect().right)),
     width:innerWidth})""")
     if pic:p.screenshot(path=str(out/(name+'.jpg')),type='jpeg',quality=94)
     tests.append([name,state]);print(name,state['mode'],round(state['time'],2),flush=True)
     assert state['max']<=w+1.1
     return state
    p.locator('#flower').click();p.wait_for_function("mode==='portrait' && paused")
    state=report('花娘'+str(w),True);assert state['focus']>.9 and state['cast']>=148
    if w==390:
     p.locator('#guide').click();report('图志390',True)
     p.locator('[data-place="6"]').click();state=report('手机街景',True);assert state['mode']=='street'
     p.close();return
    def drag(x):
     p.mouse.move(w*.5,h*.45);p.mouse.down()
     p.mouse.move(x,h*.52,steps=4);p.mouse.up()
    drag(11);side=report('看侧面',True);assert side['angle']>1.4
    p.mouse.wheel(0,-480);p.wait_for_function('faceZoom<20')
    close=report('看耳后',True);assert close['fov']<20.
    drag(w-11);report('反向转头',True)
    p.keyboard.press('6');z=report('原机位',True);assert z['mode']=='street' and abs(z['time']-state['time'])<.02
    p.keyboard.press('Space');p.wait_for_function('time>8.62')
    p.keyboard.press('m');p.locator('[data-place="5"]').click()
    assert report('从图志进入')['mode']=='portrait'
    p.keyboard.press('1');assert report('看脚店')['mode']=='walk'
    p.keyboard.press('2');assert report('上虹桥')['mode']=='walk'
    p.keyboard.press('3');assert report('随船走')['mode']=='ride'
    p.keyboard.press('4');assert report('下栈道')['onPier']
    p.keyboard.down('w');wait();p.keyboard.up('w');assert abs(report('走两步')['pz']-6.11)>.0001
    p.keyboard.press('t')
    p.locator('#sound').click();p.wait_for_function('enabled&&music.every(x=>x.readyState>=2&&!x.paused)')
    s=report('试听');assert s['music'] and s['sound']==3
    p.keyboard.press('v');p.keyboard.press('h');assert report('净画面')['clean']
    p.keyboard.press('h');p.keyboard.press('Space')
    p.locator('#seek').evaluate("el=>{el.value=8.46;el.dispatchEvent(new Event('input'));el.dispatchEvent(new Event('change'))}")
    y=report('回到连播');assert y['mode']=='tour' and y['paused'] and y['focus']>.63
    p.close()
   probe(1200,675)
   probe(390,844)
  finally:
   b.close()
   print('报错',errors,'外部请求',web)
   (out/'操作.json').write_text(json.dumps(dict(tests=tests,errors=errors,network=web),ensure_ascii=False,indent=1))
 assert len(tests)>15 and not web and not errors
if __name__=='__main__':run()
