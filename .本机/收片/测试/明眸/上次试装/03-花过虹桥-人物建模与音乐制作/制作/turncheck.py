"""纯离线测试转台的旋转、缩放、素胎对比与隐去界面。"""
from pathlib import Path
import os,sys,json,tempfile,subprocess as sp
from playwright.sync_api import sync_playwright
from score import H
test='--sample' in sys.argv
base=H/'群像'
if '--base' in sys.argv:base=Path(sys.argv[sys.argv.index('--base')+1]).resolve()/'群像'
out=H/'测试'/'转台浏览';out.mkdir(exist_ok=True,parents=True)
def scan():
 for person in ['花娘','罗娘','茶娘','船工','素胎']:
  files=list(sorted((base/'角度'/person).glob('[0-9]*.jpg')))
  assert len(files)==96 and all(p.name==f'{j:03d}.jpg' for j,p in enumerate(files))
  sizes=[p.stat().st_size for p in files]
  p=sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-framerate','24','-i',str(files[0].parent/'%03d.jpg'),'-vf','scale=120:150,format=gray','-threads','1','-f','rawvideo','-'],stdout=sp.PIPE,check=True)
  assert len(p.stdout)==96*18000
  assert len(set(p.stdout[i*18000:(i+1)*18000] for i in range(96)))==96
  print(person,len(files),sum(sizes),min(sizes),flush=True)
if not test:scan()
entry=base/'index.html'
if test:
 data=entry.read_text().replace("'角度/'+names[who]+'/'+pad(k)+'.jpg'", "'"+(H/'测试'/'试转台').as_uri()+"/'+names[who]+'/'+pad(k<6?0:k<16?11:k<34?24:48)+'.jpg'")
 entry=out/'小样.html';entry.write_text(data)
errors=[];loaded=[]
with sync_playwright() as B:
 b=B.chromium.launch(channel='chrome',headless=True,args=['--mute-audio','--disable-extensions','--disable-background-timer-throttling'],timeout=75000)
 try:
  for w,h in [(1440,900),(390,844),(960,700),(1280,720),(320,675)]:
   p=b.new_page(viewport={'width':w,'height':h},offline=True)
   p.on('pageerror',lambda e:errors.append(str(e)[:230]))
   p.on('request',lambda r:errors.append('network') if r.url.startswith(('http:','https:')) else None)
   p.on('requestfailed',lambda r:errors.append('load '+r.url[-80:]) if r.failure!='net::ERR_ABORTED' else None)
   p.goto(entry.as_uri());p.set_default_timeout(55000)
   cv=p.locator('#face')
   def check(q,v):
    p.wait_for_function("([q,v])=>document.querySelector('#face').dataset[q]===String(v)",arg=[q,v])
    loaded.append((w,q,v))
   check('f',11)
   assert p.evaluate('document.documentElement.scrollWidth')<=w+1
   p.screenshot(path=str(out/(str(w)+'.png')),full_page=True)
   if w not in [1440,390]:p.close();continue
   for i in [1,2,3,0]:
    p.locator('nav button').nth(i).click();check('i',i)
   for fr in [12,24,48,72,0]:
    p.locator('[data-a="'+str(fr)+'"]').click();check('f',fr)
   p.keyboard.press('ArrowLeft');check('f',95);p.keyboard.press('ArrowRight');check('f',0)
   p.locator('#view').click();check('mag',1.72)
   p.locator('[data-m="1"]').click();check('mode',1)
   p.locator('[data-m="2"]').click();check('mode',2)
   sb=p.locator('#split').bounding_box();rect=cv.bounding_box()
   x=sb['x']+sb['width']/2;y=sb['y']+sb['height']/2
   p.mouse.move(x,y);p.mouse.down();p.mouse.move(x+rect['width']*.12,y,steps=4);p.mouse.up()
   assert abs(float(p.locator('#split').evaluate('e=>e.style.left').rstrip('%'))-60)<2
   p.screenshot(path=str(out/('双'+str(w)+'.png')),full_page=True)
   p.keyboard.press('z');check('mag',1);p.keyboard.press('c');check('mode',0)
   x=rect['x']+.3*rect['width'];y=rect['y']+rect['height']/2
   p.mouse.move(x,y);p.mouse.down();p.mouse.move(x+.25*rect['width'],y,steps=5);p.mouse.up()
   p.wait_for_function("()=>parseInt(document.getElementById('face').dataset.f)>15")
   p.locator('#play').click()
   p.wait_for_function("()=>parseInt(document.getElementById('face').dataset.f)>20")
   p.keyboard.press('Space');p.keyboard.press('h');assert not p.locator('header').is_visible()
   p.keyboard.press('Escape');assert p.locator('header').is_visible()
   assert not p.locator('#msg').text_content()
   p.close()
 finally:b.close()
print('通过',len(loaded),'异常',errors[:4],flush=True)
assert not errors
if not test:
 (H/'核验'/'转台操作.json').write_text(json.dumps({'离线':True,'转台画格':480,'逐角度解码':True,'检查点':loaded,'错误':errors},ensure_ascii=False,indent=1))

