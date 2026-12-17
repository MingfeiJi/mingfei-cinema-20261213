"""核对剪辑分轨的时间基准和相加后的样本。验证所有导出声轨的左右声道与时长。"""
from score import H
from pathlib import Path
import numpy as np,sys,wave,subprocess as sp,csv,json
F=H/'配乐';D=H/'核验';D.mkdir(exist_ok=True)
music=sorted((F/'剪辑分轨').glob('*.wav'))
assert len(music)==4
def read(p):
 cmd=['ffmpeg','-v','error','-ignore_length','0','-threads','1','-i',str(p),'-f','s32le','-acodec','pcm_s32le','-']
 return np.frombuffer(sp.check_output(cmd),np.int32).reshape((-1,2))
def check():
 mix=F/'花过虹桥-电影混音.wav'
 s=read(mix).astype(np.int64);assert s.shape==(90*48000,2)
 for p in music:s-=read(p)
 biggest=int(abs(s).max())
 print('分轨极差（24 bit）',biggest/256,flush=True);assert biggest<=256*6
 r=[]
 for p in [mix,*music,F/'金线开妆.wav',F/'花娘造型短片.wav',F/'花过虹桥-环境与动作.wav']:
  m=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams'][0]
  expect={'金线开妆.wav':6.,'花娘造型短片.wav':26.5}.get(p.name,90.)
  assert int(m['channels'])==2 and m['codec_name']=='pcm_s24le' and int(m['sample_rate'])==48000 and abs(float(m['duration'])-expect)<.00001
  x=read(p).astype('f')/2147483648.
  assert len(x)==48000*expect
  rms=np.sqrt((x*x).mean(axis=0));diff=(abs(x[:,0]-x[:,1])).mean()
  assert rms.min()>.00001 and diff>.00001 and np.max(abs(x))<.999
  r.append([p.name,m['sample_rate'],m['channels'],m['codec_name'],len(x),expect,round(float(20*np.log10(np.max(abs(x)))),2),round(float(rms[0]),5),round(float(rms[1]),5),biggest/256 if p==mix else ''])
 with (D/'分轨与混音.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['文件','采样率','声道','格式','样本数','秒数','样本峰值 dBFS','左声道有效值','右声道有效值','与四轨求和的最大差异（24 位量化单位）']);w.writerows(r)
 print('通过',len(r),'条',flush=True)
if __name__=='__main__':check()

