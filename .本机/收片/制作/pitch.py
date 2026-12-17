"""检查主唱停顿、打击乐和低频音高。"""
import numpy as np
from score import H
from scipy.io import wavfile
sr,a=wavfile.read(H/'配乐'/'花过虹桥-人声与伴奏.wav')
a=a.astype('f').mean(axis=1)/2**31
window=np.hanning(int(sr*.529))
nt=131072
fs=np.fft.rfftfreq(nt,1./sr)
midi=np.round(np.log2(np.maximum(fs,1.)/440.)*12+69).astype(int)
events=[]
for t in np.arange(.15,90.,.1):
 x=a[int(t*sr):int(t*sr)+len(window)];y=abs(np.fft.rfft(x*window,n=nt))
 ids=np.argsort(-y*(fs>34)*(fs<166))[:9]
 events.append((t,fs[ids[0]],midi[ids[0]],y[ids[0]]/nt,np.argmax(y),y.max()/nt,np.mean(x*x)**.5))
for t0,t1 in [(0,10),(13,24),(24,36),(36,46),(46,51),(51,56),(56,62),(62,67),(67,73),(73,79),(80,86),(86,90)]:
 x=np.array([r for r in events if t0<r[0]<=t1])
 notes=[]
 for i0 in range(2):
  z=x[:,2].astype(int) if not i0 else midi[x[:,4].astype(int)]
  energy=np.bincount(z%12,weights=x[:,3+2*i0],minlength=12);energy/=max(energy.sum(),.00001)
  notes.append(','.join('C C# D Eb E F Gb G Ab A Bb B'.split()[i]+'%d'%round(energy[i]*100.) for i in np.argsort(-energy)[:4]))
 print(t0,t1,*notes,round(20*np.log10((x[:,6]**2).mean()**.5+.000001),2))
for s in [6.84,36.63,42.57,43.64,47.4,50.95,51.17,53.22,56.03,59.16,62.,64.47,67.46,69.,73.,74.4]:
 e=min(events,key=lambda q:abs(s-q[0]));print('%5.2f %3.1f %5.4f'%(e[0],e[1],e[3]),end='   ')

