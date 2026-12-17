"""《一眼汴京》循环声场。在 02 包近旁重建可从歌曲和拟音取材。已随片提供两条独立 WAV。
python3 制作/灯声.py 会另存到检片。用环境变量 SONG_ROOT 指到含「配乐」的目录。
"""
from pathlib import Path
from datetime import datetime
import subprocess as sp,os,sys,math,numpy as np,json,re
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
M=Path(__file__).resolve().parents[1]
P=Path(os.getenv('SONG_ROOT',str(M.parent/'02-花过虹桥-剪辑工程与四条分轨')))
rack=P/'配乐'/'剪辑分轨'
T=M/'检片/瞳里';T.mkdir(exist_ok=True,parents=True)
D=M/'一眼汴京'
S=48000;N=S*15;t=np.arange(N,dtype=np.float64)/S
start=61.72
rng=np.random.default_rng(912460)
pi=np.pi;tau=2.*pi
def read(q):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-nostdin','-xerror','-i',q,'-ac','2','-ar','48000','-f','f32le','pipe:1']),dtype='<f4').reshape(-1,2).astype(float)
def write(f,ary):
 assert np.max(abs(ary))<1.
 raw=ary.astype('<f4').tobytes()
 sp.run(['ffmpeg','-v','error','-nostdin','-y','-f','f32le','-ar','48000','-ac','2','-i','-','-c:a','pcm_s24le',f],input=raw,check=True)
