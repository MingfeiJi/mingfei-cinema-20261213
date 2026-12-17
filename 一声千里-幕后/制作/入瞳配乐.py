"""《眼里有灯》题签的 3 秒乐句。眼睫落下时留白，再用一组玻璃谐音托出水里的灯影。只用本机合成。"""
import numpy as np
from pathlib import Path
import sys,os,subprocess as sp
from scipy.signal import butter,sosfilt,fftconvolve
M=Path(__file__).resolve().parents[1]
D=M/'封面/底片';D.mkdir(exist_ok=True,parents=True)
rate=48000;length=rate*3;time=np.arange(length)/rate;tau=2*np.pi
rng=np.random.default_rng(9274)
a=np.zeros((length,2),np.float64)
def smooth(x):
 t=np.clip(x,0,1);return t*t*(3.-2.*t)
def pan(signal,p):
 a[:,0]+=signal*np.sqrt(.5-p*.5)
 a[:,1]+=signal*np.sqrt(.5+p*.5)
def air(lo,hi):
 n=sosfilt(butter(2,[lo,hi],fs=rate,btype='bandpass',output='sos'),rng.standard_normal(length))
 return n/np.std(n)
def call(at,f,gain,l,p,metal=False):
 t=np.maximum(0.,time-at);v=np.zeros_like(t)
 modes=[1,2.005,2.716,3.02,4.875,5.647,6.281] if metal else [1,2.001,3.002,4.003,5.009,6.018,7.022]
 for j,ratio in enumerate(modes):
  env=np.exp(-t/l*(1.+j*.356))*smooth(t/(.017/(1+.44*j)))
  detune=.091*(1.-np.exp(-17.*t))+.00081*np.sin(4.*tau*t)*f**.59
  v+=np.sin(tau*(t*f*ratio+detune*ratio**.42)+rng.uniform(-.146,.146))*env*[1.,.462,.176,.206,.137,.046,.052][j]
 if not metal:v+=air(900,6034)*.128*smooth(t/.003)*np.exp(-95*t)
 pan(gain*v,p)
# 画面从琥珀色压暗，闭眼后重新打开。半秒处保留一次呼吸。
call(.004,146.83,.142,.279,-.034)
call(.046,220.,.072,.216,.12)
call(.102,293.665,.045,.184,.106)
wind=air(340,1884)*.0142*np.exp(-((time-.468)/.112)**2)+air(1284,6173)*.00871*np.exp(-((time-.527)/.051)**2)
pan(wind,.68*np.tanh((time-.475)*18.))
v=np.maximum(0,time-.613);pan(.137*smooth(v/.06)*np.sin(tau*(v*73.416+.441*(1-np.exp(-16*v))))*np.exp(-1.08*v),-.01)
call(.63,220.,.179,.98,-.221)
call(.654,293.665,.151,1.114,.105)
call(.713,440.,.092,.556,-.222)
call(.835,659.256,.068,.414,.37,True)
call(1.176,880.,.041,.294,-.32,True)
call(1.417,587.33,.081,.69,.142,True)
call(1.72,369.994,.081,.54,-.08)
call(1.766,493.883,.066,.55,.131)
call(1.864,739.989,.047,.654,.352,True)
call(2.21,146.83,.117,.528,-.02)
call(2.229,293.665,.117,.507,.141)
call(2.271,440.,.068,.51,-.247)
call(2.322,587.33,.086,.68,.064,True)
for start in (1.028,1.528,1.915,2.36):
 e=time-start
 q=np.maximum(e,0)
 pan(.012*smooth(q/.015)*np.exp(-q*10.)*np.sin(tau*(1400*q-4.72*(1.-np.exp(-22.*q)))),rng.uniform(-.574,.574))
for i in range(3):
 p=.63*np.sin(time*1.199+i*2.)
 pan(.006*air(600,6777-i*1200)*np.exp(-((time-.868-.614*i)/.215)**2),p)
direct=a.copy()
for i in (0,1):
 m=air(168,6968)[:rate]*np.exp(-4.89*time[:rate])*smooth((time[:rate]-.028)/.04)
 m*=.257/np.linalg.norm(m)
 a[:,i]+=fftconvolve(m,.68*direct[:,i]+.402*direct[:,1-i])[:length]
 for t,gain in [(.043,.068),(.075,.067),(.133,.0541),(.291,.049)]:
  k=round(t*rate);a[k:,i]+=direct[:-k,1-i]*gain
a*=smooth((2.999-time)/.465)[:,None]*smooth(time/.021)[:,None]
a=np.tanh(2.789*a)
a*=float(os.getenv('GAIN','.592'))/np.abs(a).max()
p=M/'检片'/'瞳里'/'窗灯.wav'
p.parent.mkdir(exist_ok=True,parents=True)
sp.run(['ffmpeg','-nostdin','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','pipe:0','-c:a','pcm_s24le',p],input=a.astype('<f4').tobytes(),check=True)
dest=D/'瞳里.wav'
if '收声'in sys.argv:
 assert not dest.exists() or dest.read_bytes()==p.read_bytes()
 if not dest.exists():p.rename(dest)
print('配乐完成',len(a))
