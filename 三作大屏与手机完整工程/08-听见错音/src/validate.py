"""Read back the encoded release. Key positions checked against the independent performance log.
Uses the film cue schedule for in/out points, never the canvas drawing code.
"""
from pathlib import Path
import math,os,json,subprocess as sp,hashlib
import numpy as np
from scipy.io.wavfile import read
from scipy.signal import correlate
os.chdir(Path(__file__).parent.parent)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
plan=json.loads(Path('work/cues.json').read_text())
truth=json.loads(Path('src/truth.json').read_text())
score=json.loads(Path('src/reference.js').read_text().split('=',1)[1].strip().strip(';'))
p=Path('preview.mp4')
probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,pix_fmt,width,height,avg_frame_rate,nb_frames,channels,sample_rate:format=duration,size','-of','json',p]))
v,a=probe['streams']
assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['width']==1920 and v['height']==1080
assert int(v['nb_frames'])==plan['end'] and a['codec_name']=='aac' and a['channels']==2
fps=plan['fps'];assert v['avg_frame_rate']==str(fps)+'/1'
raw=p.read_bytes();assert 0<raw.index(b'moov')<raw.index(b'mdat')
ff=['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(p)]
sr,orig=read('work/mix.wave')
ref=orig.mean(axis=1)/32768
out=np.frombuffer(sp.check_output(ff+['-map','0:a:0','-ac','1','-ar',str(sr),'-f','f32le','-']),'<f4')
def sync(t,d):
 start=int(round(t*sr))
 win=round(d*sr)
 lo=max(0,start-round(sr*.105))
 target=ref[start:start+win]
 span=out[lo:start+win+round(sr*.105)]
 xc=correlate(span,target,'valid',method='fft')
 lag=int(np.argmax(xc))
 seg=span[lag:lag+len(target)]
 return {'t':round(t,3),'offsetSamples':int(lo+lag-start),'correlation':round(float(np.corrcoef(target,seg)[0,1]),6)}
audio=[sync(q['start']/fps+.14,.89) for q in plan['cues'] if q['mode']!='final']
# Downsample only the keyboard. Bounded memory for reading the whole movie.
rows=[]
with sp.Popen(ff+['-map','0:v','-an','-filter_threads','1','-vf','crop=1920:270:0:674,scale=480:68','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE) as pipe:
 for frame in range(plan['end']):
  data=pipe.stdout.read(480*68*3)
  assert len(data)==480*68*3
  rgb=np.frombuffer(data,np.uint8).reshape(68,480,3)
  rows.append(np.stack([rgb[19:23].mean(axis=0),rgb[47:51].mean(axis=0)]))
 assert pipe.wait()==0
rows=np.stack(rows)
def readings(m):
 # C5 is the white key at the centre. Black keys are halfway between white keys.
 semis=[0,.5,1,1.5,2,3,3.5,4,4.5,5,5.5,6]
 step=semis[m%12]+(m//12-6)*7
 x=round(240+step*480/24.35)
 k=0 if step%1 else 1
 rr,gg,bb=rows[:,k,x-3:x+3,:].mean(axis=1).T
 return (rr-bb>76)&(rr>133), (rr-gg>84)&(rr-gg>(gg-bb)*1.42)&(rr>140)
def expected():
 errors=[(i,q) for i,q in enumerate(truth) if q['m']!=score[i]['m']]
 for q in plan['cues']:
  mode=q['mode'];start=q['start']/fps
  if mode=='overview':
   for (i,r),clip in zip(errors,plan['echo']):
    yield start+clip['time']+r['t']-clip['at'],r['m'],True,mode,i
   continue
  if mode=='final':continue
  for i,r in enumerate(truth):
   dt=r['t']-q['at']
   if dt<0 or dt>q['frames']/fps-{'original':.11,'take':.17}.get(mode,0)-.015:continue
   orig=mode in ('original','coda')
   pitch=score[i]['m'] if orig else r['m']
   yield start+dt,pitch,mode=='take' and pitch!=score[i]['m'],mode,i
check=[]
for at,m,wrong,mode,i in expected():
 lit,red=readings(m)
 probeAt=round((at+.132)*fps)
 found=bool(lit[probeAt]);colorOK=bool(red[probeAt])==wrong if found else False
 k=round(at*fps)
 on=next((j for j in range(max(0,k-1),k+6) if lit[j] and (not wrong or red[j])),None)
 check.append(dict(mode=mode,index=i,t=round(at,4),m=m,expectedRed=wrong,lit=found,colorOK=colorOK,firstLightMs=None if on is None else round((on/fps-at)*1000,2)))
onsets=[x['firstLightMs'] for x in check if x['firstLightMs'] is not None]
summary=dict(verified=sum(x['lit'] and x['colorOK'] for x in check),n=len(check),red=sum(x['expectedRed'] for x in check),
             medianFirstLightMs=round(float(np.median(onsets)),1),maxFirstLightMs=max(onsets),
             maxAudioOffsetSamples=max(abs(x['offsetSamples']) for x in audio),minAudioCorrelation=min(x['correlation'] for x in audio),
             monoDownmixPeakDbfs=round(20*math.log10(max(1e-10,np.max(np.abs(out)))),2))
report=dict(sha256=sha(p),posterFrame=plan['posterFrame'],posterSHA256=sha('poster.jpg'),probe=probe,faststart=True,summary=summary,alignment=audio,keys=check)
Path('tests/movie.json').write_text(json.dumps(report,indent=1))
print(summary)
print([q for q in check if not q['lit'] or not q['colorOK'] or q['firstLightMs'] is None])
assert summary['verified']==summary['n'] and len(onsets)==len(check)
assert summary['maxAudioOffsetSamples']<sr*.01 and summary['minAudioCorrelation']>.95

