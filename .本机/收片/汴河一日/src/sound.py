"""在本机合成街声、水声、木作声和丝弦短曲。"""
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
import subprocess, os, base64, json
from random import Random
base=Path(__file__).resolve().parent.parent
os.chdir(base)
tmp=Path('.check/sound');tmp.mkdir(parents=True,exist_ok=True)
rng=Random(9181);rand=rng.uniform
np.random.seed(7814)
sr=44100;L=39;T=np.arange(L*sr)/sr;N=len(T)
env=lambda xp,fp:np.interp(T,xp,fp)
noise=lambda n:np.random.randn(n)
def band(x,h,l):
 y=signal.sosfilt(signal.butter(2,[h,l],fs=sr,btype='band',output='sos'),x)
 return y/(np.std(y)+1e-7)
def ys(d):return np.arange(int(d*sr))/sr
def put(buf,t,x,pan=0):
 i=int(t*sr);a=np.column_stack([x*(1-pan)**.5,x*(1+pan)**.5])
 j=np.arange(i,i+len(x))%N;buf[j]+=a
def soundbuf():return np.zeros((N,2))
def room(buf,time=.55,amount=.28):
 for i in [0,1]:
  u=ys(time*1.6);ir=band(noise(len(u)),140,4600)*np.exp(-u*5./time)*np.minimum(1,u*72)
  ir/=np.linalg.norm(ir)
  buf[:,i]+=amount*signal.fftconvolve(buf[:,i],ir)[:N]
def save(buf,name,peak=.855):
 buf=np.tanh(buf)
 if peak:buf*=peak/(np.max(abs(buf))+1e-9)
 wavfile.write(tmp/(name+'.wav'),sr,np.int16(np.clip(buf,-1,1)*32767))
def voice(i,txt,voice,rate):
 path=tmp/f'v{i}.aif'
 if not path.exists():subprocess.run(['say','-v',voice,'-r',str(rate),'-o',str(path),txt],timeout=42,check=True)
 data=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-ar',str(sr),'-ac','1','-f','f32le','-'])
 x=np.frombuffer(data,dtype='float32');return x/(abs(x).max()+1e-7)
def stretch(x,s):return np.interp(np.arange(0,len(x),s),np.arange(len(x)),x)
ting='Tingting';mandarin=' (中文（中国大陆）)'
speech=[('刚沏的新茶，您坐下歇歇脚。',ting,185),('这边借过，谢谢了。','Reed'+mandarin,176),('明日，再来取罢。','Flo'+mandarin,175),('咱们去前头的铺子看看。','Eddy'+mandarin,209),('好嘞，您慢走。',ting,193),('新茶嘞！',ting,146),('来碗香饮子吧。','Flo'+mandarin,172),('留神，落桅！','Reed'+mandarin,154),('好，起！','Eddy'+mandarin,151)]
v=[]
for i,a in enumerate(speech):
 try:v.append(voice(i,*a))
 except Exception as e:print('voice',e);v.append(v[0])
print('voices ready',flush=True)
# 近水拍岸，船桨划过，气泡破裂
water=soundbuf()
for c in [0,1]:
 water[:,c]=.009*band(noise(N),47,400)+.0058*band(noise(N),330,3480)+.0013*band(noise(N),2100,9420)
for i in range(330):
 t=rand(0,L);p=rand(-1,1);f=rand(110,500)
 u=ys(rand(.12,.67));x=band(noise(len(u)),f,f*7)*np.sin(np.pi*u/u[-1])**2
 put(water,t,x*rand(.001,.009),p)
for i in range(2760):
 u=ys(rand(.022,.109));f=rand(330,1850);t=rand(0,L)
 x=np.sin(np.pi*2*f*u*(1+u*rand(.66,3.82)))*np.exp(-4.7*u/u[-1])
 put(water,t,x*rand(.001,.012),rand(-1,1))
for i in np.arange(0,39,2.38):
 u=ys(1.55);t=i+.18
 x=(.019*band(noise(len(u)),140,950)+.007*band(noise(len(u)),1000,5600))*np.exp(-u*3.2)*np.minimum(u*24,1)
 put(water,t,x,-.55)
 for j in range(40):
  u=ys(.112);f=rand(380,1540)
  put(water,t+rand(.02,.55),rand(.003,.014)*np.sin(2*np.pi*f*u*(1+u*1.1))*np.exp(-u*38),rand(-.92,-.42))
# 河市人声层次
street=soundbuf()
for i in range(254):
 x=stretch(v[i%5],rand(.71,1.31))
 put(street,rand(0,L),band(x,143,2100)*rand(.00089,.00261),rand(-1,1))
for i in range(125):
 u=ys(.175);a=rand(.006,.014);p=rand(-1,1);t=rand(0,L)
 for j in range(rng.randint(2,7)):
  put(street,t+j*.433,a*(band(noise(len(u)),112,780)+.32*band(noise(len(u)),340,3630))*np.exp(-u*26),p)
