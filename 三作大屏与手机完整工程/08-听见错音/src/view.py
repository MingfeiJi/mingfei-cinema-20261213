from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,os,base64,json
os.chdir(Path(__file__).parent.parent)
def open_page(p):
 shells=sorted(Path.home().glob('Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))
 b=p.chromium.launch(executable_path=str(shells[-1]) if shells else None,args=['--autoplay-policy=no-user-gesture-required','--disable-gpu','--renderer-process-limit=1'])
 v=b.new_page(viewport={'width':1920,'height':1080},accept_downloads=True)
 v.on('console',lambda x: print(x.type,x.text) if x.type=='error' else None)
 v.on('pageerror',lambda x:print('ERROR',x))
 v.goto(Path('index.html').absolute().as_uri());assert v.evaluate('ready')
 return b,v
def snap(v,name):
 Path('work/'+name+'.png').write_bytes(v.screenshot())
if __name__=='__main__':
 with sync_playwright() as p:
  b,v=open_page(p);print(v.evaluate('blind.notes.length'))
  snap(v,'a')
  v.evaluate('actions.seek(4.98)');snap(v,'b')
  v.evaluate('actions.overview()');v.wait_for_timeout(620);print(v.evaluate('sceneState.grade'));snap(v,'c')
  v.evaluate('actions.seek(10.68);sceneState.compare=true;sceneState.focus=2;draw(sceneState)');snap(v,'d')
  v.set_viewport_size({'width':440,'height':700});v.wait_for_timeout(150);snap(v,'mobile')
  v.evaluate('actions.overview()');v.wait_for_timeout(600);snap(v,'mobile2')
  b.close()
