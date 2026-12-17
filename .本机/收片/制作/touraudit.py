"""本地导览母版的独立媒体校验。"""
from pathlib import Path
import subprocess as sp,sys,os,json,csv,hashlib
import numpy as np
from score import H
from audit import features
assets=H/'汴河一日'
def verify(src,n):
 streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(src)]))['streams']
 v,a=streams
 assert v['width']==1920 and v['height']==1080 and v['r_frame_rate']=='30/1' and int(v['nb_frames'])==n
 assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and a['codec_name']=='aac' and a['channels']==2
 assert max(abs(float(x['duration'])-n/30) for x in streams)<.026
 with src.open('rb') as f:q=f.read(524288)
 assert q.find(b'moov')>0 and q.find(b'moov')<q.find(b'mdat')
 sp.run(['ffmpeg','-v','error','-nostdin','-xerror','-threads','2','-i',str(src),'-map','0','-f','null','-'],check=True)
 quality=features(['-i',str(src)],n).astype('f')
 steps=np.mean(np.abs(np.diff(quality,axis=0)),axis=1)
 print(src.name,n,'亮度、对比度、帧差下限',quality.mean(axis=1).min(),quality.std(axis=1).min(),steps.min(),'剪接点',(np.nonzero(steps>24.)[0]+1).tolist()[:16],flush=True)
 # visit.js 在最后 1/1.62 秒做线性淡出，最后十余帧单独检验。
 if n==1170:
  ending=quality[-18:].mean(axis=1)
  assert np.all(np.diff(ending)<0.) and ending[-1]<.104*ending[0],ending
 assert min(quality[:n-(18 if n==1170 else 0)].std(axis=1))>6 and min(steps)>.03
 table=H/'核验'/('游览' if n==1170 else '同机位')
 with table.with_suffix('.csv').open('w',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['时间（秒）','亮度','亮度标准差','相邻帧变化'])
  for i,x in enumerate(quality):w.writerow([round(i/30.,4),x.mean(),x.std(),steps[i-1] if i>0 else ''])
def clone(src,dst):
 tmp=dst.with_name('.'+dst.name+'.part')
 sp.run(['cp','-c',str(src),str(tmp)],check=True)
 assert src.stat().st_size==tmp.stat().st_size;tmp.replace(dst)
if __name__=='__main__':
 staged='--install' in sys.argv
 wide=H/'测试'/'街景精绘.mp4' if staged else assets/'原机位-花摊.mp4'
 whole=H/'测试'/'重录.mp4' if staged else assets/'preview.mp4'
 verify(wide,129);verify(whole,1170)
 if staged:
  clone(wide,assets/'原机位-花摊.mp4')
  clone(whole,assets/'preview.mp4')
  clone(whole,H/'成片'/'汴河一日-人物重制.mp4')

