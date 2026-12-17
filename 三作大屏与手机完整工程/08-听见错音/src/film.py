"""Render the live Canvas at fixed sample-clock times, then mux its piano performance."""
from view import *
import time,math
import subprocess as sp
import numpy as np
from scipy.signal import fftconvolve
from scipy.io.wavfile import read,write
FPS=30;sr=44100
Path('work').mkdir(exist_ok=True)
def short_room():
 # The same pseudo-random stream and return level are used by the browser convolver.
 seed=20261213
 ir=np.zeros((int(sr*.64),2),dtype=np.float32)
 for ch in [0,1]:
  prev=0
  for i in range(len(ir)):
   seed=(seed*1664525+1013904223)&0xffffffff
   prev=.76*prev+seed/4294967296-.5
   if i>=sr*.022:ir[i,ch]=prev*math.exp(-i*6.5/sr)
  ir[:,ch]*=.132/np.sqrt(np.sum(ir[:,ch].astype(float)**2))
 return ir
def soundtrack(plan):
 audio=np.zeros((int(plan['end']*sr/FPS),2))
 banks={k:read('work/'+k+'.wave')[1].astype(float)/32768 for k in ('original','take')}
 for q in plan['cues']:
  mode=q['mode']
  if mode=='final':continue
  if mode=='overview':
   ir=short_room()
   for note in plan['echo']:
    start=round((q['start']/FPS+note['time'])*sr)
    at=round(note['at']*sr);n=round(note['length']*sr)
    clip=banks['take'][at:at+n].copy()*note['level']
    attack=round(note['rise']*sr);release=round(note['release']*sr)
    clip[:attack]*=np.linspace(0,1,attack)[:,None]
    clip[-release:]*=np.linspace(1,0,release)[:,None]
    room=fftconvolve(clip,ir,axes=0)
    room[:len(clip)]+=clip
    audio[start:start+len(room)]+=room
   continue
  start=round(q['start']*sr/FPS);at=round(q['at']*sr);dur=q['frames']/FPS
  name='original' if mode in ('original','coda') else 'take'
  extra={'coda':0,'blind':1.04,'original':-.11,'take':-.17}[mode]
  a=banks[name][at:at+round(sr*(dur+extra))].copy()
  attack=int(.042*sr);release=int((.145 if mode in ('take','original') else .39)*sr)
  a[:attack]*=(.5-.5*np.cos(np.linspace(0,np.pi,attack)))[:,None]
  a[-release:]*=(.5+.5*np.cos(np.linspace(0,np.pi,release)))[:,None]
  if mode in ('take','original'):
   # Short stereo room bloom prevents a cut across a ringing string.
   rng=np.random.default_rng(2026)
   x=np.arange(round(.68*sr))/sr
   ir=np.cumsum(rng.normal(size=(len(x),2)),axis=0)
   ir[6:]-=ir[:-6];ir*=np.exp(-x[:,None]*6.2);ir[:550]=0
   ir*=.154/np.sqrt(np.sum(ir**2,axis=0))
   tail=fftconvolve(a,ir,axes=0);tail[:len(a)]+=a;a=tail
  audio[start:start+len(a)]+=a
 write('work/mix.wave',sr,(np.clip(audio,-.995,.995)*32767).astype(np.int16))
def output(v,plan):
 soundtrack(plan)
 count=plan['end']
 cmd=['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-threads','1','-f','image2pipe','-framerate',str(FPS),'-vcodec','mjpeg','-i','-','-i','work/mix.wave','-map','0:v','-map','1:a','-filter_threads','1','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-crf','16','-preset','veryfast','-threads','2','-c:a','aac','-b:a','192k','-movflags','+faststart','-metadata','title=听见错音 · 山雨初歇','-metadata','artist=听见错音 | Piano samples © Alexander Holm (CC BY 3.0)','-metadata','comment=Salamander Grand Piano v3 by Alexander Holm. Edited and mixed. https://archive.org/details/SalamanderGrandPianoV3 https://creativecommons.org/licenses/by/3.0/','-y','-f','mp4','work/movie.part']
 start=time.time()
 with sp.Popen(cmd,stdin=sp.PIPE) as pipe:
  for i in range(count):
   if i==0 or not any(q['mode'] in ('overview','final') and q['start']+(84 if q['mode']=='overview' else 13)<i<q['start']+q['frames'] for q in plan['cues']):
    data=v.evaluate('(i)=>display(i)',i)
   pipe.stdin.write(base64.b64decode(data))
   if i%90==0: print(i,count,round(time.time()-start,2),flush=True)
  pipe.stdin.close()
  assert pipe.wait()==0
 os.replace('work/movie.part','preview.mp4')
 frame=plan['posterFrame']
 sp.check_call(['ffmpeg','-nostdin','-v','error','-threads','1','-i','preview.mp4','-filter_threads','1','-vf',f'select=eq(n\\,{frame})','-frames:v','1','-q:v','1','-y','work/poster.part.jpg'])
 os.replace('work/poster.part.jpg','poster.jpg')
 print('done',round(time.time()-start,2))
with sync_playwright() as pp:
 b,v=open_page(pp)
 v.add_script_tag(path='src/performance.js')
 plan=v.evaluate('prepare('+str(FPS)+')')
 first=next(q for q in plan['cues'] if q['mode']=='take')
 plan['posterFrame']=first['start']+round((plan['echo'][0]['at']+.018-first['at']+.12)*FPS)
 print(plan,flush=True)
 Path('work/cues.json').write_text(json.dumps(plan,indent=2))
 if '--inspect' in sys.argv:
  soundtrack(plan)
  for k,q in enumerate(plan['cues']):
   offset=(2.86 if q['mode']=='overview' else .97) if q['focus']<0 else v.evaluate('i=>sceneState.errors[i].played.t',q['focus'])-q['at']+.165
   v.evaluate('i=>display(i,false)',int(q['start']+offset*FPS))
   Path('work/look%d.jpg'%k).write_bytes(v.screenshot(type='jpeg',quality=94))
 else:output(v,plan)
 b.close()

