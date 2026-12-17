"""Generate A/B takes of an original 6/8 miniature. No signal analysis in this file."""
from pathlib import Path
import json, subprocess as sp, os, re, base64
from zipfile import ZipFile
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io.wavfile import write
os.chdir(Path(__file__).parent.parent)
Path('work').mkdir(exist_ok=True)
Path('media').mkdir(exist_ok=True)
archive=ZipFile('src/samples.zip')
rng=np.random.default_rng(406)
S=44100
# Ink after rain. Tonal center A minor, rising sequence, interrupted cadence.
bars=[
 [(69,1),(72,1),(76,1),(79,2),(76,1)],
 [(77,2),(76,1),(74,1),(72,1),(69,1)],
 [(67,1),(72,1),(76,1),(79,1),(76,1),(72,1)],
 [(71,2),(74,1),(69,2),(67,1)],
 [(69,1),(72,1),(76,1),(81,2),(79,1)],
 [(77,1),(76,1),(74,1),(72,2),(69,1)],
 [(71,1),(74,1),(77,1),(76,2),(71,1)],
 [(69,6)]]
# Two versions share tempo, note lengths, velocity and accompaniment.
wrong={(1,0):75,(3,0):72,(5,3):71}
harmony=[
 [45,52,60,64,60,52],[41,48,57,60,57,48],
 [48,55,60,64,55,52],[43,50,59,62,57,50],
 [45,52,60,64,60,52],[41,48,57,60,57,48],
 [40,47,56,62,59,52],[33,45,52,60,64,69]]
# 6 eighth notes per bar. Slightly hold the fourth and eighth bars.
t=[.295]
for b,stretch in enumerate([1.01,.986,.949,1.1,.914,.99,1.045,1.135]):
 for p,feel in enumerate([1.052,.931,.99,1.078,.925,1.022]):
  t.append(t[-1]+.3125*stretch*feel*(1.26 if b==6 and p>3 else 1.09 if b==3 and p>3 else 1))
# Each bar follows a phrase contour. The fourth leans into the last breath,
# the fifth is a close response, and the upper-sixth resolution is pianissimo.
touch=[[.68,.67,.76,.92,.64],[.82,.60,.72,.61,.52],[.65,.67,.73,.87,.61,.48],
       [.61,.68,.60,.43],[.79,.76,.89,1,.72],[.84,.68,.59,.73,.51],
       [.69,.78,.92,.73,.49],[.61]]
ref=[];truth=[];perf=[]
for b,bar in enumerate(bars):
 p=0
 for i,(m,u) in enumerate(bar):
  x=6*b+p
  amp=touch[b][i]*rng.uniform(.978,1.018)
  st=t[x]+rng.normal(0,.008)+(0.022 if p==0 and b in [1,3,6,7] else 0.)
  dur=(t[x+u]-t[x])*(.84 if p>=5 or (b==3 and p>=3) else .971)
  ref.append(dict(m=m,b=b,p=p,u=u,t=round(t[x],4),d=round(t[x+u]-t[x],4)))
  truth.append(dict(m=wrong.get((b,i),m),t=round(st,5),d=round(dur,5)))
  perf.append((st,dur,m,truth[-1]['m'],amp))
  p+=u
T=t[-1]+.62
Path('src/reference.js').write_text('window.SCORE='+json.dumps(ref,separators=(',',':'))+';\n')
Path('src/truth.json').write_text(json.dumps(truth,indent=1))
# For local judging only, kept out of audio, analyzer and song metadata.
Path('src/key.js').write_text('window.KEY='+json.dumps(truth,separators=(',',':'))+';\n')
sample={}
def fetch(f):
 a=np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-loglevel','error','-threads','1','-i','pipe:0','-ar',str(S),'-ac','2','-t','4','-f','f32le','-'],input=archive.read(str(f))),np.float32).reshape(-1,2)
 nz=np.where(abs(a).max(axis=1)>.023*np.max(abs(a)))[0]
 a=a[max(0,nz[0]-74):].astype(float)
 return a/np.sqrt((a[:7200]**2).mean())*.18
for f in sorted(Path(x) for x in archive.namelist() if x.startswith('piano/')):
 k=12*(int(f.stem[-1])+1)+dict(C=0,Ds=3,Fs=6,A=9)[f.stem[:-1]]
 sample[k]=fetch(f)
def render(bank,m,dur,amp,soft=False):
 k=min(bank,key=lambda x:abs(x-m))
 r=2**((m-k)/12)
 a=bank[k]; z=np.arange(min(int((dur+1.2)*S),int((len(a)-1)/r)))*r
 y=np.stack([np.interp(z,np.arange(len(a)),v) for v in a.T],axis=-1)
 c=(805 if soft else 1430+amp*amp*2320)
 y=sosfilt(butter(2,c,fs=S,output='sos'),y,axis=0)
 dt=np.arange(len(y))/S
 env=np.exp(-np.maximum(dt-dur,0)*(4.4 if soft else 10.5))
 env*=np.clip(dt/(.0048 if soft else .0028),0,1)
 # Pan from the perspective of the player. Preserve the sample's stereo image.
 pan=np.clip((m-60)*.011,-.27,.21)
 y*=np.sqrt([1-pan,1+pan])
 return y*amp*env[:,None]
