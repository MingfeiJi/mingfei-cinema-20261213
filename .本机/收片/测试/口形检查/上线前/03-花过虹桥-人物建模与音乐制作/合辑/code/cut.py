"""Montage. FFmpeg decodes at exact boundaries, Metal composites each 30 Hz frame. Run from the project folder."""
import sys,os,subprocess as sp
from pathlib import Path
# 04 展示实机、同机位走街与独立的离线渲染，08 与 09 保留原演奏和演示。音轨仍用已完成的 59 秒编曲。
base=Path('..')
b=base/'汴河一日'/'preview.mp4'
v=base/'汴河一日'/'原机位-花摊.mp4'
h=Path('花娘侧听.mp4')
p=Path('试奏.mp4')
o=Path('orbit.mp4')
demo='test' in sys.argv
assert all(z.exists() for z in [b,p,v,h,o])
cuts=[(o,0,60),(b,82,120),(v,24,31),(b,240,51),(h,10,53),(b,546,120),(b,710,75),
 (p,0,119),(p,455,235),(None,0,96),(o,60,810)]
assert sum(i[2] for i in cuts)==1770
testpts=[5,97,192,213,249,263,282,314,325,408,479,554,685,731,817,892,929,957,1033,1155,1329,1469,1523,1694]
args=['ffmpeg','-y','-v','error','-threads','2','-f','rawvideo','-pix_fmt','rgba','-s','1920x1080','-r','30','-i','pipe:0']
if demo:
 args+=['-vf','scale=414:-2:flags=lanczos,tile=4x6','-frames:v','1','-q:v','2','proof.jpg']
else:
 args+=['-vf','scale=in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-pix_fmt','yuv420p','-profile:v','high','-preset','fast','-threads','4','-crf','15','-maxrate','40M','-bufsize','50M','-g','60','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-movflags','+faststart','silent.mp4']
sink=sp.Popen(args,stdin=sp.PIPE)
shader=sp.Popen(['./prism']+(list(map(str,testpts)) if demo else []),stdin=sp.PIPE,stdout=sink.stdin)
sink.stdin.close()
def run(source,pos,n):
 cmd=['ffmpeg','-nostdin','-loglevel','error','-threads','2','-filter_threads','2']
 if source:cmd+=['-ss',str(pos/30),'-i',str(source)]
 else:cmd+=['-f','lavfi','-i','color=c=black:s=1920x1080:r=30']
 cmd+=['-frames:v',str(n),'-an','-vf','scale=in_color_matrix=bt709:out_range=full,format=rgba','-pix_fmt','rgba','-c:v','rawvideo','-threads','1','-f','rawvideo','-']
 sp.run(cmd,stdout=shader.stdin,check=True)
k=0
for src,first,n in cuts:
 print(k,n,src,flush=True)
 if demo:
  for x in testpts:
   if k<=x<k+n:run(src,first+x-k,1)
 else:run(src,first,n)
 k+=n
shader.stdin.close()
assert shader.wait()==0 and sink.wait()==0
if not demo:
 count=int(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0','silent.mp4']).strip())
 assert count==1770,count
