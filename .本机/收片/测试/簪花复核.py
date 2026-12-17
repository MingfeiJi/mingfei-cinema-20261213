"""只在解码后读数。对比同一时刻有字幕与干净画面，检查字幕位置、眼口避让、音轨。"""
from pathlib import Path
import hashlib,csv,subprocess as sp,numpy as np,sys
H=Path(__file__).resolve().parent.parent
R=H/'成片'
Q=H/'核验'
def audio(f):
 return sp.check_output(['ffmpeg','-hide_banner','-v','error','-nostdin','-i',str(f),'-vn','-c:a','copy','-f','hash','-hash','sha256','-']).decode().strip().split('=')[-1]
def read(f,sec,w,h):
 cmd=['ffmpeg','-nostdin','-v','error','-ss','%.5f'%sec,'-threads','1','-i',str(f),'-an','-frames:v','1','-filter_threads','1','-f','rawvideo','-pix_fmt','gray','-']
 return np.frombuffer(sp.check_output(cmd),np.uint8).reshape((h,w)).astype('i2')
def test():
 data=[]
 for side,w,h,sx,sy in [('',1920,1080,.793,.828),('-竖屏',1080,1920,.441,.148)]:
  base='花过虹桥'+side
  file=R/(base+'.mp4');dry=R/(base+'-无歌词.mp4')
  if not file.is_file() and '--ready' in sys.argv:continue
  assert file.exists() and dry.exists()
  assert audio(file)==audio(dry)
  assert '只留一枝红的' in file.with_suffix('.srt').read_text()
  if not side:
   prev=H/'测试/簪花排字/花过虹桥.mp4'
   assert audio(prev)==audio(file)
  for n in (749,757,769,781):
   frame=n/24
   d=np.abs(read(file,frame,w,h)-read(dry,frame,w,h))
   y,x=np.where(d>73)
   assert len(y)>185,(base,n,len(y))
   x10,x50,x90=np.quantile(x,[.015,.5,.985])/w
   y10,y50,y90=np.quantile(y,[.015,.5,.985])/h
   assert abs(x50-sx)<.034 and abs(y50-sy)<.035
   if not side:assert x10>.684 and x90<.92
   else:assert y90<.207
   # 旧位置的口鼻区在下方，检查是否留下重复文字
   cx,cy=(.478,.804) if side else (.5,.907)
   band=d[int(h*(cy-.03)):int(h*(cy+.03)),int(w*(cx-.116)):int(w*(cx+.116))]
   high=int(np.sum(band>73))
   assert high<24,(n,high)
   data.append([file.name,n,round(frame,4),len(x),round(x50,4),round(y50,4),high,'一致'])
  print(data[-1],flush=True)
 with (Q/'簪花特写字幕.csv').open('w',encoding='utf-8-sig',newline='') as s:
  z=csv.writer(s);z.writerow(['成片','时间线画格（0起）','秒','亮差超过73的像素数','横向中位位置','纵向中位位置','原口鼻区高差像素','与无歌词版的原声音轨']);z.writerows(data)
if __name__=='__main__':test()