def room(n,decay):
 dt=np.arange(n)/S
 a=sosfilt(butter(2,3800,fs=S,output='sos'),rng.normal(size=(n,2)),axis=0)
 a*=np.exp(-dt[:,None]*decay)
 a[:int(.024*S)]=0
 a*=.154/np.sqrt((a*a).sum(axis=0))
 for i,delay in enumerate([.034,.047,.094,.149]):
  a[int(S*delay),i%2]+=.084-.009*i
 return a
ir=room(int(1.85*S),3.93)
def mix(track,x,y):
 a=round(x*S);l=min(len(track)-a,len(y));track[a:a+l]+=y[:l]
def close(track):
 b=fftconvolve(track,ir,axes=0)[:len(track)]+track
 b[:,-1]=.10*b[:,0]+.9*b[:,1]
 b[-S:]*=(np.cos(np.linspace(0,np.pi,S))*.5+.5)[:,None]
 return b
def save(name,track):
 a=np.round(track*32767).clip(-32767,32767).astype(np.int16)
 write('work/'+name+'.wave',S,a)
 if name in ('synth','guitar'):
  Path('tests').mkdir(exist_ok=True)
  Path('tests/'+name+'.wav').write_bytes(Path('work/'+name+'.wave').read_bytes())
 sp.check_call(['ffmpeg','-nostdin','-loglevel','error','-y','-i','work/'+name+'.wave','-c:a','libmp3lame','-b:a','192k','-f','mp3','work/'+name+'.data'])
ac=np.zeros((int(T*S),2))
for b,h in enumerate(harmony):
 for i,k in enumerate(h):
  x=6*b+i
  if b==7 and i>=4:continue
  gain=[.245,.131,.154,.129,.112,.094][i]*[1,.95,.90,.81,1.11,.92,.965,.94][b]
  mix(ac,t[x]+rng.normal(0,.009)-(.019 if i==0 else 0.),render(sample,k,min(t[6*b+6]-t[x],1.52),gain,True))
# Bend up the tails of the cadences with damper resonance.
for b in [0,2,4,6,7]:
 mix(ac,t[6*b]+.018,render(sample,harmony[b][0]-12,1.3,.105,True))
# A soft inner part anticipates the resolution and blooms after the top note.
for b,key,vol in [(0,57,.102),(1,53,.108),(2,52,.10),(3,55,.083),(4,57,.113),(5,57,.097),(6,56,.101),(7,52,.096)]:
 mix(ac,t[6*b]+.036,render(sample,key,1.18,vol,True))
takes=[]
for v in [0,1]:
 a=ac.copy()
 for start,duration,standard,sounded,amp in perf:
  mix(a,start,render(sample,[standard,sounded][v],duration,amp))
 takes.append(close(a))
scale=.90/max(np.max(abs(a)) for a in takes)
for name,a in zip(['original','take'],takes):save(name,scale*a)
data={k:base64.b64encode(Path('work/'+k+'.data').read_bytes()).decode() for k in ('original','take')}
Path('media/audio.js').write_text('window.AUDIO='+json.dumps(data)+';\n')
print(T,len(truth),max(abs(takes[1].ravel())),flush=True)
# An independent additive synthesis stress test with decaying inharmonic partials.
def synth(m,d):
 f=440*2**((m-69)/12); x=np.arange(0,d+.4,1/S)
 a=sum(amp*np.sin(x*2*np.pi*f*i*(1+.000047*i*i))*np.exp(-x*(1+.9*i)) for i,amp in enumerate([0,1,.41,.23,.115,.08,.055,.049]))
 a+=.042*np.exp(-145*x)*rng.normal(size=len(x))
 return (a*np.minimum(x/.004,1)*np.exp(-np.maximum(x-d,0)*18))[:,None]*.46
a=np.zeros_like(ac)
for start,duration,standard,sounded,amp in perf:mix(a,start,synth(sounded,duration)*amp)
save('synth',a)
# Use the exact recorded guitar samples where possible, resample missing keys.
if any(x.startswith('guitar/') for x in archive.namelist()):
 bank={m:fetch('guitar/'+str(m)+'.flac') for m in set(n['m'] for n in truth)}
 a=np.zeros_like(ac)
 for start,duration,standard,sounded,amp in perf:mix(a,start,render(bank,sounded,duration,amp))
 save('guitar',a*.89/abs(a).max())

