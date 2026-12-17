"""把合成解说、片中拟音、器乐及联映段混为 72 秒。所有坐标以 48 kHz、从零开始的时钟为准。
依赖 Python 3、NumPy、SciPy 和系统 ffmpeg。无需联网或安装语音模型。
"""
import json,os,sys,subprocess as sp,math,shutil
from pathlib import Path
import numpy as np
from scipy import signal
D=Path(__file__).resolve().parent
H=D.parent
A=H/'声音';T=H/'检片'
S=H.parent/'三作大屏与手机完整工程'
T.mkdir(exist_ok=True);(A/'分轨').mkdir(exist_ok=True)
rate=48000;L=rate*72
n=lambda sec:round(sec*rate)
def gain(d):return 10**(d/20)
def raw(p,fx='',ch=2,off=0,d=None):
 cmd=['ffmpeg','-nostdin','-loglevel','error','-threads','2','-ss',str(off),'-i',str(p)]
 if d:cmd+=['-t',str(d)]
 if fx:cmd+=['-af',fx]
 b=sp.check_output(cmd+['-ar',str(rate),'-ac',str(ch),'-f','f32le','-'])
 return np.frombuffer(b,dtype='<f4').reshape((-1,ch)).copy()
def save(p,x):
 sp.run(['ffmpeg','-nostdin','-v','error','-f','f32le','-ar',str(rate),'-ac',str(x.shape[1]),'-i','pipe:0','-c:a','pcm_s24le','-y',str(p)],input=x.astype('<f4').tobytes(),check=True)
def ms(t):
 ns=round(t*1000);s,r=divmod(ns,1000);m,s=divmod(s,60)
 return '00:%02d:%02d,%03d'%(m,s,r)
def ramp(x,ts,y):
 return np.interp(np.arange(len(x))/rate,ts,y).astype('f')
def edge(x,fi,fo):
 if fi>0:x[:n(fi)]*=np.sin(np.linspace(0,math.pi*.5,n(fi)))[:,None]**2
 if fo>0:x[-n(fo):]*=np.cos(np.linspace(0,math.pi*.5,n(fo)))[:,None]**2
 return x
def send(dest,t,x,db=0,fi=.015,fo=.02):
 z=x.copy()*gain(db)
 if len(z.shape)==1:z=z[:,None]
 edge(z,fi,fo)
 j=n(t);m=min(len(z),len(dest)-j)
 dest[j:j+m]+=z[:m]
