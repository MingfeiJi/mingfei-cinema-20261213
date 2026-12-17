"""60 秒人物篇专用分轨。从第 766 帧接原片第 1486 帧。最后一句旁白和花娘的歌声分开保留。"""
from 混音 import *
def cap(t):
 a,b,c,m=map(int,t.replace(',',':').split(':'))
 return a*3600+b*60+c+m/1000.
def main():
 V=A/'人物篇';V.mkdir(exist_ok=True)
 base=Path(os.getenv('K2',H.parent/'02-花过虹桥-剪辑工程与四条分轨'))
 p=V/'尾段演唱与场景.wav'
 if not p.exists():
  score=raw(base/'配乐/花过虹桥-电影混音.wav',off=60,d=30)
  assert len(score)==n(30);save(p,score)
 if not (A/'分轨/02-花市与船声.wav').exists():final()
 if not (T/'话字.tsv').exists():talk()
 speech=raw(A/'分轨/01-国语旁白.wav')[:n(60)]
 music=raw(A/'分轨/02-花市与船声.wav')[:n(60)]
 speech[n(27.):]=0
 key=A/'录音/等花-serena-72369.wav'
 fx='highpass=f=79:p=2,highpass=f=71:p=1,equalizer=f=6070:t=q:w=1.6:g=-1.7,acompressor=threshold=0.067:ratio=1.85:attack=6:release=72:knee=3:link=maximum,atempo=0.954'
 line=raw(key,fx,1)
 lvl=np.mean(line[:len(line)//2400*2400,0].reshape(-1,2400)**2,axis=1)
 rms=math.sqrt(np.mean(lvl[lvl>max(lvl)*.025]))
 line*=gain(-21.35)/rms
 line[:]=.56*np.tanh(line/.56)
 send(speech,27.40,line,2.2,.02,.016)
 score=raw(p)
 # 先留半拍余音，让船与人声换气。至「轻轻一划」保持原版时间点。
 u=np.arange(len(score))/rate
 z=np.clip((u-1.601)/.354,0,1)
 score*=(z*z*(3-2*z))[:,None]
 music[n(30):]*=np.interp(u,[0.,1.55,1.96,30.],[1.,1.,0.,0.])[:,None]
 music[n(30):]+=score*.98
 bed=speech+music
 from scipy.ndimage import maximum_filter1d,uniform_filter1d
 pk=maximum_filter1d(np.max(abs(bed),axis=1),size=1125)
 env=uniform_filter1d(np.clip(gain(-1.95)/np.maximum(pk,1e-4),0,1),size=518)[:,None]
 speech*=env;music*=env
 for name,x in [('人物解说',speech),('留出演唱',music),('人物混音',speech+music)]:save(V/(name+'.wav'),x)
 reading=raw(V/'人物解说.wav')+raw(V/'留出演唱.wav')
 assert np.max(abs(raw(V/'人物混音.wav')-reading))<3.2e-7
 lines=[s for s in (T/'话字.tsv').read_text().splitlines() if int(s.split('\t')[0])<653]
 lines+=['658\t696\t她卖了一天的花','698\t737\t唯独这一枝不卖']
 (T/'人物话字.tsv').write_text('\n'.join(lines)+'\n')
 labels=[(int(a)/24,int(b)/24,s)for a,b,s in [row.split('\t')for row in lines]]
 # 歌词原来就在片子上，外置版留给剪辑软件。
 for segment in (base/'成片/花过虹桥-竖屏.srt').read_text().strip().split('\n\n'):
  _,ts,lyric=segment.split('\n')
  a,b=[cap(t) for t in ts.split(' --> ')]
  if a>=61.9:labels.append((max(a-30,766/24),b-30,lyric))
 assert labels[-1][-1]=='送你啦' and len(labels)==22
 with (H/'这一枝不卖.srt').open('w') as w:
  for k,(a,b,s) in enumerate(labels):w.write(f'{k+1}\n{ms(a)} --> {ms(b)}\n{s}\n\n')
 print('人物篇',len(reading)/rate,'秒',len(labels),'句',flush=True)
if __name__=='__main__':main()