for i in range(17):
 t=rand(0,L);p=rand(-1,1);f=rng.choice([819,1176,1474,1760])
 u=ys(.714);put(street,t,.017*np.sin(u*f*6.28)*np.exp(-u*12),p)
room(street,.9,.64)
# 斑鸠与燕鸣
skytrack=soundbuf()
for t in [1.28,3.83,6.15,9.7,13.72,27.95,35.64,37.37]:
 p=rand(-.91,.91)
 for j in range(rng.randint(2,5)):
  u=ys(rand(.086,.236));f=rand(1900,3480)
  x=.0137*np.sin(2*np.pi*f*(u+np.sin(33*u)*.006))*np.abs(np.sin(np.pi*u/u[-1]))**1.5
  put(skytrack,t+j*.237,x,p)
room(skytrack,1.44,.72)
effects=soundbuf()
for i,t,s,p,loud in [(5,7.71,1.041,-.62,.104),(4,10.31,.861,.75,.076),(6,12.28,1.027,.47,.069),(7,15.981,.884,-.13,.163),(8,28.19,.88,.15,.128)]:
 x=stretch(v[i],s);put(effects,t,band(x,127,3680)*loud*.211,p)
for offset in [16.4,28.82]:
 for i in range(11):
  t=offset+i*.343;u=ys(.484);f=rand(271,490)
  x=np.sin(2*np.pi*f*(u+.00069*np.sin(103*u)))*np.exp(-6*u)*np.minimum(1,u*18)
  put(effects,t,.0091*x,-.34)
for t in [20.021,28.89,32.94]:
 u=ys(.42);put(effects,t,.068*band(noise(len(u)),84,693)*np.exp(-21*u),-.38)
room(effects,1.04,.48)
# 丝弦散音与泛音
music=soundbuf()
def pluck(t,n,v=.071,p=-.18):
 f=196*2**(n/12);u=ys(3.6)
 x=0
 for j,a in enumerate([1,.397,.297,.248,.121,.094,.068,.044]):
  h=j+1;F=f*h*(1+.000126*h*h)
  x+=a*np.sin(2*np.pi*F*(u+.00106*np.maximum(0,u-.18)*np.sin(2*np.pi*4.61*u)))*np.exp(-u*(1.39+.57*j))
 x*=np.minimum(1,180*u)
 put(music,t,x*v,p)
seq=[(0,0),(.17,7),(.49,12),(1.47,14),(1.8,16),(3.32,7),(3.47,12),(4.27,9),(5.52,4),(6.72,7),(8.2,-5),(9.36,2),(11.16,7),(11.4,9),(11.9,12),(13.12,16),(13.47,14),(14.33,9),(15.09,7),(16.45,-5),(18.91,0),(20.13,-5),(22.43,-12),(24.33,-5),(25.39,2),(26.38,7),(26.74,12),(27.14,14),(28.7,16),(29.35,19),(30.53,14),(31.93,12),(32.09,9),(33.15,7),(34.26,2),(34.53,4),(34.87,7),(35.26,9),(36.01,12),(37.2,0),(37.41,7),(37.61,12)]
for t,n in seq:pluck(t,n,rand(.023,.05),rand(-.6,.49))
room(music,2.619,.83)
for t,n,v0 in [(0,0,.008),(5,-5,.005),(12,0,.006),(20,-5,.009),(26,2,.006),(32,0,.008)]:
 u=ys(6.79);f=98*2**(n/12)
 x=np.sin(2*np.pi*f*u)+.38*np.sin(4*np.pi*f*u+.1*np.sin(3*u))
 put(music,t,v0*np.sin(np.pi*u/u[-1])**2*x,.02)
def level(buf,a,b):return buf*env(a,b)[:,None]
mix=level(water,[0,7,9,14,17,21,23.4,25.8,32,39],[.61,.84,.35,.49,.93,1.54,1.92,1.62,1.16,.61])+level(street,[0,6.55,7.73,12.48,15.74,16.78,21.15,22.7,24.63,27.04,31.1,39],[.545,.71,1.223,1.4,1.487,.78,.925,.397,.279,.609,.364,.545])+skytrack+effects+music
gain=env([0,.19,38.08,39],[0,1,1,0])
save(mix*gain[:,None]*2.16,'tour')
for name,track in [('bed',music+skytrack+effects),('water',water),('market',street)]:
 save(track*2.3,name,None)
 subprocess.run(['ffmpeg','-y','-v','error','-i',str(tmp/(name+'.wav')),'-b:a','160k','-codec:a','libmp3lame',str(tmp/(name+'.mp3'))],check=True)
tracks=['data:audio/mpeg;base64,'+base64.b64encode((tmp/(n+'.mp3')).read_bytes()).decode() for n in ['bed','water','market']]
Path('lib/sound.js').write_text('const tracks='+json.dumps(tracks)+';')
print('sound ready',flush=True)
