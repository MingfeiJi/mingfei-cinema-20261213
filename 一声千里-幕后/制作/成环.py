"""《一眼汴京》15 秒循环片。使用本包四段有光色的无声镜头，不需其他工程。
python3 制作/成环.py 横屏          用 4K 机位剪辑，省略「横屏」会使用竖屏
python3 制作/成环.py              用剪过的四段影片和混音重新成片，另存副本
python3 制作/成环.py 分轨          直接混合两条独立的 WAV。替换后保留 15 秒长度
python3 制作/成环.py 重新调色       从 146 帧眼部场景和 04 包中的 214 帧灯市重新合成。详见验收说明
"""
import os,sys,json,hashlib,tempfile,datetime,csv,subprocess as sp
import numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent;M=D.parent
T=M/'检片/瞳里';T.mkdir(exist_ok=True,parents=True)
C=M/'一眼汴京'
wide='横屏' in sys.argv;plate=C/'横屏'if wide else C
width,height=(3840,2160)if wide else(1080,1920)
wh='%dx%d'%(width,height)
origin=T/'横向' if wide else T
tag='一眼汴京-4K' if wide else '一眼汴京'
sys.path.insert(0,str(D))
from 题签 import build,streams,uid
ff=['ffmpeg','-v','error','-xerror','-nostdin','-threads','2','-filter_threads','2']
sound=['-c:a','aac','-ar','48000','-ac','2','-b:a','288k']
color='-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart'.split()
plan=[('01-灯在眼底',105,146),('02-越过虹桥',1,74),('03-一城月色',1,140),('04-回眸',1,104)]
def gate(p,n,a=False):
 v,*audio=streams(p)
 assert (int(v['nb_frames']),v['width'],v['height'],v['r_frame_rate'])==(n,width,height,'24/1'),(p,v['r_frame_rate'],v.get('nb_frames'))
 assert v['color_space']=='bt709' and abs(float(v['duration'])-n/24.)<.0001,(p,v)
 assert len(audio)==int(a)
 if a:assert abs(float(audio[0]['duration'])-15)<.001 and audio[0]['sample_rate']=='48000' and audio[0]['channels']==2
 sp.run(ff+['-i',p,'-f','null','-'],check=True)
def decodehash(path):
 return sp.check_output(ff+['-i',path,'-map','0:v','-an','-threads','1','-f','hash','-hash','sha256','-']).decode().strip().split('=')[-1]
def rushes(dst):
 rawroot=Path(os.getenv('WIDE_RAW' if wide else 'VERTICAL_RAW',str(origin/'街景')))
 refs=[origin/'穿桥',rawroot/'21-千盏',rawroot/'22-汴京月',origin/'穿桥']
 index=[]
 for j,(title,a,b)in enumerate(plan):
  for i in range(a,b+1):
   rel=('%04d.png'if j in(0,3)else'%05d.png')%i
   src=refs[j]/rel
   assert src.is_file(),src
   import struct
   with src.open('rb')as inp:
    hd=inp.read(24);inp.seek(-12,2);tail=inp.read()
   assert hd[:4]==b'\x89PNG' and struct.unpack('>II',hd[16:24])==(width,height) and tail[4:8]==b'IEND',src
   index.append([len(index),title,i,src])
 assert len(index)==len(set(row[-1]for row in index))==360
 return index
def checkChild(p):
 if p.wait()!=0:raise RuntimeError(str(p.args)[:283])
