"""26.5 秒造型纪实的重编曲及 6 秒开妆的单独配乐。每段均直接取工程音轨。"""
from mix import wav,H,S,F,db,join,signal
import numpy as np
from scipy.io import wavfile
import foley as f
import random,subprocess as sp
f.rr=random.Random(2511);f.rand=f.rr.random;f.uniform=f.rr.uniform
rng=np.random.default_rng(2511)
f.noise=lambda n:rng.standard_normal(n,dtype=np.float32)
def env(t,a,b):
 q=np.clip((t-a)/(b-a),0,1)
 return q*q*(3.-2.*q)
def write(data,name):
 level=20*np.log10(max(np.max(np.abs(data)),1e-7));print(name,'峰值',level,flush=True)
 assert np.all(np.isfinite(data)) and level<0
 sp.run(['ffmpeg','-nostdin','-y','-v','error','-f','f32le','-ar','48000','-ac','2','-i','-','-c:a','pcm_s24le',str(F/name)],input=np.ascontiguousarray(data,dtype='f').tobytes(),check=True)
def gliss(t=0.):
 f.ink(t+.056,.778,-.63,.071)
 f.porcelain(t+.171,.031,.461,1387.)
 f.movement(t+2.243,1.167,.049,-.78,3)
 f.ink(t+1.431,1.896,-.49,.044)
 f.ink(t+2.23,1.83,.094,.021)
 f.texture(t+2.17,1.96,.015,.31,1101,15477,.96,.42)
 f.porcelain(t+2.81,.039,.139,1042.)
 f.porcelain(t+3.126,.0175,-.351,1396.913)
 f.porcelain(t+3.716,.014,-.284,2349.)
 f.ink(t+4.001,1.066,.423,.024)
def ring(t,dur,freq,v,p,seed=0):
 # 拨弦位置决定哪些泛音先消失，两根弦相差几音分。尾音略颤。
 a=f.arr(dur);z=.193+.058*np.sin(t*1.51)
 y=np.zeros(len(a),dtype='f')
 excursion=.000108*(1.-np.exp(-a*45.))+.000066*np.sin(a*28.)*env(a,.13,.27)*np.exp(-.66*a)
 u=np.float64(a)+excursion
 for j in range(1,min(22,round(9741/freq))):
  freqj=freq*j*np.sqrt(1.+.000087*j*j)
  tilt=np.sin(np.pi*z*j)*np.sin(np.pi*.176*j)/(j**1.39)
  decay=1.368+.058*(freqj/301)**1.34+max(0.,j-8.)*.59
  w=np.exp(-decay*a)
  phase=2.*np.pi*u*freqj
  y+=(np.sin(phase)+.39*np.sin(phase+u*j*3.513+.02))*w*tilt
 pluck=f.band(f.noise(len(a)),606.,8237.)*np.exp(-81*a)
 body=f.band(f.noise(len(a)),162.,479.)*np.exp(-34.*a)
 y+=pluck*.056+body*.323
 f.mix(t,f.scale(y*f.fade(a,.0028,.251),v),p)
def new(n):
 f.count=n;f.buf=np.zeros((n,2),'f')
 return np.arange(n,dtype='f')/S
def solo():
 t=new(6*S)
 gliss()
 for k,(hz,ts,v) in enumerate([(146.83,.097,.151),(293.66,.159,.221),(440.,.532,.171),(659.27,1.061,.092),(587.33,1.739,.143),(220.,2.367,.142),(440.,2.639,.154),(587.33,2.769,.153),(880.,2.872,.128),(1318.50,2.994,.064),(293.66,3.71,.229),(146.83,3.692,.193),(440.,3.833,.097),(587.33,4.328,.062)]):
  ring(ts,2.29,hz,v,.26*(-1)**k)
 f.bounce(f.buf,2.3,.373)
 f.buf+=wav('花过虹桥-环境与动作.wav')[S:S*7]*.352
 f.buf*=(env(t,0,.045)*env(t,5.992,5.337))[:,None]
 write(f.buf*.772/np.max(np.abs(f.buf)),'金线开妆.wav')
def short():
 n=636*2000
 t=new(n)
 f.movement(37/24,1.005,.103,-.514)
 f.wood(37/24,.06,.31,1.22,1.351)
 f.texture(1.6,3.51,.024,.471,93.,2498.,.81,.661)
 f.ink(5.334,.748,-.461,.048)
 f.ink(6.016,.337,.261,.051);f.ink(6.413,.453,-.267,.063)
 f.porcelain(6.646,.02,.37,1139.)
 gliss(194./24)
 f.movement(14.047,1.1,.12,.74)
 f.movement(18.893,1.16,.097,-.4)
 f.drum(19.003,51.913,.14,.18,1.231)
 f.texture(21.86,1.1,.04,.174,209.,3739.,1.06,.26)
 f.ink(24.903,.86,-.283,.054)
 f.bounce(f.buf,1.8,.26)
 stem=wav('剪辑分轨/1-歌与器乐.wav')
 fx=wav('花过虹桥-环境与动作.wav')
 # 乐句从「花过虹桥」切入。结尾在下一句起音前收住，保留最后一次吐气和余响。
 off=(1224-338)*2000
 t0=338/24
 t1=61.933-off/S
 lead,ride=stem[:n].copy(),stem[off:off+n].copy()
 lead*=env(t,t0-.04,t0-.937)[:,None]
 ride*=(env(t,t0-.4,t0-.008)*env(t,t1,t1-.162))[:,None]
 cross=env(t,t0-.47,t0-.03)[:,None]
 detail=fx[:n]*(1.-cross)+fx[off:off+n]*cross
 detail*=env(t,t1+.16,t1-.423)[:,None]
 bloom=ride*env(t,t1-.875,t1-.116)[:,None]
 rev=bloom.copy()
 f.bounce(rev,2.148,.68);rev-=bloom
 outro=stem[-n:].copy()*env(t,t1-.097,t1+.241)[:,None]
 p=f.buf*.871+lead*1.023+ride*.961+detail*.91+rev*.862+outro*.871
 p*=env(t,26.49,26.08)[:,None]
 write(p*min(.998,.795/np.max(np.abs(p))),'花娘造型短片.wav')
if __name__=='__main__':solo();short()

