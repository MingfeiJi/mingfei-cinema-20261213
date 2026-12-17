"""《一声千里》原声再编排。声像随金线过渡，保留钢琴采样演奏时间与三个冰环回光点。
python3 声音设计.py              重建母带和四条可混音的分轨
python3 声音设计.py 配解说       用桥下拟音替换歌曲，为解说留出空间
原片的四条分轨都从 0 秒开始，听分轨时关闭 MP4 原声。在副本中重做。"""
from pathlib import Path
import json,sys,os,subprocess as sp,hashlib,re,math,time,shutil
import numpy as np
from scipy import signal,ndimage
here=Path(__file__).resolve().parent
V=here.parent
S=48000;L=39;N=L*S;twopi=np.pi*2
folder=here/'声音';folder.mkdir(exist_ok=True)
rng=np.random.default_rng(111263)
def sec(time):return int(round(S*time))
def envelope(x,a,b):
 f=np.clip((x-a)/(b-a),0.,1.)
 return f*f*(3.-2.*f)
def load(file):
 return np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-i',file,'-vn','-ar',str(S),'-ac','2','-f','f32le','pipe:1']),'<f4').reshape(-1,2)
def mix_in(buf,at,wave,gain=1.,pan=0.):
 raw=sec(at);j=max(0,raw);end=min(N,raw+len(wave));size=end-j
 if size<=0:return
 vals=wave[j-raw:j-raw+size]
 if vals.ndim==1:
  alpha=(np.broadcast_to(pan,(len(wave),))[j-raw:j-raw+size]+1)*np.pi/4
  vals=np.column_stack([np.cos(alpha)*vals,np.sin(alpha)*vals])
 buf[j:end]+=vals*gain
def phrase(buf,wave,source,start,end,gain=.9,head=.05,tail=.2):
 x=sec(source);dur=sec(end)-sec(start)
 part=wave[x:x+dur];t=np.arange(len(part))/S
 env=envelope(t,0,head)*envelope(t,dur/S,dur/S-tail)
 mix_in(buf,start,part*env[:,None],gain)
def rampnoise(at,span,f0,f1,peak,pan,mode=1):
 t=np.arange(sec(span))/S;u=t/span
 src=rng.normal(0,1,len(t))
 out=signal.sosfilt(signal.butter(2,[f0,f1],fs=S,output='sos',btype='bandpass'),src)
 life=(np.sin(np.pi*u)**1.72)*(.41+.59*u**2) if mode==1 else np.exp(-5.*u)*envelope(u,0,.035)*envelope(u,1,.78)
 mix_in(fx,at,out*life/np.std(out),peak,pan*(2*envelope(u,0,1)-1))
def strike(at,pitch,strength,tail,pan=0.,glass=0.):
 t=np.arange(sec(tail))/S
 s=np.zeros(len(t))
 for n,a,dt in [(1.,1.,4.1),(2.004,.37,5.9),(3.015,.16,9.),(4.111,.095,10.2),(5.18,.09*glass,10.2)]:
  s+=a*np.sin(twopi*t*pitch*n+.14*np.sin(twopi*t*3))*np.exp(-dt*t/tail)
 s*=envelope(t,0,.006)*envelope(t,tail,tail*.74)
 mix_in(fx,at,s,strength,pan)
def low(at,hz,v,length=1.6):
 t=np.arange(sec(length))/S
 phase=twopi*(t*hz+3.23*(1.-np.exp(-t*29.)))
 a=(np.sin(phase)+.23*np.sin(2*phase)+.061*np.sin(3*phase)) *np.exp(-3.86*t/length)
 a*=envelope(t,0,.008)*envelope(t,length,length*.82)
 mix_in(fx,at,a,v)
def cloud(at,length,fromhz,tohz,vol,pan):
 t=np.arange(sec(length))/S;u=t/length
 hz=fromhz*(tohz/fromhz)**envelope(u,0,1)
 p=np.cumsum(hz)*twopi/S
 bend=pan*np.sin((u-.5)*np.pi)
 mix_in(fx,at,(np.sin(p)+.27*np.sin(2*p)+.16*np.sin(3.*p+1.32))*np.sin(np.pi*u)**1.22,vol,bend)
def reflections(track,length,wet,lowcut=80):
 k=sec(length);t=np.arange(k)/S
 prepared=signal.sosfilt(signal.butter(2,[lowcut,6100],fs=S,output='sos',btype='bandpass'),track,axis=0)
 for ch in range(2):
  ir=rng.normal(size=k)*np.exp(-6.3*t/length)*envelope(t,.011,.086)
  ir=signal.sosfilt(signal.butter(1,4800,fs=S,output='sos'),ir)
  ir/=np.sqrt(np.sum(ir*ir));b=.89*prepared[:,ch]+.11*prepared[:,1-ch]
  track[:,ch]+=wet*signal.oaconvolve(b,ir,mode='full')[:len(track)]
