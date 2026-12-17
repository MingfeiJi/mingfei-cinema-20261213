"""为 72 帧的题签配弹弦、轻铃和花瓣划过的气音。声源都用振荡器、随机气流和混响合成。"""
import numpy as np,subprocess as sp
from scipy.signal import butter,sosfilt,fftconvolve
from pathlib import Path
M=Path(__file__).resolve().parents[1]
D=M/'封面/底片';D.mkdir(exist_ok=True,parents=True)
s=48000;n=3*s;t=np.arange(n)/s
rng=np.random.default_rng(34114)
a=np.zeros((n,2),float);tau=2*np.pi
def wind(low,high):
 x=sosfilt(butter(3,(low,high),btype='bandpass',fs=s,output='sos'),rng.standard_normal(n))
 return x/np.sqrt((x*x).mean())
def pan(y,pos):
 v=np.pi*.25*(1+np.clip(pos,-1.,1.))
 a[:,0]+=y*np.cos(v);a[:,1]+=y*np.sin(v)
def up(u):
 x=np.clip(u,0.,1.)
 return x*x*(3.-2.*x)
def silk(when,note,volume,pos,ring=.77,pitch=.0):
 z=np.maximum(0,t-when);tone=np.zeros_like(z)
 vib=np.sin(tau*4.1*z)*up((z-.15)/.66)
 for j in range(1,18):
  B=j*j*.000211
  hz=note*j*np.sqrt(1+B)
  strength=np.sin(np.pi*.317*j)*np.sin(np.pi*.362*j)*.88/(j**1.29)
  phase=hz*z+.034*j*(1.-np.exp(-z*29.))+j*.013*vib+pitch*j*(z-.081*(1-np.exp(-z/.081)))
  sig=np.sin(tau*phase)+.068*np.sin(tau*phase*1.0039)
  tone+=strength*sig*np.exp(-z*(2.17+j*.596)/ring)
 y=tone*up(z/.004)+wind(1342,8690)*np.exp(-z*101.)*up(z/.002)*.041
 pan(y*volume,pos)
def pin(at,hz,gain,x):
 u=np.maximum(t-at,0)
 w=np.zeros(n)
 for a1,h,d in [(1,1,.491),(.28,2.36,.256),(.131,3.97,.18),(.035,6.69,.1)]:
  w+=a1*np.exp(-u/d)*np.sin(tau*(u*hz*h+.076*(1-np.exp(-62*u))))
 pan(w*gain*up(u/.008),x)
for row in [(0.031,146.83,.63,-.12,2.,.32),(.105,293.66,.435,-.31,1.51,.44),(.347,440.,.267,-.061,1.34,.241),(.594,493.88,.203,.22,.96,.72),(.81,587.33,.239,.44,.96,.485),(1.316,880.,.195,.35,1.67,-1.0),(1.687,293.66,.39,.015,1.88,-.085),(1.768,369.99,.277,.171,1.2,.0),(1.87,739.98,.144,.396,1.2,-.371),(2.318,587.33,.093,-.5,1.73,.133)]:silk(*row)
for row in [(.033,1174.66,.041,-.45),(.223,1479.977,.026,-.32),(.812,2349.32,.018,.438),(1.054,2959.94,.023,-.083),(1.286,1760.,.047,.264),(1.658,880.,.043,-.258),(1.769,1174.66,.037,.26),(2.176,2217.46,.021,.648),(2.457,1760.,.026,.19),(2.605,1479.97,.0093,-.37)]:pin(*row)
for j in range(13):
 tm=.58+.063*j+.06*rng.random()
 pin(tm,2**(rng.choice([0,2,5,7,10])/12)*1174.66,.004+rng.random()*.0065,-.684+.113*j)
for at,wide,low,hi,gain in [(.81,.194,238,1321,.011),(1.015,.119,1584,4971,.00841),(1.039,.139,353,1090,.0103),(1.224,.302,917,9200,.00438),(2.244,.341,192,447,.0062)]:
 pan(wind(low,hi)*gain*np.exp(-((t-at)/wide)**2),np.tanh(4.14*(t-at))*.641)
u=np.maximum(t-.876,0)
pan(.145*up(u/.086)*np.exp(-u*3.72)*np.sin(tau*(u*73.416+1.14*(1-np.exp(-18.*u)))),0.)
src=a.copy()
for j in (0,1):
 ir=wind(254,6262)[:s]*up((t[:s]-.024)/.05)*np.exp(-5.12*t[:s])
 ir*=.2815/np.linalg.norm(ir)
 a[:,j]+=fftconvolve(ir,.647*src[:,j]+.437*src[:,1-j])[:n]
 for dt,gain in [(.059,.093),(.099,.071),(.173,.051),(.328,.038)]:
  k=round(dt*s)
  a[k:,j]+=src[:-k,1-j]*gain
a*=up((2.998-t)/.441)[:,None]*up(t/.022)[:,None]
a=np.tanh(a*1.47)
a*=.542/np.abs(a).max()
f=D/'花雨.wav'
sp.run(['ffmpeg','-nostdin','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','pipe:0','-c:a','pcm_s24le',str(f)],input=a.astype('<f4').tobytes(),check=True)
print(f.name,len(a),float(abs(a).max()))
