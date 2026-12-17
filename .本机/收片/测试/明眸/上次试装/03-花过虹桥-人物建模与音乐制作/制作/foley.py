"""《花过虹桥》环境声、近景拟音、空间过渡三轨。完全由本地数学合成，无外采样。"""
import numpy as np
from scipy import signal
from scipy.io import wavfile
from pathlib import Path
from score import H
import math,json,random
sr=48000
length=90.
count=int(sr*length)
tau=2.*np.pi
D=H/'配乐'
D.mkdir(exist_ok=True)
events=[]
def arr(d):return np.arange(max(2,round(sr*d)),dtype='f')/sr
def band(x,a,b,order=2):
 z=signal.butter(order,[a,b],fs=sr,btype='bandpass',output='sos')
 return signal.sosfilt(z,x).astype('f')
def scale(x,vol):
 return np.asarray(x*(vol/max(abs(x).max(),1e-9)),dtype='f')
def voicepath(phase):
 return np.sin(np.cumsum((tau/sr)*phase,dtype='float64')).astype('f')
def mix(pos,data,p=0.,vol=1.,width=1.):
 global buf
 start=int(round(pos*sr));lo=max(0,start);end=min(start+len(data),count)
 if end<=lo:return
 k=slice(lo-start,end-start)
 if hasattr(p,'__len__'):p=p[k]
 ap=(p+1.)*(math.pi*.25)
 if data.ndim==1:
  buf[lo:end,0]+=vol*np.cos(ap)*data[k]
  buf[lo:end,1]+=vol*np.sin(ap)*data[k]
 else:buf[lo:end,:]+=vol*data[k,:]
def envelope(t,curve):return np.interp(t,[v[0] for v in curve],[v[1] for v in curve]).astype('f')
def fade(t,a,b):
 w=t[-1]
 return np.sin(np.clip(t/a,0.,1.)*np.pi*.5)*np.sin(np.clip((w-t)/b,0.,1.)*np.pi*.5)
def texture(pos,d,level,p,lo,hi,out,attack=.008):
 t=arr(d);y=band(noise(len(t)),lo,hi)*np.exp(-out*t)*fade(t,attack,.16*d)
 mix(pos,scale(y,level),p)
def ink(pos,d,p,v):
 t=arr(d);shape=fade(t,d*.27,d*.52)
 a=band(noise(len(t)),148,8170,2)
 t0=band(noise(len(t)),129,841,2)
 y=(a+.78*t0)*shape*(.87+.137*np.sin(143*t)+.201*np.sin(59*t))
 mix(pos,scale(y,v),np.linspace(p,-p*.21,len(t)))
def drop(pos,freq,v,p,d=.1):
 # 气泡破裂时频率由低到高。每一颗都是独立起音。
 t=arr(d);u=t/d;dry=voicepath(freq*(.84+.53*u+.127*np.sin(5*u)))*np.exp(-u*6.6)
 y=(dry+.146*noise(len(t))*np.exp(-u*17.))*fade(t,.002,d*.12)
 mix(pos,scale(y,v),p)
def wet(pos,d,vol,p,bubbles=44,setting='river'):
 a,b=(421.,7730.) if setting!='tea' else (996.,10070.)
 texture(pos,d,vol,p,a,b,2.74/d,.054*d)
 texture(pos+.02,d*.716,vol*.598,p*.77,169,1614,2.8/d,.158*d)
 for j in range(bubbles):
  t=rand()**1.73
  f0=uniform(713,3561) if setting!='tea' else uniform(1053,4841)
  drop(pos+t*d,f0,vol*uniform(.041,.27)*(1.-.72*t),p+uniform(-.21,.21),uniform(.026,.11))
def wood(t0,vol,pan,size=1.,hard=1.,d=.54):
 t=arr(d);sig=np.zeros_like(t)
 for f,w,decay in [(133.,1.,12.),(216.,.623,18.7),(361.,.46,19.),(513.,.219,29.),(855.,.274,31.),(1102.,.183,39.),(2544.,.167,35.)]:
  sig+=w*np.sin(tau*f*size*(t+.000196*np.sin(71.*t)))*np.exp(-decay*size*t)
 sig+=hard*(1.122*band(noise(len(t)),361.,5300.)+1.93*band(noise(len(t)),84,661))*np.exp(-t*91.)
 mix(t0,scale(sig*fade(t,.00134,.083),vol),pan)
def porcelain(t0,vol,pan,f0):
 t=arr(1.26)
 y=sum(a*np.sin(tau*f0*f*t+.13*np.sin(tau*6*t))*np.exp(-t*r) for f,a,r in [(1.,1.,6.8),(1.519,.49,11.4),(2.183,.21,18.),(2.732,.341,25.),(4.08,.086,29.)])
 y+=.61*band(noise(len(t)),1681,6120)*np.exp(-t*173)
 mix(t0,scale(y*fade(t,.00081,.117),vol),pan)