def talk():
 rows=json.loads((D/'解说时间.json').read_text())
 voice=np.zeros((L,2),'f');ducks=np.zeros(L,'f')
 subs=[]
 for start,key,seed,speed,words in rows:
  src=A/'录音'/(key+'-serena-'+str(seed)+'.wav')
  fx='highpass=f=79:p=2,highpass=f=71:p=1,equalizer=f=6070:t=q:w=1.6:g=-1.7,acompressor=threshold=0.067:ratio=1.85:attack=6:release=72:knee=3:link=maximum'
  if speed!=1:fx+=',atempo=%.6f'%speed
  line=raw(src,fx,1)
  # 用有发声的 50 ms 窗口估计每句话的能量，保留语气的轻重。
  lvl=np.mean(line[:len(line)//2400*2400,0].reshape(-1,2400)**2,axis=1)
  rms=math.sqrt(np.mean(lvl[lvl>max(lvl)*.025]))
  line*=gain(-21.35)/rms
  line[:]=.56*np.tanh(line/.56)
  send(voice,start,line,fi=.015,fo=.019)
  r=n(start);m=len(line);a=n(.215);b=n(.33)
  for lo,hi,points in [(max(0,r-a),r,[0,1]),(r,r+m,[1,1]),(r+m,r+m+b,[1,0])]:
   q=np.linspace(*points,hi-lo,dtype='f')
   ducks[lo:hi]=np.maximum(ducks[lo:hi],q*q*(3-2*q))
  for lo,hi,s in words:subs.append([round((start+lo/speed)*24),round((start+hi/speed)*24),s])
 save(A/'分轨/01-国语旁白.wav',voice)
 with (H/'第三声从哪儿来.srt').open('w',encoding='utf-8') as w:
  captions=[(a/24,b/24,k) for a,b,k in subs]
  # 插入联映里保留下来的三处歌唱，最后一句到题签前截止。
  captions+= [(34.312,39.434,'花过虹桥　水映着霞'),(62.009,64.832,'满城的月亮'),(64.907,68.291,'都跟你回家')]
  captions.sort()
  for j,(a,b,k) in enumerate(captions):
   assert 0<=a<b<=72 and (j==0 or a>=captions[j-1][1])
   w.write('%d\n%s --> %s\n%s\n\n'%(j+1,ms(a),ms(b),k))
 (T/'话字.tsv').write_text(''.join('%d\t%d\t%s\n'%(a,b,s)for a,b,s in subs))
 return voice,ducks

def ins():
 """三束声音的前身。木、玉、风分别稍向左、居中、向右。琴音的每根弦独立衰减。"""
 rng=np.random.default_rng(51213)
 intro=np.zeros((rate*33,2),'f')
 def place(t0,p,amp,x):
  mono=x/(.0001+np.max(np.abs(x)))
  tilt=((1-p)**.5,(1+p)**.5)
  for ch in (0,1):
   k=n(t0)+round(8*(1-p if ch==0 else 1+p))
   count=min(len(mono),len(intro)-k)
   if count>0:intro[k:k+count,ch]+=mono[:count]*amp*tilt[ch]
 def note(t0,tone,amp,p=0,life=1.,jade=False):
  f=440*2**((tone-69)/12)
  t=np.arange(0,max(2,n(life*2.25)))/rate
  phi=t*(f+1.23*np.exp(-t*20))*np.pi*2
  ring=np.zeros_like(t)
  if jade:parts=[(1.0,1.0),(1.006,.62),(2.672,.25),(4.514,.19),(6.521,.09)]
  else:parts=[(i*(1+.00061*i*i),v) for i,v in enumerate([0,1,.45,.21,.03,.185,.126,.109,.03,.063]) if i]
  for k,a in parts:
   ring+=a*np.cos(phi*k+rng.uniform(.02,.14))*np.exp(-t*(1.78+k*.821)/life)
   if not jade:ring+=.355*a*np.sin(phi*.995*k)*np.exp(-t*(3.32+k*.79)/life)
  clink=signal.sosfilt(signal.butter(3,[max(50,f*.86),min(f*7,9300)],btype='bandpass',fs=rate,output='sos'),rng.standard_normal(len(t)))
  ring+=clink*np.exp(-t*73)*.53
  ring*=1-np.exp(-t*(530 if jade else 278))
  place(t0,p,amp,ring)
 def sweep(t0,d,p,amp,fl,fh):
  t=np.arange(n(d))/rate;z=rng.standard_normal(len(t))
  z=signal.sosfilt(signal.butter(3,[fl,fh],btype='bandpass',fs=rate,output='sos'),z)
  fade=np.sin(t/d*np.pi)**3.4
  place(t0,p,amp,z*fade)
 # 由低声部扶住镜头，三处定位点都有自己的余韵。
 for t,k,a,p in [(1.89,38,.109,-.13),(4.48,50,.089,-.22),(4.69,57,.052,.36),(6.67,43,.074,.14),(8.38,62,.039,.15),(9.28,69,.031,-.23),(10.33,74,.034,.31),(11.45,38,.079,.0),(12.57,53,.035,.22),(13.05,57,.031,-.3),(13.78,60,.04,-.12),(14.3,62,.038,.13),(16.19,74,.038,.18),(16.52,81,.025,.29),(17.31,69,.023,-.18)]:
  note(t,k,a,p,1.35,k>=62)
 for j,(t,k,a,p) in enumerate([(22.64,74,.055,.2),(23.31,69,.048,-.16),(24.67,62,.047,.28),(25.42,57,.059,-.25),(26.1,50,.084,.19),(27.28,43,.073,-.14),(29.39,53,.054,.17),(30.82,60,.06,-.12),(31.48,57,.046,-.23),(32.01,69,.036,.26)]):
  note(t,k,a,p,1.59,j<3 or j>8)
 for params in [(1.48,.62,-.35,.035,450,4200),(4.21,.52,.4,.045,175,1810),(6.12,1.1,.21,.038,640,1790),(10.54,1.48,-.36,.031,121,1231),(13.69,1.09,.31,.034,412,3294),(15.88,.684,-.35,.067,1650,5600),(17.56,1.366,.14,.043,187,1224),(25.4,1.53,-.23,.033,740,4740),(31.23,1.94,.22,.054,52,994)]:
  sweep(*params)
 a=rate*2
 for ch in (0,1):
  imp=rng.normal(size=a)/np.sqrt(a);t=np.arange(a)/rate
  imp=signal.sosfilt(signal.butter(3,6700,btype='low',fs=rate,output='sos'),imp)*np.exp(-t*4.82)*(t>.041)
  imp[n(.091+.027*ch)]=.052;imp[n(.152)]=.063
  intro[:,ch]+=signal.oaconvolve(intro[:,1-ch],imp,mode='full')[:len(intro)]*.83
 edge(intro,.018,.154)
 return intro
def final():
 voice,ducks=talk()
 # 所有母带只取已交付的音乐和剧中动作。用相同采样时钟对齐双声道。
 src=A/'原声'
 def source(target,rel,off,d):
  out=src/target
  if not out.exists():
   src.mkdir(parents=True,exist_ok=True)
   path=H.parent/rel
   assert path.is_file(),path
   v=raw(path,off=off,d=d)
   assert len(v)==n(d)
   save(out,v)
  return raw(out)
 strings=source('引子.wav','03-花过虹桥-人物建模与音乐制作/配乐/花娘造型短片.wav',0,14.35)
 knocks=source('船上两声.wav','02-花过虹桥-剪辑工程与四条分轨/配乐/花过虹桥-环境与动作.wav',39.1,13.6)
 bridge=source('联映母带.wav','三作大屏与手机完整工程/一声千里/声音/一声千里.wav',0,39)
 if not (A/'金线开妆.wav').exists():
  shutil.copyfile(H.parent/'03-花过虹桥-人物建模与音乐制作/配乐/金线开妆.wav',A/'金线开妆.wav')
 gold=raw(A/'金线开妆.wav')
 music=np.zeros_like(voice)
 send(music,.0,ins(),.72)
 send(music,0,strings,-6.1,.042,.57)
 send(music,13.193,gold,-9.85,.22,.72)
 send(music,17.35,knocks,3.9,.8,2.13)
 # 两下敲船保留原镜的音画对应，听辨段把钢琴放在解说停顿之间。
 amb=np.zeros_like(music);send(amb,33.,bridge,-.1,.008,.033)
 music*=gain(-2.94*ducks[:,None])
 amb*=gain(-6.25*ducks[:,None])
 send(amb,32.892,bridge[:n(.108)][::-1],-10.5,.103,.005)
 voice*=gain(2.20)
 wet=music+amb+voice
 # 前看 6 毫秒的轻限幅，立体声联动，存好分轨以便重新相加。
 from scipy.ndimage import maximum_filter1d,uniform_filter1d
 pk=maximum_filter1d(np.max(abs(wet),axis=1),size=1117)
 env=uniform_filter1d(np.clip(gain(-1.99)/np.maximum(pk,1e-4),0,1),size=518)[:,None]
 total=np.zeros_like(wet)
 for index,(ch,desc) in enumerate([(voice,'国语旁白'),(music,'花市与船声'),(amb,'联映与回响')],1):
  layer=ch*env;total+=layer;save(A/'分轨'/('0%d-'%index+desc+'.wav'),layer)
 save(A/'讲解混音.wav',total)
 err=max(abs(raw(A/'讲解混音.wav')-sum(raw(f) for f in sorted((A/'分轨').glob('0*.wav')))).max(),0.)
 assert err<4.1e-7 and np.isfinite(total).all()
 print('混音',total.shape,len(total)/rate,round(20*math.log10(abs(total).max()),2),'dBFS，分轨回加最大误差',err)
if __name__=='__main__':final()
