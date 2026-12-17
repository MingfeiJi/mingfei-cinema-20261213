"""原声、拟音三轨对齐 24 帧时间线，导出 48 kHz / 24 bit 音频。"""
import numpy as np
from scipy import signal,ndimage
from scipy.io import wavfile
import subprocess
from score import H
S=48000
N=90*S
F=H/'配乐'
T=np.arange(N)/float(S)
def wav(filename):
 sr,y=wavfile.read(F/filename)
 assert sr==S and y.shape[1]==2
 return y.astype('f')/(max(abs(np.iinfo(y.dtype).min),1) if y.dtype.kind=='i' else 1.)
def put(x,name):
 f=F/name
 print(name,np.round(20*np.log10(max(1e-10,np.max(abs(x)))),3),'dBFS',flush=True)
 assert np.isfinite(x).all() and len(x)==N and np.max(abs(x))<=1.
 subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar','48000','-ac','2','-i','pipe:0','-c:a','pcm_s24le',str(f)],input=np.ascontiguousarray(x,dtype='f').tobytes(),check=True)
def curve(*pts):return np.float32(np.interp(T,*zip(*pts)))[:,None]
def db(value):return np.power(10.,value/20.)
def biquad(x,freq,q,gain):
 w=2*np.pi*freq/S; A=db(gain*.5); al=np.sin(w)/(2.*q)
 b=[1.+al*A,-2.*np.cos(w),1.-al*A];a=[1.+al/A,-2.*np.cos(w),1.-al/A]
 return signal.lfilter(b,a,x,axis=0).astype('f')
def highpass(x,f=22.):
 return signal.sosfilt(signal.butter(2,f,btype='highpass',fs=S,output='sos'),x,axis=0).astype('f')
def join(t):return int(round(S*t))
def master():
 raw=wav('花过虹桥-人声与伴奏.wav')
 theme=raw[:N].copy()
 # 在尾句回声中的气口接上原曲的两记琴音，给最后一次泛音留出衰减时间。
 j=join(86.29);cut=join(1.21);wing=join(.421)
 cue=raw[j+cut:N+cut].copy()
 cue[:wing]*=np.sin(np.linspace(0,np.pi*.5,wing,dtype='f')[:,None])**2
 theme[j:j+wing]*=np.cos(np.linspace(0,np.pi*.5,wing,dtype='f')[:,None])**2
 theme[j+wing:]=0.
 theme[j:]+=cue
 theme=highpass(theme,19.)
 theme=biquad(theme,418.,1.24,-.63)
 theme=biquad(theme,7120.,.77,.41)
 side=(theme[:,0]-theme[:,1])*.5
 diff=signal.sosfilt(signal.butter(2,93.,btype='lowpass',fs=S,output='sos'),side).astype('f')
 theme[:,0]-=diff*.83;theme[:,1]+=diff*.83
 theme*=db(curve((0,-3.1),(9,-3.1),(12,-2.39),(18,-2.54),(34,-2.93),(36.5,-3.61),(51,-3.67),(69,-3.35),(74,-3.3),(75,-2.07),(80,-1.44),(83.8,-1.03),(86,-2.37),(88.8,-3.91)))
 theme*=curve((0.,.0),(.091,1.),(88.994,1.),(89.355,.56),(89.91,.0))
 bed=highpass(wav('01-沿河市声.wav'),58.)
 bed*=db(curve((.0,1.08),(4.,1.66),(7.,4.17),(9.81,5.61),(12.53,4.44),(14.4,1.08),(24.,1.51),(36.7,4.91),(41.,3.56),(47.,2.),(50.,6.1),(53.,4.15),(60.,3.5),(62.,2.9),(68.,3.73),(74.13,1.41),(76.,-2.1),(79.,-2.),(80.,-3.4),(85.37,-4.),(86.3,-.1),(89.,.1)))
 detail=highpass(wav('02-动作拟音.wav'),46.)
 detail*=db(curve((0.,1.),(8.,2.5),(14.,.1),(21.3,1.21),(26.2,1.32),(31.4,.2),(36.4,3.11),(39.54,3.1),(42.1,4.23),(44.1,4.23),(45.,1.),(47.3,2.66),(54.,1.08),(61.7,3.4),(63.,4.07),(67.,.0),(74.,.54),(80.,-1.),(86.,-1.7),(89.,1.4)))
 fx=highpass(wav('03-鼓与过门.wav'),26.)
 fx*=db(curve((0.,-.18),(7.,-.67),(35.,.0),(42.,-.02),(50.,.391),(51.,.83),(56.,.21),(64.,.31),(73.,.64),(75.,-.81)))
 scene=bed+detail+fx
 put(scene,'花过虹桥-环境与动作.wav')
 master=theme+scene
 # 峰值左右声道联动。峰值以下不升响，保留引子、换气和尾声的动态。
 maxpeak=np.max(np.abs(master),axis=1)
 peak=ndimage.maximum_filter1d(maxpeak,size=join(.024))
 shunt=np.minimum(1.,db(-1.87)/np.maximum(peak,.01))
 k=join(.009)
 kf=np.hanning(k*2+1).astype('f');kf/=np.sum(kf)
 warp=signal.oaconvolve(1.-shunt,kf,mode='same')
 master*=1.-warp[:,None]
 stemdir=F/'剪辑分轨'
 stemdir.mkdir(exist_ok=True)
 for y,file in [(theme,'1-歌与器乐'),(bed,'2-沿河市声'),(detail,'3-动作拟音'),(fx,'4-鼓与过门')]:
  put(y*(1.-warp[:,None]),'剪辑分轨/'+file+'.wav')
 print('最大衰减',round(20*np.log10(float(1-warp.max())),3))
 put(master,'花过虹桥-电影混音.wav')
if __name__=='__main__':master()