def bird(pos,n,v,p):
 f0=uniform(1577.,2374.)
 for j in range(n):
  d=uniform(.113,.225);t=arr(d);u=t/d
  f=f0*(.87+.591*np.sin(3.14159*u**1.11)+.084*np.sin(15.8*u+.7*j)+.074*j)*uniform(.93,1.05)
  a=voicepath(f)
  y=(a+.134*a**3+.053*band(noise(len(t)),2110.,4310.))*np.sin(np.pi*u)**1.4
  mix(pos,scale(y,v*uniform(.67,1.12)),p+.079*j)
  pos+=d+uniform(.029,.22)
def river(pos,d,peak,p,env):
 t=arr(d)
 y=band(noise(len(t)),137.,810.,2)+.039*band(noise(len(t)),841.,5622.)
 m=.711+.21*np.cos(4.7*t+p*11.)+.17*np.sin(9.71*t+p*5.)*np.cos(2.381*t)
 w=envelope(t,env)
 mix(pos,scale(y*m,peak)*w,p)
 for j in range(int(d*9.5)):
  dt=uniform(.27,d-.19);pp=uniform(-1.,1.)
  a=peak*w[round(dt*sr)]*uniform(.043,.288)
  drop(pos+dt,uniform(266,1592),a,pp,uniform(.043,.191))
  if j%5==1:texture(pos+dt,.45,a*2.3,pp,632,4305,6.7,.092)
def people(pos,d,peak=1.):
 # 远市的人群声由持续变化的基频和三组共振峰组成，不含能辨识的对话。
 voices=[(663.,1183.,2494.),(341.,1948.,2917.),(532.,882.,2457.),(813.,1368.,2801.),(317.,998.,2388.)]
 for j in range(round(d*4.4)):
  base=uniform(.87,1.23)
  f0=uniform(87.,221.)
  offset=uniform(.11,d-.523);pan=uniform(-.93,.94)
  gain=peak*uniform(.002,.0101)*min(1.,offset*.741,(d-offset)*.619)
  qn=rr.randint(2,5)
  for syll in range(qn):
   f=f0*uniform(.86,1.176);span=uniform(.147,.344)
   t=arr(span);pitch=f*(1.+uniform(-.17,.24)*t/span+.016*np.sin(13.4*t))
   ff=rr.choice(voices)
   voice=voicepath(pitch)
   raw=np.exp(-(1.-voice)*9.3)-.108
   speech=raw*.041+.06*voice
   for k,fc in enumerate(ff):
    num,den=signal.iirpeak(fc*base,4.073+k,fs=sr)
    speech+=signal.lfilter(num,den,raw)*[2.61,2.16,1.1][k]
   mix(pos+offset,scale(speech*fade(t,.053,.12),gain),pan)
   offset+=span*uniform(.684,1.065)
def surroundings():
 river(5.61,9.16,.027,-.64,[(.0,0.),(1.4,.61),(3.,1.),(6.24,.91),(9.16,0)])
 river(5.81,8.11,.022,.77,[(0.,0.),(1.31,.761),(5.34,1.),(8.11,.0)])
 people(8.33,8.21,1.21);people(17.34,15.11,.766);people(54.,8.4,.67);people(65.77,12.916,.617)
 for t,n,p,v in [(7.86,3,-.81,.014),(9.268,2,.381,.018),(11.439,4,.191,.0087),(12.56,2,-.683,.0089),(19.4,2,.413,.0081),(27.191,2,-.68,.011),(36.19,1,-.41,.012),(49.55,2,.33,.016),(54.073,2,.571,.028)]:
  bird(t,n,v,p)
 for j in range(11):
  i=j%2;t0=10.093+.371*j;v=.011+.014*np.sin(3.14159*j/11.)
  wood(t0,v,.643-.097*j,1.07+i*.221,.517)
  ink(t0+.014,.247,-.14,.0113)
 river(35.51,37.33,.029,.486,[(0.,0.),(2.7,.816),(8.,.86),(11.,.5),(14.,.94),(17.,1.),(23.,.73),(29.,.78),(34.,.841),(37.33,0.)])
 river(35.21,43.26,.023,-.67,[(0.,0.),(2.1,1.),(11.,.691),(17.,1.),(25.,.641),(32.,.746),(38.,.371),(43.26,.0)])
 river(84.64,4.919,.015,-.19,[(.0,0.),(1.,.521),(2.7,.61),(4.919,0.)])
 for pos,d in [(4.2,8.433),(15.,6.14),(28.,4.33),(47.,9.1),(58.,11.1),(67.,7.44),(84.,5.44)]:
  for k in [-1,1]:texture(pos,d,.0124,k*.813,71.,564.,.183,d*.491)
