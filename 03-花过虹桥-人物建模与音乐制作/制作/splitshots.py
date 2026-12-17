"""从无歌词版无重压拆出 27 段独立有剪点的视频，供 Blender 时间线和其他剪辑软件使用。"""
import argparse,os,subprocess as sp,sys,json,shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from score import cuts,H
ff=['ffmpeg','-nostdin','-v','error','-y']
def shard(up=False,test=False):
 base=H/('测试/剪辑验证' if test else '剪辑')
 sub=base/('竖屏镜头' if up else '横屏镜头')
 sub.mkdir(exist_ok=True,parents=True)
 source=H/'成片'/('花过虹桥'+('-竖屏' if up else '')+'-无歌词.mp4')
 points=[s['start'] for s in cuts.values()]
 with TemporaryDirectory(dir=base,prefix='拆条-') as d:
  tmp=Path(d)
  if test:
   source=tmp/'内部序号样本.mp4'
   sp.run(ff+['-f','lavfi','-i','testsrc2=s=' + ('270x480' if up else '480x270')+':r=24','-t','90','-c:v','libx264','-threads','2','-crf','26','-preset','ultrafast','-force_key_frames',','.join('%.8f'%(i/24.) for i in points),str(source)],check=True)
  assert source.is_file(),source
  sp.run(ff+['-i',str(source),'-an','-map','0:v:0','-c:v','copy','-f','segment','-segment_frames',','.join(map(str,points[1:])),'-segment_start_number','1','-reset_timestamps','1','-segment_format_options','movflags=+faststart',str(tmp/'%02d.mp4')],check=True)
  for i,s in cuts.items():
   frag=tmp/('%02d.mp4'%i)
   meta=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(frag)]))['streams']
   assert len(meta)==1
   v=meta[0]
   assert v['r_frame_rate']=='24/1' and int(v['nb_frames'])==s['frames'],(s['slug'],v['nb_frames'],s['frames'])
   assert abs(float(v['duration'])-s['frames']/24)<.002
   assert int(v['width'])>int(v['height']) if not up else int(v['width'])<int(v['height'])
  for i,s in cuts.items():(tmp/('%02d.mp4'%i)).replace(sub/(s['slug']+'.mp4'))
 print(sub,len(cuts),'段已校验',flush=True)
if __name__=='__main__':
 shard('--vertical' in sys.argv,'--test' in sys.argv)