def grade(dst):
 index=rushes(dst)
 with tempfile.TemporaryDirectory(dir=T,prefix='灯市-') as temporary:
  folder=Path(temporary)
  for j,_,_,source in index:(folder/('%04d.png'%j)).symlink_to(source)
  prepared=build();video=folder/'色片.mp4'
  settings=['-map','0:v','-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1',
    '-c:v','libx264','-preset','medium','-crf','13'if wide else'12','-bf','0','-g','24','-r','24','-profile:v','high','-level:v','5.1'if wide else'4.2','-force_key_frames','expr:eq(n,42)+eq(n,116)+eq(n,256)','-threads','4','-maxrate','125M'if wide else'58M','-bufsize','189M'if wide else'88M','-video_track_timescale','12288']
  out=sp.Popen(ff+['-f','rawvideo','-pix_fmt','rgba','-s',wh,'-framerate','24','-i','pipe:0',*settings,*color,video],stdin=sp.PIPE)
  op=sp.Popen([prepared,D/'入眼.metal','2' if wide else'1',*map(str,range(360))],stdin=sp.PIPE,stdout=out.stdin)
  out.stdin.close()
  rd=sp.Popen(ff+['-framerate','24','-start_number','0','-i',folder/'%04d.png','-pix_fmt','rgba','-threads','2','-f','rawvideo','pipe:1'],stdout=op.stdin)
  op.stdin.close()
  try:
   for child in (rd,op,out):checkChild(child)
  finally:
   for child in (rd,op,out):
    if child.poll()is None:child.terminate();child.wait()
  gate(video,360)
  sp.run(ff+['-i',video,'-map','0:v','-c','copy','-f','segment','-segment_frames','42,116,256','-reset_timestamps','1','-segment_format','mp4','-segment_format_options','movflags=faststart',folder/'p-%02d.mp4'],check=True)
  cuts=[]
  for j,(label,a,b)in enumerate(plan):
   src=folder/('p-%02d.mp4'%j)
   gate(src,b-a+1)
   if (dst/(label+'.mp4')).exists():assert uid(src)==uid(dst/(label+'.mp4'))
   else:src.rename(dst/(label+'.mp4'))
   cuts.append(uid(dst/(label+'.mp4')))
  master=decodehash(video)
 with (dst/'循环剪辑点.csv').open('w',newline='',encoding='utf-8-sig')as f:
  q=csv.writer(f);q.writerow(['时间线画格（0 起）','源镜头','镜内画格（1 起）','单帧源文件 SHA256'])
  for j,title,i,source in index:q.writerow([j,title,i,uid(source)])
 return master
def combine(src,dest,parts=False):
 paths=[src/(title+'.mp4')for title,a,b in plan]
 for a,(_,lo,hi)in zip(paths,plan):gate(a,hi-lo+1)
 with tempfile.TemporaryDirectory(dir=T,prefix='装片-')as temp:
  folder=Path(temp)
  for i,p in enumerate(paths):(folder/('%d.mp4'%i)).symlink_to(p)
  concat=folder/'list.ffconcat';concat.write_text('ffconcat version 1.0\n'+''.join("file '%d.mp4'\n"%i for i in range(len(paths))))
  aud=['-i',C/'灯市混音.wav','-map','0:v:0','-map','1:a:0']
  if parts:aud=['-i',C/'演唱.wav','-i',C/'倒影与过门.wav','-filter_complex','[1:a][2:a]amix=inputs=2:normalize=0:duration=longest[a]','-map','0:v:0','-map','[a]']
  z=folder/'film.mp4'
  sp.run(ff+['-f','concat','-safe','0','-i',concat,*aud,'-c:v','copy','-bsf:v','setts=pts=N*512:dts=N*512:duration=512','-video_track_timescale','12288',*sound,*color,'-metadata','title='+tag+' · 花过虹桥','-metadata','comment=花娘和船工为虚构人物。角色设定含 AI 辅助创作，歌曲由 ACE-Step 合成。',z],check=True)
  gate(z,360,True)
  if dest.exists():assert uid(z)==uid(dest)
  else:z.rename(dest)
 return decodehash(dest)
def run():
 publish='收片'in sys.argv
 stamp=datetime.datetime.now().strftime('%m%d-%H%M%S')
 src=plate
 master=None
 if publish or '重新调色' in sys.argv:
  src=plate if publish else M/('新调色-'+stamp)
  src.mkdir(exist_ok=True,parents=True)
  master=grade(src)
 dst=(C/(tag+'.mp4')) if publish else (src/(tag+'-'+stamp+'.mp4'))
 sig=combine(src,dst,'分轨'in sys.argv)
 if master:assert master==sig,'分段拼合有差异'
 print('成片',dst.name,dst.stat().st_size,uid(dst),sig,flush=True)
if __name__=='__main__':run()
