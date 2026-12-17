"""在 macOS 上从对照底片和题字源文件生成一份新片。

需要 Xcode 命令行工具、Python 3、FFmpeg 与 ffprobe。运行 python3 重出.py。
想改屏幕上的字，打开「题字.mm」搜索「先看她的眼睛」「收掉嘴角」或「花过虹桥」。
原片与源文件保留。音乐沿用底片中的 AAC 音轨。
"""
from pathlib import Path
import os,sys,json,datetime,tempfile,subprocess as sp
D=Path(__file__).resolve().parent
def cut(dst):
 src=D/'细节-无字.mp4'
 assert not dst.exists() and src.is_file()
 with tempfile.TemporaryDirectory(dir=D)as path:
  d=Path(path);mm=d/'题字';tmp=d/'眼里有灯.mp4'
  sp.run(['clang++','-std=c++17','-O2','-fobjc-arc','-framework','AppKit','-framework','CoreText','-framework','ImageIO',D/'题字.mm','-o',mm],check=True)
  ff=['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-filter_threads','1']
  inp=sp.Popen(ff+['-i',src,'-an','-pix_fmt','rgba','-threads','1','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
  typ=sp.Popen([mm],stdin=inp.stdout,stdout=sp.PIPE);inp.stdout.close()
  fmt='scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p'
  settings=['-map','0:v:0','-map','1:a:0','-c:a','copy','-vf',fmt,'-c:v','libx264','-threads','3','-profile:v','high','-level:v','4.1','-pix_fmt','yuv420p','-r','24','-preset','medium','-crf','12','-maxrate','44M','-bufsize','52M','-g','24','-force_key_frames','1.75,4.541667,8.208333,10.375,11.5','-movflags','+faststart','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-metadata','title=眼里有灯 · 花过虹桥','-metadata','comment=两次 Blender 演算的同帧对照。口角段 0.5 倍速。角色设定含 AI 生成内容，歌声与伴奏由 ACE-Step 合成。']
  out=sp.Popen(ff+['-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-framerate','24','-i','pipe:0','-i',src,*settings,tmp],stdin=typ.stdout)
  typ.stdout.close()
  assert [k.wait() for k in [inp,typ,out]]==[0,0,0]
  v,a=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',tmp]))['streams']
  assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1080,1920,'24/1',360)
  assert a['codec_name']=='aac' and abs(float(a['duration'])-15)<.025
  sp.run(ff+['-i',tmp,'-map','0:v','-map','0:a','-f','null','-'],check=True)
  if dst.exists():raise FileExistsError(dst)
  tmp.rename(dst)
  print('已完成',dst.name,dst.stat().st_size,flush=True)
if __name__=='__main__':
 cut(D/('眼里有灯-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.mp4'))
