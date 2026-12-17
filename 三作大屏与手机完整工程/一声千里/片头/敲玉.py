"""为片头另奏三秒的声音。双声道、48 kHz、24 位，不引用外部采样。"""
import numpy as np, pathlib,sys,subprocess as sp
from scipy.signal import butter,sosfilt,fftconvolve
D=pathlib.Path(__file__).resolve().parent
s=48000
n=3*s
t=np.arange(n)/s
pi=np.pi;dt=2*pi
g=np.zeros((n,2))
rng=np.random.default_rng(4981)
def mix(tonal,pos):
 g[:]+=tonal[:,None]*np.array([np.cos(.25*pi*(1+pos)),np.sin(.25*pi*(1+pos))])
def soft(x):return .5-.5*np.cos(pi*np.clip(x,0,1))
def wind(lo,hi):
 b=sosfilt(butter(3,[lo,hi],btype='bandpass',fs=s,output='sos'),rng.standard_normal(n))
 return b/b.std()
def bell(start,hz,power,dur,pos=0,tap=True):
 p=t-start
 u=np.maximum(p,0)
 snd=np.zeros_like(t)
 for k,r,m in [(1,1,1),(2.005,.34,1.43),(2.751,.158,2.92),(3.972,.125,3.36),(5.98,.056,4.1),(7.05,.022,6.2)]:
  snd+=r*np.sin(dt*k*hz*u+.011*np.sin(47*u)+k*.152)*np.exp(-m*u/dur)
 if tap:snd+=.18*wind(460.,2900.)*np.exp(-92.*u)
 mix(power*snd*soft(u/.0037),pos)
def ring(start,hz,power,pos):
 gate=soft((t-start)/.304)*soft((2.96-t)/1.32)
 mix(power*gate*np.sin(hz*t*dt+.18*np.sin(8.6*t)),pos)
mix(wind(63,436)*soft(t/.18)*np.exp(-t*3.017)*.044,.0)
mix(wind(420.,2288.)*np.exp(-((t-.54)/.361)**2)*.009,-.471)
mix(wind(525.,3976.)*np.exp(-((t-1.29)/.316)**2)*.011,.46)
mix(wind(151.,1073.)*np.exp(-((t-1.41)/.618)**2)*.017,.21)
mix(.327*np.sin(dt*(73.415*t+1.19*(1.-np.exp(-25*t))))*soft(t/.014)*np.exp(-2.49*t),0.)
for h,a,p in [(146.832,.077,-.16),(220.,.051,.161),(293.664,.043,.421),(369.994,.016,-.47),(440.011,.021,.567),(587.329,.016,-.7)]:ring(.06,h,a,p)
for h,o,amp,dur,pos in [(587.33,.066,.246,.617,-.29),(880.,.411,.112,.512,.09),(1174.66,1.264,.236,.753,.21),(1479.97,1.736,.152,.52,.335),(1760.,1.85,.077,.436,.58),(220.,1.265,.194,.68,-.066),(293.66,1.704,.116,.56,.02),(2936.64,2.741,.042,.114,.38)]:
 bell(o,h,amp,dur,pos)
for i in range(16):
 k=[1174.659,1479.977,1760.,2217.46,2349.321][i%5]
 bell(.24+.051*i+rng.uniform(.0,.038),k*.5**int(i%7==0),.0063+.011*np.sin(i*.233)**2,.282,-.83+.096*i,False)
for ch in (0,1):
 src=g[:,ch].copy();other=g[:,1-ch].copy()
 ir=wind(240.,6983.)[:s]*soft((t[:s]-.021)/.04)*np.exp(-t[:s]*5.6)
 ir*=.235/np.linalg.norm(ir)
 g[:,ch]+=fftconvolve(.64*src+.362*other,ir)[:n]
 for delay,intensity in [(.081,.103),(.174,.096),(.294,.066)]:
  a=int(s*delay);g[a:,ch]+=other[:-a]*intensity
g*=soft((2.997-t)/.437)[:,None]
g*=.77/np.max(abs(g))
out=D/'抬眸.wav'
sp.run(['ffmpeg','-nostdin','-y','-loglevel','error','-f','f32le','-ar','48000','-ac','2','-i','pipe:','-c:a','pcm_s24le',out],input=g.astype('<f4').tobytes(),check=True)