def write(f,track):
 path=folder/f
 sp.run(['ffmpeg','-v','error','-y','-ar',str(S),'-ac','2','-f','f32le','-i','pipe:0','-c:a','pcm_s24le',path],input=track.astype('<f4').tobytes(),check=True)
 return path
def metrics(path):
 msg=sp.run(['ffmpeg','-hide_banner','-nostats','-nostdin','-i',path,'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True,text=True).stderr.split('Summary:')[-1]
 return [float(re.search(k,msg)[1]) for k in [r'I:\s*([-0-9.]+) LUFS',r'Peak:\s*([-0-9.]+) dBFS',r'LRA:\s*([-0-9.]+) LU']]
def produce(narrate=False):
 global fx,rng
 rng=np.random.default_rng(111263)
 river=load(V/'04-行舟'/('十五秒-桥下拟音.wav' if narrate else '花过虹桥-十五秒.wav'))
 parts=[]
 def freeze(key,lo,hi):
  if not narrate:
   parts.append((key,film[sec(lo):sec(hi)].copy(),tail[sec(lo):sec(hi)].copy(),sec(lo),sec(hi)))
 # 08 和 09 原始演奏。与 4K 重拍所用 AAC 是同一份。
 music=[]
 for i in ('08-听见错音','09-日蚀线'):
  p=V/i/'preview.mp4'
  if not p.exists():p=V.parent/i/'preview.mp4'
  music.append(load(p))
 keys,space=music
 film=np.zeros((N,2),'f');fx=np.zeros_like(film);tail=np.zeros_like(film)
 phrase(film,river,0,0,6.494,.965,.002,.111)
 phrase(tail,river,5.60,5.60,6.468,.37,.263,.15)
 phrase(film,river,6.664,29.164,37.50,.965,.061,.251)
 phrase(tail,river,12.3,34.8,37.5,.37,.65,.35)
 freeze('01-船声与演唱',0.,39.)
 phrase(film,keys,455/30,6.5,14.75,1.02,.071,.43)
 phrase(tail,keys,455/30,6.5,9.777,.281,.125,.425)
 cloud(7.38,3.96,98.00,97.98,.032,-.29)
 rampnoise(8.763,1.953,436,2110,.0065,.41)
 phrase(tail,keys,21.84,13.173333333,14.744,.345,.511,.205)
 freeze('02-钢琴',6.5,14.8)
 # 颗粒涌入第一镜，第二声触发快门，留出半秒暗场听电机。
 phrase(film,space,.745,15.37,18.86,.51,.67,.415)
 phrase(film,space,20.978,18.478,20.554,.48,.43,.173)
 phrase(film,space,25.761,20.17767,21.307,.765,.138,.104)
 phrase(film,space,31.653,20.695,24.407,.453,.559,.716)
 phrase(film,space,45.461,23.336,29.34,.64,.764,.692)
 phrase(tail,space,50.29,28.165,29.47,.247,.37,.644)
 freeze('03-日蚀与回声',15.37,29.47)
 rampnoise(5.808,1.488,930,6240,.013,.71)
 cloud(5.82,1.909,147,146.832,.053,.28)
 strike(6.368,880,.033,1.05,.54)
 # 五根线分开起音，尾音相互穿插，往远处汇入一个低音。
 for j,p in enumerate([587.33,698.45,880.,1046.50,1174.66]):
  strike(14.043+j*.107,p,.036+.011*(j%2),2.4,.68-j*.34,.9)
 for k in range(57):
  s=k/57.;at=14.42+2.84*s**1.53
  note=[1174.659,880,1396.91,1760.,2093.004][k%5]*2.**rng.choice([-1,0,0,1])
  strike(at,note,.0053+.014*np.sin(s*np.pi)**2,.54+rng.random()*.93,np.sin(s*12.04),.95)
 low(14.84,49,.254,1.937)
 cloud(13.947,3.74,97.999,73.416,.092,-.46)
 cloud(14.309,3.58,146.823,293.66,.057,.54)
 cloud(14.426,3.55,391.995,440,.033,-.64)
 rampnoise(14.018,2.26,329,1822,.036,.76)
 rampnoise(15.728,2.573,74,322,.056,-.79)
 rampnoise(16.676,1.318,1530,7375,.028,-.8)
 low(17.485,43.654,.302)
 rampnoise(17.49,1.53,494,3400,.028,.48,0)
 rampnoise(18.387,1.015,105,574,.037,-.64)
 for j in range(2):
  at=20.521+.209*j;strike(at,866.8,.036, .181,-.51+j*.615)
  rampnoise(at,.146,870,7240,.034,-.41,.0)
  low(at,109.999,.108,.28)
 low(21.44,55.,.217,1.85)
 rampnoise(23.31,1.224,121.,1031,.036,.83)
 rampnoise(24.22,1.461,400,4700,.021,-.82)
 # 49.35、49.82、50.96 秒三个光点对着冰面，最后一处抬到汴河月亮。
 for i,t in enumerate([49.35,49.82,50.96]):
  strength=[.048,.043,.061][i];strike(t-22.125,[587.33,659.25,880][i],strength,1.54,-.61+i*.29,1.3)
 cloud(27.461,2.894,146.832,146.832,.052,.24)
 strike(28.999,587.33,.063,1.02,.175,1.)
 rampnoise(28.174,1.581,318,6500,.025,.75)
 low(28.995,48.999,.17,1.786)
 # 回响在片名里慢慢褪去。
 low(35.31,48.999,.172,2.116)
 for i,(hz,off,level) in enumerate([(293.66,0,.087),(440,.41,.064),(587.33,.63,.049),(1174.66,.815,.023)]):
  strike(35.35+off,hz,level,3.125,.45*(-1)**i,1.6)
 rampnoise(35.17,2.75,590,3450,.009,-.64)
 reflections(fx,1.8,.215,200)
 state=rng.bit_generator.state
 dry=tail.copy();reflections(tail,2.94,.735,272);tail-=dry
 final=film+tail+fx
 if narrate:
  t=np.arange(len(final))/S;duck=np.ones(len(final))
  for begin,stop in [(.34,5.20),(6.84,9.39),(14.31,17.38),(21.84,23.11),(24.52,26.57),(30.50,34.56)]:
   duck*=1.-.528*envelope(t,begin-.19,begin)*envelope(t,stop+.42,stop)
  final*=duck[:,None]
 final=signal.sosfilt(signal.butter(2,26,fs=S,btype='highpass',output='sos'),final,axis=0).astype('f')
 final[-sec(.666):]*=np.linspace(1.,0.,sec(.666))[:,None]
 peak=np.max(np.abs(final),axis=1)
 p=ndimage.maximum_filter1d(peak,size=2305)
 kernel=np.hanning(1291);kernel/=np.sum(kernel)
 tmp=folder/'测量.wav'
 write(tmp.name,final)
 db,pk,dr=metrics(tmp);goal=-21.6 if narrate else -14.67;gain=10**((goal-db)/20.)
 comp=1.-signal.oaconvolve(1.-np.minimum(1.,.806/(p*gain+1e-8)),kernel,mode='same')
 final*=gain*comp[:,None]
 tgt=write('一声千里-解说底乐.wav' if narrate else '一声千里.wav',final)
 tmp.unlink()
 print('响度、峰值、动态',metrics(tgt),'增益和最低限制',gain,min(comp),flush=True)
 if narrate:return
 restored=np.zeros(final.shape,'d')
 names=[]
 (folder/'分轨').mkdir(exist_ok=True)
 for name,front,send,lo,hi in parts:
  # 只给本轨的信号做混响，共享相同的混响冲激响应及总线限制曲线。
  buf=np.zeros_like(tail);buf[lo:hi]=send
  rng.bit_generator.state=state;reflections(buf,2.94,.735,272)
  buf[lo:hi]+=front-send
  solo=signal.sosfilt(signal.butter(2,26,fs=S,btype='highpass',output='sos'),buf,axis=0).astype('f')
  solo[-sec(.666):]*=np.linspace(1.,0.,sec(.666))[:,None]
  solo*=gain*comp[:,None];restored+=solo
  assert np.max(abs(solo))<1
  names.append(write('分轨/'+name+'.wav',solo))
 assert np.max(abs(final-restored))<1
 names.append(write('分轨/04-谱线与星光.wav',final-restored))
 # 逐样本验证四轨回混。
 difference=load(tgt).astype('d')
 for item in names:difference-=load(item)
 summary={'长（秒）':39,'采样率':S,'声道数':2,'位深':24,'逐声道样本':len(difference),'叠加原件最大绝对误差':float(np.max(abs(difference))),'均方根误差':float(np.sqrt(np.mean(difference**2))),'分轨':[p.name for p in names]}
 print(summary,flush=True);assert summary['叠加原件最大绝对误差']<1e-6
 (folder/'分轨验证.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1))
if __name__=='__main__':produce('配解说' in sys.argv)
