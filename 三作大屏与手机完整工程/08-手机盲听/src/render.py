"""Build one portrait movie from its local canvas. No network or horizontal video input.
Run from the film folder. 'proof' renders selected full-resolution frames. 'render' writes the cut.
"""
import os,sys,time,base64,json,wave,hashlib
from pathlib import Path
import subprocess as sp
for var in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
 os.environ[var]='1'
root=Path(__file__).resolve().parent.parent
os.chdir(root)
temp=root/'.cache'
temp.mkdir(exist_ok=True)
os.environ['TMPDIR']=str(temp)
from playwright.sync_api import sync_playwright
FPS=30
proof=Path('.proof');proof.mkdir(exist_ok=True)
metadata='Piano samples edited and mixed from Salamander Grand Piano v3 by Alexander Holm, CC BY 3.0. https://archive.org/details/SalamanderGrandPianoV3 https://creativecommons.org/licenses/by/3.0/ 共同选题 可达鸭、鸣飞。采样模拟。'
ff=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-threads','1']
def get_screen(shell):
 paths=sorted(Path.home().glob('Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))
 b=shell.chromium.launch(executable_path=str(paths[-1]) if paths else None,headless=True,args=[
 '--disable-gpu','--disable-background-networking','--no-zygote','--single-process','--renderer-process-limit=1',
 '--disable-dev-shm-usage','--disable-extensions','--mute-audio','--autoplay-policy=no-user-gesture-required'])
 p=b.new_page(viewport={'width':1080,'height':1920},device_scale_factor=1,offline=True)
 p.on('pageerror',lambda err:print('Page error:',err,flush=True))
 p.on('console',lambda m: print('Console:',m.text,flush=True) if m.type=='error' else None)
 p.goto((root/'src'/'stage.html').as_uri(),timeout=60000)
 plan=p.evaluate('ready')
 assert plan['width']==1080 and plan['height']==1920 and plan['FPS']==FPS
 assert p.evaluate('Array.from(document.fonts).some(f=>f.family==="Bravura"&&f.status==="loaded")')
 return b,p,plan
def pcm(page,plan):
 audio=base64.b64decode(page.evaluate('exportPCM()'))
 assert len(audio)==plan['frames']*plan['sampleRate']*4//FPS
 with wave.open(str(temp/'mix.wav'),'wb') as w:
  w.setparams((2,2,plan['sampleRate'],0,'NONE','NONE'));w.writeframes(audio)
 plan['mixSHA256']=hashlib.sha256(audio).hexdigest()
 plan['posterFrame']=round((next(q for q in plan['cuts'] if q['name']=='listen')['events'][2]['at']+.13)*FPS)
 (temp/'timing.json').write_text(json.dumps(plan,indent=1,ensure_ascii=False))
 print('frames',plan['frames'],'duration',plan['frames']/FPS,'poster',plan['posterFrame'],flush=True)
 for q in plan['cuts']:
  print(q['name'],q['frame'],'first',round(q['events'][0]['at'],3),'focus',*[round(n['at'],3) for n in q['events'] if n['index']==plan['focus']],flush=True)
def picture(page,i):
 return base64.b64decode(page.evaluate('i=>still(i)',i))
def proof_frames(page,plan):
 idx=[0,10,19,29,38,57,68,94,113,134,163,194,243,255,274,277,281,287,309,314,320,355,385,431,458,486,512,544,562,638]
 if len(sys.argv)>2:idx=[int(i) for i in sys.argv[2:]]
 for i in idx:(proof/f'p{i:03d}.jpg').write_bytes(picture(page,i))
 print('Proof',idx,flush=True)
def print_film(page,plan):
 movie=temp/'encoded.mp4'
 # Remove Chromium JPEG ICC side data before setting a single, explicit HD movie profile.
 cmd=ff+['-f','image2pipe','-framerate',str(FPS),'-vcodec','mjpeg','-i','-','-threads','1','-i',str(temp/'mix.wav'),
 '-map','0:v','-map','1:a','-filter_threads','1','-vf','sidedata=mode=delete:type=ICC_PROFILE,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
 '-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
 '-c:v','libx264','-preset','veryfast','-crf','15','-threads:v','2','-x264-params','lookahead-threads=1:keyint=60:colorprim=bt709:transfer=bt709:colormatrix=bt709',
 '-c:a','aac','-threads:a','1','-b:a','224k','-ar','44100','-ac','2','-movflags','+faststart+write_colr',
 '-metadata','title=听见错音 · 山雨初歇','-metadata','artist=可达鸭 × 鸣飞 | Piano samples © Alexander Holm (CC BY 3.0)','-metadata','comment='+metadata,
 '-y',str(movie)]
 start=time.monotonic()
 with sp.Popen(cmd,stdin=sp.PIPE) as enc:
  try:
   for i in range(plan['frames']):
    enc.stdin.write(picture(page,i))
    if i%75==0:print(i,'/',plan['frames'],round(time.monotonic()-start,2),'sec',flush=True)
  finally:
   enc.stdin.close()
  assert enc.wait()==0
 frame=plan['posterFrame']
 sp.check_call(ff+['-i',str(movie),'-filter_threads','1','-vf',f'select=eq(n\\,{frame})','-frames:v','1','-q:v','1','-threads:v','1','-y',str(temp/'cover.jpg')])
 os.replace(movie,'preview.mp4')
 os.replace(temp/'cover.jpg','poster.jpg')
 os.replace(temp/'timing.json','src/timing.json')
 print('Complete',round(time.monotonic()-start,2),'sec',flush=True)
def main():
 mode=sys.argv[1] if len(sys.argv)>1 else 'render'
 assert mode in ('proof','render','mix')
 with sync_playwright() as pp:
  b,p,plan=get_screen(pp)
  try:
   pcm(p,plan)
   if mode=='proof':proof_frames(p,plan)
   elif mode=='render':print_film(p,plan)
  finally:b.close()
if __name__=='__main__':main()

