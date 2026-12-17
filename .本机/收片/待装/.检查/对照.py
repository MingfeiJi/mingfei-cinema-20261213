"""从完整交付 MP4 取相同的四帧，给出版面与海报。"""
from pathlib import Path
import subprocess as sp
base=Path(__file__).resolve().parent.parent
S=base/'一声千里'
cues=[5,268,649,736]
wide=S/'一声千里-4K.mp4'
phone=S/'一声千里-竖屏.mp4'
def sheet():
 d=Path(__file__).resolve().parent
 frames=[]
 for j,f in enumerate((wide,phone)):
  for k in cues:
   p=d/f'镜头对照-{j}-{k}.bmp'
   frames.append(p)
   factor='scale=540:304' if not j else 'scale=540:960'
   sp.run(['ffmpeg','-y','-v','error','-nostdin','-threads','2','-ss',str((k-.021)/24),'-i',f,'-an','-frames:v','1','-filter_threads','1','-vf',factor+':flags=lanczos,setsar=1','-pix_fmt','bgr24',p],check=True)
 cmd=['ffmpeg','-nostdin','-v','error','-y','-filter_complex_threads','1']
 for frame in frames:cmd+=['-i',frame]
 graph=[]
 for j in range(8):
  pad='pad=w=iw+6:h=ih+'+('6' if j<4 else '0')+':x=0:y=0:color=0x151410'
  graph.append(f'[{j}:v]'+pad+f'[x{j}]')
 graph+=['[x0][x1][x2][x3]hstack=inputs=4[row1]','[x4][x5][x6][x7]hstack=inputs=4[row2]','[row1][row2]vstack=inputs=2,crop=iw-6:ih:0:0[out]']
 cmd+=['-filter_complex',';'.join(graph),'-map','[out]','-frames:v','1','-pix_fmt','yuvj444p','-q:v','1',S/'横竖同帧.jpg']
 sp.run(cmd,check=True)
 for path in frames:path.unlink()
 for f,n in [(wide,'封面.jpg'),(phone,'封面-竖屏.jpg')]:
  sp.run(['ffmpeg','-nostdin','-v','error','-y','-threads','2','-ss','37.46','-i',f,'-frames:v','1','-q:v','1',S/n],check=True)
if __name__=='__main__':sheet()
