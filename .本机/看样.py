"""本机离线放映测试。只在本机用 Chrome 读取打包资源。"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit,unquote
from tempfile import TemporaryDirectory
import json,sys,shutil
B=Path(__file__).resolve().parent;O=B.parent
start=O/'打开鸣飞放映室.html'
R={'访问外网':[],'页面错误':[],'资源':[],'尺寸':[],'切换':[],'定位':[]}
def save(): (B/'放映验证.json').write_text(json.dumps(R,ensure_ascii=False,indent=1))
def shot(p,tag,full=False):
 p.screenshot(path=str(B/(tag+'.jpg')),full_page=full,type='jpeg',quality=89)
def media(p):
 p.wait_for_function("room.open && !film.seeking && film.readyState>=2 && film.videoWidth>0 && !film.paused")
 p.evaluate('film.pause()')
 return p.evaluate("[film.videoWidth,film.videoHeight,film.duration,film.currentTime,key,id('save').download]")
def loaded(p):
 p.wait_for_function('Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)&&id("trailer").readyState>=2')
 assert not p.is_visible('#missing')
def go(p):
 p.goto(start.as_uri(),wait_until='domcontentloaded')
 loaded(p)
with sync_playwright() as pw:
 chrome=pw.chromium.launch(headless=True,channel='chrome',args=['--mute-audio','--disable-extensions'])
 try:
  p=chrome.new_page(offline=True,viewport={'width':1440,'height':900})
  p.on('request',lambda r:R['访问外网'].append(r.url) if r.url.startswith(('https:','http:')) else None)
  p.on('pageerror',lambda e:R['页面错误'].append(str(e)))
  p.set_default_timeout(20000)
  go(p)
  for x in set(p.evaluate("""[...document.querySelectorAll('a[href], img[src], video[src]')].map(e=>e.getAttribute('href')||e.getAttribute('src')).concat(Array.from(document.querySelectorAll('[poster]'),e=>e.getAttribute('poster'))).concat(Object.values(data).flatMap(a=>a.slice(1,3))).filter(Boolean)""")):
   if x[0]=='#':
    assert p.locator(x).count()==1,x
    continue
   row=unquote(urlsplit(x).path)
   if '--preview' in sys.argv and row.startswith('02-'):continue
   file=O/row
   assert not file.is_symlink() and file.is_file() and file.stat().st_size>10 and O in file.resolve().parents,row
   R['资源'].append(row)
  print('可用资源',len(R['资源']),flush=True)
  assert p.evaluate("document.getElementById('trailer').duration")==3
  p.wait_for_function("id('trailer').currentTime>1")
  p.evaluate("id('trailer').pause();id('trailer').currentTime=2.55")
  p.wait_for_function("!id('trailer').seeking")
  for w,h in [(1440,965),(1024,768),(768,1024),(390,844),(360,780),(320,650)]:
   p.set_viewport_size(dict(width=w,height=h))
   dim=p.evaluate("""[innerWidth,document.documentElement.scrollWidth,document.body.scrollHeight,[...document.querySelectorAll(".entry,.pill,.path,.thin,.card-label,footer,header,.bar")].filter(r=>r.clientWidth>0 && r.scrollWidth>r.clientWidth+2).map(r=>r.className)]""")
   R['尺寸'].append(dim);print(w,dim,flush=True)
   if w in (1440,390):shot(p,'放映'+str(w),True)
   if w==1440:shot(p,'离线放映室')
   if w==390:
    for pos in (715,1585):
     p.evaluate('window.scrollTo(0,'+str(pos)+')')
     p.wait_for_function('window.scrollY>='+str(pos-70))
     shot(p,'手机分段'+str(pos))
    p.evaluate('window.scrollTo(0,0)')
   assert dim[1]<=dim[0] and not dim[3],dim
  for w,h in [(1440,900),(390,844)]:
   p.set_viewport_size(dict(width=w,height=h))
   for which in ['show','mv','making','note','space','guess','op']:
    opt='a.key' if which=='show' else 'a[data-film='+which+']'
    p.locator(opt).first.click()
    init=media(p)
    assert init[4]==which and init[2]>2.95,init
    portrait=w<h and which in ('show','op','mv') or which in ('guess','making')
    assert (init[0]<init[1])==portrait,init
    assert p.evaluate('room.scrollWidth<=innerWidth&&room.scrollHeight<=innerHeight+3&&film.clientHeight>200')
    cues=p.evaluate('data[key][3]')
    assert len(cues)==p.locator('#jumps button').count()
    for i,(t,cap) in enumerate(cues):
     assert 0<=t<init[2]-.05
     if w<600 and i not in (0,len(cues)-1) and cap!='花娘':continue
     p.locator('#jumps button').nth(i).click()
     z=media(p)
     assert abs(z[3]-t)<.6,[which,cap,t,z]
     R['定位'].append([which,w,cap,t,round(z[3],3)])
     if w==1440 and cap=='谱线卷起' or w==390 and cap=='花娘':shot(p,'观影'+str(w))
    if p.locator('#switcher').is_visible():
     old=z[3]
     p.keyboard.press('v')
     p.wait_for_function('film.videoWidth!='+str(init[0])+'&&film.readyState>1&&!film.seeking')
     tk=p.evaluate("[film.videoWidth,film.videoHeight,film.duration,film.currentTime,id('save').download]")
     assert abs(tk[3]-old)<.08 and not p.evaluate("!film.paused") and tk[4]!=init[5],(tk,init,old)
     z=O/unquote(urlsplit(p.locator('#save').get_attribute('href')).path)
     assert z.is_file() and z.name==tk[4]
     R['切换'].append([init,tk])
    else:assert which in ('note','space','making','guess')
    p.locator('#quit').click()
    p.wait_for_function('!room.open&&film.paused&&!film.getAttribute("src")')
    print(which,w,len(cues),flush=True)
  for btn,w in [('wide',3840),('tall',1080)]:
   p.locator('a[data-screen="'+btn+'"]').click()
   info=media(p);assert info[0]==w,info
   p.keyboard.press('Escape')
   p.wait_for_function('!room.open&&film.paused&&!film.getAttribute("src")')
  assert not R['访问外网'] and not R['页面错误'],R['页面错误']
  with TemporaryDirectory(dir=B) as sub:
   q=Path(sub)/start.name;shutil.copy(start,q)
   p.goto(q.as_uri())
   p.wait_for_selector('#missing',state='visible')
   p.locator('a.key').click()
   p.wait_for_selector('#fileWarn',state='visible')
   assert '三作大屏与手机完整工程' in p.locator('#fileWarn').inner_text()
  R['缺包提示']=True
  print('完成核验',len(R['定位']),len(R['切换']),flush=True)
 finally:
  save();chrome.close()
