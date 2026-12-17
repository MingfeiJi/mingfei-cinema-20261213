from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,json,os,subprocess as sp,traceback
work=Path(__file__).resolve().parent
test='--test' in sys.argv
base=work/'放映试台' if test else Path(os.environ.get('THEATRE',work.parent)).resolve()
out=work/('界面预检' if test else '影院验收')
out.mkdir(exist_ok=True)
f=base/'大屏放映.html'
def verify(short=False):
 films=json.loads((work/'片单.json').read_text())
 report={'宽度':[],'媒体':[],'跳转':[],'原件':[],'错误':[],'网络':[],'切换':[]}
 with sync_playwright() as pw:
  b=pw.chromium.launch(channel='chrome',headless=True,args=['--mute-audio','--disable-extensions','--disable-background-networking'])
  p=b.new_page(viewport={'width':1440,'height':932},offline=True)
  p.set_default_timeout(90000)
  p.on('pageerror',lambda e:report['错误'].append(str(e)))
  p.on('request',lambda r:report['网络'].append(r.url) if r.url.startswith(('http:','https:')) else None)
  p.on('requestfailed',lambda r:report['错误'].append(r.url) if r.resource_type in ['script','image','document'] else None)
  go=p.goto;js=p.evaluate;wait=p.wait_for_function;key=p.keyboard.press
  def still():
   wait("m.readyState>=2&&!m.seeking&&!loading&&document.images.length==6&&Array.from(document.images).every(i=>i.complete&&i.naturalWidth>100)")
  def sel(url):
   go(f.as_uri()+url,wait_until='domcontentloaded');still()
  def inspect(label):
   v=js('''[row.key,m.videoWidth,m.videoHeight,m.duration,m.currentTime,mode,document.body.classList.contains("clean"),document.documentElement.scrollWidth,innerWidth,document.querySelector(".select.active b").innerText,document.querySelector("#download").getAttribute("href"),document.querySelector("#download").download,vertical]''')
   assert v[7]<=v[8]+1,v
   a=next(q for q in films if q['key']==v[0])
   assert a['name']==v[9] and a['phone' if v[12] else 'alt' if v[5] else 'main']==v[10] and v[11].endswith('.mp4'),v
   if not test:
    assert 0<abs(v[3]-a['frames']/a['fps'])+.0001<.02
    assert (v[1],v[2])==((1080,1920) if v[0]=='guess' or v[12] else ((1920,1080) if v[5] else (3840,2160))),v
    assert (base/v[10]).is_file()
    report['原件'].append(v[10])
   report['媒体'].append([label]+v[:9])
   return v
  def snap(label):
   p.screenshot(type='jpeg',quality=89,path=out/(label+'.jpg'),full_page=True,animations='disabled')
  sel('')
  for w,h in ([(1440,932),(390,844)] if short else [(1440,932),(1024,768),(768,1024),(390,844),(360,800)]):
   p.set_viewport_size({'width':w,'height':h});p.wait_for_timeout(50)
   s=inspect('屏幕');report['宽度'].append(w);snap(str(w)+'首屏')
  p.set_viewport_size({'width':390,'height':844})
  p.locator('#reels button').nth(2).click();still()
  v=inspect('竖屏');assert v[0]=='guess';snap('390竖屏')
  p.locator('#hit').click();wait('!m.paused&&m.currentTime>.1')
  key('Space');wait('m.paused')
  key('h');wait("document.body.classList.contains('clean')&&getComputedStyle($('bar')).display==='none'")
  key('Escape');wait("!document.body.classList.contains('clean')")
  p.set_viewport_size({'width':1440,'height':932})
  for i,film in enumerate(films):
   key(str(i+1));still()
   v=inspect('换片');assert v[0]==film['key']
   for j,(at,what) in enumerate(film['cues']):
    if short and j!=len(film['cues'])//2:continue
    p.locator('#chapters button').nth(j).click()
    wait('!m.paused&&m.readyState>=2&&!m.seeking&&m.currentTime>='+str(at-.03))
    js("m.pause()");t=js('m.currentTime')
    assert at-.035<=t<=at+1.71,(at,t)
    report['跳转'].append([film['key'],what,at,round(t,3)])
   if 'alt' in film:
    key('b');still();v2=inspect('切换');assert v2[5] and abs(v2[4]-t)<.05,(v2,t)
    p.locator('#swap').click();still();v3=inspect('切回');assert not v3[5] and abs(v3[4]-t)<.05
    report['切换'].append([film['key'],t,v2[4],v3[4]])
   if 'phone' in film:
    p.locator('#rotate').click();still();v4=inspect('竖拍');assert v4[12] and abs(v4[4]-t)<.05,(v4,t)
    key('v');still();v5=inspect('横拍');assert not v5[12] and abs(v5[4]-t)<.05,(v5,t)
   print(film['key'],'跳转',len(report['跳转']),flush=True)
  sel('?film=show&t=16.41667&h=1');v=inspect('无界面定位')
  assert v[6] and abs(v[4]-16.41667)<.04
  snap('1440藏界面');key('h')
  key('ArrowRight');still();assert abs(js('m.currentTime')-16.4617)<.02
  key('ArrowLeft');still();assert abs(js('m.currentTime')-16.42)<.02
  key('m');assert js('m.muted');key('m');assert js('!m.muted')
  sel('?film=show&v=phone&t=27.2');v=inspect('竖向联映');assert v[12] and abs(v[4]-27.2)<.026
  snap('1440竖版')
  sel('?film=show&v=alt&t=31');v=inspect('解说入口');assert v[5] and abs(v[4]-31)<.03
  sel('?film=orbit&t=34.2');v=inspect('冰环入口');assert v[0]=='orbit' and abs(v[4]-34.2)<.03
  snap('1440破晓')
  if not test:
   for link in p.locator('a').evaluate_all("nodes=>nodes.map(v=>v.getAttribute('href'))"):
    assert (base/link).is_file(),link
   go((base/'08-听见错音/index.html').as_uri(),wait_until='domcontentloaded')
   wait("document.body.innerText.includes('听吉他')||!!document.querySelector('canvas')")
   p.wait_for_timeout(350)
   snap('1440听谱')
  b.close()
 assert not report['错误'] and not report['网络'],report
 (out/'离线检查.json').write_text(json.dumps(report,ensure_ascii=False,indent=1))
 print('核查',len(report['宽度']),'种宽度',len(report['跳转']),'处跳转',len(set(report['原件'])),'部视频',flush=True)
if __name__=='__main__':verify('--quick' in sys.argv)