def meter(f):
 z=sp.run(['ffmpeg','-hide_banner','-nostdin','-i',f,'-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,text=True,check=True)
 return float(re.search(r'I:\s*([-0-9.]+) LUFS',z.stderr)[1]),float(re.search(r'Peak:\s*([-0-9.]+) dBFS',z.stderr)[1])
def step(z):
 u=np.clip(z,0.,1.);return u*u*(3.-2.*u)
def music(q):
 x=read(q);assert len(x)==90*S
 t0=np.where(t>14.51,t-15.,t)
 index=((np.arange(N)+round(start*S))-N*(t>14.51)).astype(int)
 env=step((t0+.127)/.233)*step((13.103-t0)/.284)
 return x[index]*env[:,None]
def band(a,b):
 y=sosfilt(butter(2,[a,b],fs=S,btype='bandpass',output='sos'),rng.standard_normal(N))
 return y/np.std(y)
def when(at):return (t-at+N/S/2.)%(N/S)-N/S/2.
def looprv(x,ir):
 k=fftconvolve(x,ir)
 base=k[:N].copy();base[:len(k)-N]+=k[N:]
 return base
def score():
 song=music(rack/'1-歌与器乐.wav')
 old=sum(music(q)*v for q,v in zip(sorted(rack.glob('[234]-*.wav')),[.67,.5,.88]))
 scene=np.zeros((N,2))
 def locate(y,q):
  scene[:,0]+=y*np.sqrt(.5-.5*q);scene[:,1]+=y*np.sqrt(.5+.5*q)
 def pluck(at,f,gain,q,decay,glass=False):
  d=when(at);u=np.maximum(d,0.);y=np.zeros(N)
  for j,k in enumerate([1.,2.007,2.711,3.02,4.832,6.27]if glass else [1.,2.002,3.004,4.006,5.01,6.009]):
   env=step(u/(.009+.007*(j==0)))*np.exp(-(1.+.36*j)*u/decay)*step((5.5-u)/1.)
   phase=f*k*u+.062*(1.-np.exp(-u*17))+.009*np.sin(4.1*tau*u)
   y+=env*np.sin(tau*phase)*[1.,.54,.23,.214,.13,.081][j]
  locate(y*gain,q)
 def drum(at,hz,gain,l,delta):
  d=np.maximum(0,when(at));p=hz*d+(1.-np.exp(-17.*d))*delta
  y=np.sin(2*pi*p)*np.exp(-d/l)*step(d/.009)
  locate(y*gain,0.)
 def wind(at,width,gain,pan,lo,hi):
  q=when(at)/width
  locate(band(lo,hi)*gain*np.exp(-q*q),pan*np.tanh(1.3*q))
 def wet(at,hz,gain,p):
  d=np.maximum(0,when(at))
  y=np.sin(tau*(hz*d-(hz*.00181)*(1.-np.exp(-62.*d))))
  locate(y*gain*np.exp(-d/.076)*step(d/.007),p)
 # 闭眼时收拢风声。灯芯靠近相机，弦音由近向远退到汴河两岸。
 wind(14.548,.098,.0044,.38,950,5812)
 wind(14.772,.188,.0076,-.52,224,1330)
 wind(.665,.334,.0039,-.23,822,2236)
 wind(1.294,.301,.027,.59,148,693)
 wind(1.664,.177,.019,.69,850,4723)
 wind(1.803,.218,.0074,.33,3418,9353)
 drum(1.745,55.02,.154,.336,1.258)
 wet(1.812,686.,.024,-.375)
 wet(1.92,1040.,.014,.21)
 wind(2.231,.481,.00233,.08,740,6500)
 wind(4.652,.289,.0087,-.62,324,1653)
 pluck(4.857,879.99,.0186,.32,.371,True)
 drum(4.821,73.415,.081,.256,1.143)
 for at in (3.26,4.531,6.732,8.825,9.617,10.84):
  wet(at,rng.uniform(865.,1534.),.0069,rng.uniform(-.63,.63))
 wind(10.596,.469,.0086,.65,635,3441)
 wind(10.714,.177,.0047,-.42,2312,9177)
 pluck(10.676,587.33,.023,.571,.371,True)
 # 歌声结束时有两下乐队的余音。以 d 小调的拨弦回应，最后一枚铃的余响绕回片头。
 for at,hz,gain,pan,dec in [(12.647,440.,.039,.278,.517),(12.99,146.833,.124,-.23,.428),(13.022,293.665,.085,.031,.527),(13.093,440.,.063,.227,.291),(13.331,587.33,.074,.411,.37),(13.685,698.456,.064,.021,.358),(13.855,880.,.044,-.41,.214),(14.027,220.,.079,-.211,.317),(14.041,329.628,.063,.3,.462),(14.388,440.,.06,-.124,.326),(14.727,659.255,.044,.12,.294)]:
  pluck(at,hz,gain,pan,dec,hz>=585)
 drum(12.968,73.41,.114,.364,1.16)
 drum(14.01,55.01,.079,.34,.856)
 wind(13.773,.469,.0036,.72,755,3906)
 for note,pan in [(146.83,-.18),(220.,.17),(293.666,.085),(349.23,-.309)]:
  u=np.maximum(0.,when(12.59))
  phrase=note*u+.023*np.sin(u*2.*pi*3.73)+.0021*np.sin(u*tau*14.82)
  bow=(np.sin(tau*phrase)+.3*np.sin(tau*(phrase*2.+.304))+.18*np.sin(tau*(phrase*3.002+.177))+.08*np.cos(tau*phrase*4.006))
  locate(.027*bow*step(u/.63)*step((2.01-u)/.83),pan)
 pluck(13.35,293.66,.071,-.167,.617)
 pluck(14.36,110.,.09,-.07,.54)
 drum(14.655,55.,.1,.27,1.03)
 scene*= (1.+1.187*step((t-12.615)/.49)*step((15.-t)/.258))[:,None]
 direct=scene.copy()
 for j in (0,1):
  ir=band(198,5697)[:S]*step((t[:S]-.025)/.049)*np.exp(-5.13*t[:S])
  ir*=.314/np.linalg.norm(ir)
  scene[:,j]+=looprv(.72*direct[:,j]+.48*direct[:,1-j],ir)
  for dt,gain in [(.052,.061),(.103,.047),(.169,.039),(.321,.023)]:
   scene[:,j]+=np.roll(direct[:,1-j],round(dt*S))*gain
 effects=old+scene
 # 统一增益。保留一份可以用等响的原始轨还原的线性混音。
 scale=.78/np.max(abs(effects+song));song*=scale;effects*=scale
 temp=T/'试听.wav'
 write(temp,effects+song)
 l,p=meter(temp);gain=10**(min(-15.1-l,-1.73-p)/20.)
 return song*gain,effects*gain
def export():
 if '收片'in sys.argv:d=D
 else:d=T/('试听-'+datetime.now().strftime('%m%d-%H%M%S'))
 d.mkdir(exist_ok=True,parents=True)
 song,effects=score()
 mix=song+effects
 data={}
 for name,sound in [('演唱',song),('倒影与过门',effects),('灯市混音',mix)]:
  dest=d/(name+'.wav')
  if dest.exists():raise FileExistsError(dest)
  write(dest,sound)
  check=read(dest);assert check.shape==(N,2)
  seam=np.abs(check[-1]-check[0])
  measure=meter(dest)
  data[name]=dict(响度=measure[0],真峰=measure[1],收尾接到开头的样点差=list(seam))
  assert max(seam)<.029
  print(name,measure,round(float(max(seam)),6),flush=True)
 assert -17.<data['灯市混音']['响度']<-13. and data['灯市混音']['真峰']<-1.1
 error=np.max(abs(read(d/'灯市混音.wav')-read(d/'演唱.wav')-read(d/'倒影与过门.wav')))
 assert error<3.e-7
 out='00:00:00,191 00:00:02,540 轻轻一划\n00:00:02,587 00:00:05,754 千盏灯花\n00:00:05,789 00:00:08,612 满城的月亮\n00:00:08,687 00:00:11,613 都跟你回家'
 srt=''.join(str(i)+'\n'+a+' --> '+b+'\n'+c+'\n\n'for i,(a,b,c)in enumerate([v.split(' ')for v in out.splitlines()],1))
 (d/'一眼汴京.srt').write_text(srt)
 if '收片'in sys.argv:(T/'灯声.json').write_text(json.dumps(dict(曲目=data,还原误差=float(error)),ensure_ascii=False,indent=1))
 print(d.name)
if __name__=='__main__':export()