def details():
 # 卷轴、帘子与衣料
 for x in [(.061,.39,.45,.022),(2.619,.482,-.377,.026),(4.63,1.394,.663,.031),(6.176,.31,-.364,.036),(10.683,.852,.411,.018),(14.844,.419,-.316,.012),(18.896,.739,.536,.014),(25.,.548,-.613,.017),(27.518,.404,.473,.021),(29.25,.641,-.769,.013),(30.813,.231,-.346,.019),(34.051,.941,-.67,.013),(44.805,.641,-.474,.016),(55.976,.414,.183,.017),(61.4,.434,-.067,.026),(74.846,.771,.561,.009),(80.7,.681,.517,.008),(83.564,1.082,-.511,.016),(86.484,.934,.377,.026),(87.761,.837,-.261,.012)]:
  ink(*x)
 for pos,freq,a,p in [(3.013,1759,.016,-.54),(10.955,1318,.02,.551),(11.128,1976,.009,.739),(12.493,987.,.012,.53),(21.427,1511.,.032,.34),(23.77,1968.,.024,-.315),(25.157,1431.,.013,.57),(30.482,2773.,.016,-.72),(30.721,1792.,.013,-.51),(44.961,2293.,.011,-.366),(45.493,1821.,.013,.21),(58.949,1568.,.016,.512),(65.443,1976.,.023,.284),(79.231,1760.,.011,.67),(85.478,1571.,.006,-.163)]:
  porcelain(pos,a,p,freq)
 # 青瓷盏中的水柱，有效气柱越来越短，气泡声逐渐上扬
 t=arr(2.659);u=t/t[-1]
 a=band(noise(len(t)),1174,6241)*.56+band(noise(len(t)),287,2733)
 y=voicepath(435.+u*691.+66.*np.sin(31*t)+137.*np.sin(133*t))
 m=(a+.105*y)*fade(t,.369,.291)*(.81+.183*np.cos(13*t))
 mix(21.332,scale(m,.055),np.linspace(-.318,.317,len(t)))
 for j in range(97):
  x=uniform(.04,2.55)
  drop(21.338+x,uniform(548,2291)+x*338.,uniform(.004,.014),-.311+.246*x,uniform(.032,.146))
 wet(37.076,.982,.131,.133,73);wet(38.109,.694,.084,-.424,47);wet(39.242,.717,.117,.27,51)
 for t,p in [(42.583,-.274),(43.625,.261)]:
  wood(t,.176,p,.881,1.473);wood(t+.058,.036,-p,.82,.77)
  wet(t+.02,.224,.038,p,12)
 for t0,d,p,v in [(47.481,.789,.41,.029),(48.413,1.021,-.3,.037),(49.412,.549,.33,.032),(50.041,.791,-.19,.043)]:
  t=arr(d);f=216.+37.*np.sin(t*12.+t0)+13.*np.sin(146.*t)
  a=voicepath(f)+.336*voicepath(f*3.1)+.29*band(noise(len(t)),437.,3511.)
  mix(t0,scale(a*fade(t,.126,.177)*(.59+.38*np.sin(43*t)),v),p)
 wood(50.562,.172,-.094,.654,1.411);wood(50.713,.071,.223,.736,.71)
 wet(51.196,1.834,.066,.384,68)
 wet(52.994,1.631,.121,-.681,93);wet(53.571,1.977,.069,.673,64)
 for j in range(8):wood(52.123+j*.122,.044*math.exp(-.113*j),(-1)**j*.461,.624+.031*j,.94)
 wet(62.875,.317,.071,.061,18);drop(62.875,694.,.093,.179,.261);drop(62.978,1031.,.047,-.166,.209)
 for j in range(36):drop(63.091+rand()*1.177,uniform(1910.,3270.),uniform(.005,.014),uniform(-.9,.9),.153)
 # 花瓣落绢在片末近乎无声处
 ink(88.054,.166,-.163,.016)
def movement(t0,d,v,p,variant=0):
 t=arr(d);u=t/d
 w=np.exp(-7.57*np.abs(u-.687))*fade(t,d*.612,d*.296)
 f=141.+u*u*2631.
 raw=band(noise(len(t)),71,573)+.183*band(noise(len(t)),419.,3221.)
 y=raw*(.89+.12*np.sin(49*t+variant))+.085*voicepath(f*(.261+.17*np.sin(2.43*t)))
 mix(t0-.692*d,scale(y*w,v),p*np.cos(u*np.pi))
