from scipy.io import wavfile
from score import H
import numpy as np
import sys
sr,a=wavfile.read(H/'配乐'/'花过虹桥-人声与伴奏.wav')
a=a.astype('f').mean(axis=1)/2**31
def sample(start,dur=6.,hop=.05):
 for t in np.arange(start,start+dur-.001,hop):
  x=a[round(t*sr):round(t*sr)+round(hop*sr)]
  s=abs(np.fft.rfft(x*np.hanning(len(x)),n=8192));freq=np.fft.rfftfreq(8192,1./sr)
  bands=[0.,160.,450.,950.,1650.,3300.,6900.,11900.]
  b=np.array([np.max(s[(freq>=lo)&(freq<hi)]) for lo,hi in zip(bands,bands[1:])])
  print('%.2f'%t, str(int(freq[np.argmax(s*(freq>181)*(freq<1011))])).rjust(4),''.join(' ░▒▄▅▆▇███'[int(v)] for v in (np.log10(np.maximum(b,1.e-4))*3+3.45).clip(0,9)),round(20*np.log10(np.mean(x*x)**.5+.00001)))
sample(*[float(m) for m in sys.argv[1:]])
