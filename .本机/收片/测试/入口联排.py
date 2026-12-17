from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
T=Path(__file__).resolve().parent
Q=T/'放映室联排' if '--draft' in sys.argv else T.parents[2]
root=Q/'打开鸣飞放映室.html'
with sync_playwright() as pw:
 chrome=pw.chromium.launch(channel='chrome',headless=True,args=['--mute-audio','--disable-background-networking','--disable-extensions'])
 p=chrome.new_page(offline=True)
 p.set_default_timeout(50000)
 errors=[]
 p.on('pageerror',lambda exc:errors.append(str(exc)))
 p.goto(root.as_uri())
 p.wait_for_selector('.feature a')
 p.wait_for_function("id('trailer').readyState>=2")
 p.evaluate("id('trailer').pause();id('trailer').currentTime=1.65")
 for w,h in [(1440,955),(1140,739),(863,1040),(390,844),(320,720)]:
  p.set_viewport_size(dict(width=w,height=h))
  row=p.evaluate("""[document.body.scrollWidth,document.documentElement.scrollWidth,[...document.querySelectorAll('.feature,.feature span,.feature aside,.feature a,.path,.thin')].filter(i=>i.clientWidth+1<i.scrollWidth).map(i=>i.innerText.slice(0,15))]""")
  if w in [1440,390]:
   p.screenshot(path=str(T/('加幕后%d.jpg'%w)),quality=83,type='jpeg')
  assert row[0]<=w and row[1]<=w and not row[2],(w,row)
 print('五种尺寸无溢出',flush=True)
 if '--draft'not in sys.argv:
  for k in [0,1,2]:
   p.goto(root.as_uri())
   p.locator('.feature a').nth(k).click()
   id='第三声从哪儿来' if k==1 else '这一枝不卖'
   p.wait_for_function('movie.readyState>=2')
   assert p.locator('h1').inner_text()==id
   if k==2:assert p.locator('#extras').evaluate('x=>x.getBoundingClientRect().top<innerHeight')
  print('三个入口已核对',flush=True)
 assert not errors,errors
 chrome.close()