def drum(t0,f,vol,pan=.0,depth=1.):
 d=1.74*depth;t=arr(d);u=t/d
 fundamental=voicepath(f*(1.+1.126*np.exp(-t*40.)+.143*np.exp(-t*3.1)))
 split=voicepath(f*(1.454+.89*np.exp(-t*38.)+.087*np.sin(t*10)*np.exp(-t*3.)))
 dry=(fundamental+.52*split*np.exp(-5.1*t)+.27*voicepath(f*2.611*(1.+.37*np.exp(-t*13.6)))*np.exp(-11.*t))*np.exp(-4.81*u)
 a=dry+.54*band(noise(len(t)),82,662.)*np.exp(-t*16.)+.44*band(noise(len(t)),533.,4300.)*np.exp(-t*49.)
 mix(t0,scale(a*fade(t,.003,.31),vol),pan)
def accents():
 for counter,(t,d,v,p) in enumerate([(3.147,.87,.037,-.6),(6.99,1.937,.131,.621),(10.73,1.441,.048,-.466),(19.183,.553,.022,.74),(24.18,.673,.029,.56),(36.559,1.113,.083,.581),(42.077,.833,.033,-.64),(47.573,1.436,.046,.41),(50.924,3.476,.156,-.66),(53.461,2.117,.163,-.83),(56.037,1.714,.073,.511),(59.243,1.461,.079,-.63),(61.997,1.416,.043,.47),(64.486,2.639,.147,-.741),(67.584,2.421,.132,.591),(73.354,1.172,.059,-.66),(85.934,1.411,.027,.64)]):
  movement(t,d,v,p,counter)
 for t,f,v,d in [(6.97,49.,.166,1.18),(36.621,73.42,.183,1.),(42.555,49.,.081,.7),(43.613,49.,.073,.67),(47.534,69.3,.083,.8),(50.952,43.65,.276,1.314),(53.397,65.41,.142,1.1),(56.081,43.65,.076,.871),(59.164,65.41,.167,1.124),(62.896,73.42,.136,.849),(64.427,65.41,.22,1.264),(67.574,43.66,.223,1.236),(70.738,49.,.094,1.091),(73.451,73.42,.086,.71)]:
  drum(t,f,v,.0,d)
 for tim,rate,span in [(50.91,.139,1.19),(64.451,.184,.731),(67.547,.137,.974)]:
  for j in range(6):drum(tim-rate*(6-j),86.+j*3.,span*(.027+.0141*j),(-1)**j*.46,.381+.044*j)
 for tm,vol in [(7.,.075),(51.,.129),(53.614,.06),(64.473,.091),(67.541,.077)]:
  t=arr(3.473)
  y=band(noise(len(t)),277.,8106.)
  y=.71*y+.49*band(noise(len(t)),3064.,12740.)
  mix(tm-.165,scale(y*fade(t,.337,.59)*np.exp(-t*1.31),vol),.28)
def bounce(data,span,level):
 # 无外部混响文件。前六个反射面保留方向，晚场用经滤波的衰减脉冲。
 for ch in range(2):
  t=arr(span)
  phrase=data[:,ch]*.79+data[:,1-ch]*.21
  wet=np.zeros(count,np.float32)
  ir=band(noise(len(t)),181,5431)*np.exp(-t*6.9/span)*fade(t,.064,.1)
  ir*=.776/np.sqrt(np.sum(ir[::3]**2)*3)
  wet+=signal.oaconvolve(phrase.astype('f'),ir,mode='full')[:count]
  for i,delay in enumerate([.019,.0311,.0537,.0961,.1274,.2126]):
   k=int((delay+.0057*ch*math.sin(1.61*i+1.3))*sr)
   wet[k:]+=phrase[:-k]*(.434-.043*i)
  data[:,ch]+=wet*level
def save(trackname,action,seed,ring,gain):
 global buf,rr,rand,noise,uniform
 rr=random.Random(seed);rand=rr.random;uniform=rr.uniform;generator=np.random.default_rng(seed+44)
 noise=lambda n:generator.standard_normal(n,dtype=np.float32)
 buf=np.zeros((count,2),'f')
 action()
 bounce(buf,ring,gain)
 edge=sr//3;mask=np.sin(np.linspace(0.,.5*np.pi,edge))**2
 buf[:edge,:]*=mask[:,None];buf[-edge:,:]*=mask[::-1,None]
 wavfile.write(D/trackname,sr,np.int16(np.clip(buf,-.99,.99)*32767))
 print(trackname,'peak',abs(buf).max(),'rms dB',20*np.log10(np.mean(buf**2)**.5),flush=True)
if __name__=='__main__':
 save('01-沿河市声.wav',surroundings,1472,1.47,.267)
 save('02-动作拟音.wav',details,773,1.32,.187)
 save('03-鼓与过门.wav',accents,512,2.16,.256)

