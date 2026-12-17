"""成片规格、画面连续性、音频解码和响度总表。传 --ready 时仅查已导出的成片。"""
from pathlib import Path
import re,subprocess as sp,csv,json,os,sys
import numpy as np
from score import H
from audit import features
OUT=H/'成片';D=H/'核验';D.mkdir(exist_ok=True)
C=H/'测试'/'媒体核验';C.mkdir(exist_ok=True,parents=True)
specs=[
 ('花过虹桥',2160,24,0),('花过虹桥-竖屏',2160,24,1),('花过虹桥-竖屏副歌',936,24,1),
 ('花过虹桥-十五秒横屏',360,24,0),('花过虹桥-十五秒竖屏',360,24,1),
 ('花娘-从首版到银幕',636,24,1),('花娘-金线开妆',144,24,1),('花娘-转身赠花',168,24,0),
 ('从汴河到星海-人物重制',1770,30,0),('汴河一日-人物重制',1170,30,0),
 ('花过虹桥-无歌词',2160,24,0),('花过虹桥-竖屏-无歌词',2160,24,1)]
def inspect(spec):
 name,n,rate,up=spec
 f=OUT/(name+'.mp4')
 cache=C/(name+'.json')
 if cache.is_file() and cache.stat().st_mtime_ns>max(f.stat().st_mtime_ns,Path(__file__).stat().st_mtime_ns):
  return json.loads(cache.read_text())
 m=json.loads(sp.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(f)]))
 v,a=m['streams']
 assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and a['codec_name']=='aac' and a['channels']==2
 assert int(v['nb_frames'])==n and v['r_frame_rate']==str(rate)+'/1'
 assert abs(float(v['duration'])-n/rate)<.002 and abs(float(a['duration'])-n/rate)<.028
 assert (int(v['width']),int(v['height']))==((1080,1920) if up else (1920,1080))
 with f.open('rb') as g:
  whole=g.read(2**20)
 assert whole.find(b'moov')>0 and whole.find(b'moov')<whole.find(b'mdat')
 samples=features(['-i',str(f)],n,bool(up)).astype('f')
 y=samples.std(axis=1);d=np.abs(np.diff(samples,axis=0)).mean(axis=1)
 center=y[6:-18];stuck=d[6:-19]<.016
 intervals=np.diff(np.where(~np.r_[False,stuck,False])[0])-1
 runs=max(intervals,default=0);marks=np.where(center<1.6)[0]+6
 meters=sp.run(['ffmpeg','-hide_banner','-nostdin','-nostats','-xerror','-i',str(f),'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],check=True,text=True,stderr=sp.PIPE).stderr.rsplit('Summary:',1)[-1]
 level=float(re.search(r'I:\s*([-0-9.]+) LUFS',meters).group(1));peak=float(re.search(r'Peak:\s*([-0-9.]+) dBFS',meters).group(1))
 assert np.isfinite(level) and level>-39.
 row=[name+'.mp4',f.stat().st_size,v['width'],v['height'],n,rate,n/rate,a['sample_rate'],a['channels'],level,peak,round(float(min(center)),2),int(runs),len(marks),' '.join(map(str,marks[:10]))]
 print(row,flush=True)
 cache.write_text(json.dumps(row,ensure_ascii=False))
 return row
def review():
 rows=[]
 for spec in specs:
  if '--ready' in sys.argv and not (OUT/(spec[0]+'.mp4')).exists():continue
  rows.append(inspect(spec))
 if len(rows)!=len(specs):return
 with (D/'放映文件.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['文件','字节','宽','高','总帧数','帧率','时长（秒）','采样率','声道','综合响度 LUFS','真峰值 dBTP','片中亮度标准差下限','片中连续近静止帧','片中近纯色帧','需复看画格']);w.writerows(rows)
 for row in rows:
  if row[10]>-.8 or row[-2] or row[-3]>6:print('回看',row,flush=True)
if __name__=='__main__':review()

