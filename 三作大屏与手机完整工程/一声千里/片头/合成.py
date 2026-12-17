"""合成《一声千里》的两个独立片头与封面。用法见上一级的验收文件。"""
from pathlib import Path
import subprocess as sp,sys,os,shutil,time,hashlib,json
D=Path(__file__).resolve().parent;tmp=D/'.检查'
tmp.mkdir(exist_ok=True)
p=D.parent.parent/'09-冰环大屏/日蚀线-4K.mp4'
pre=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-filter_threads','1']
def make():
 exe=tmp/'Title'
 if not exe.exists() or (D/'片头.mm').stat().st_mtime>exe.stat().st_mtime:sp.run(['clang++','-O2','-std=c++17','-fobjc-arc','-framework','Metal','-framework','AppKit','-framework','CoreText',D/'片头.mm','-o',exe],check=True)
 return exe
def build(h,v=False,preview=True):
 real=p.is_file()
 L=532 if preview else 1760
 if not preview:assert real
 w=h*16//9
 if v:w,h=h,w
 corner='竖' if v else '横'
 chosen=[0,32,67]
 ex=make()
 file=tmp/(corner+'幅.jpg') if preview else D/('抬眸-'+corner+'屏.mp4')
 if not preview and file.exists():file=tmp/('重剪-'+time.strftime('%H%M%S')+'-'+corner+'.mp4')
 enc=pre+['-framerate','24','-s',str(w)+'x'+str(h),'-f','rawvideo','-pix_fmt','rgba','-i','-']
 if preview:
  enc+=['-vf',('scale=323:574' if v else 'scale=504:284')+',tile=3x1:padding=3','-frames:v','1','-q:v','1',file]
 else:
  enc+=['-i',D/'抬眸.wav','-map','0:v','-map','1:a','-vf','scale=in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-c:v','libx264','-preset','fast','-crf','13','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-g','24','-threads','3','-c:a','aac','-b:a','320k','-movflags','+faststart','-metadata','title=一声千里 · 抬眸','-metadata','artist=鸣飞','-metadata','comment=花过虹桥 · 听见错音 · 日蚀线 / 听见错音选题：可达鸭、鸣飞',file]
 video=sp.Popen(enc,stdin=sp.PIPE)
 app=sp.Popen([ex,str(w),str(h),str(L),D/'片头.metal']+([str(x)for x in chosen] if preview else []),stdin=sp.PIPE,stdout=video.stdin);video.stdin.close()
 filt='scale=1920:1080:in_color_matrix=bt709:out_range=full,format=rgba'
 if not real:filt='crop=1440:810:240:135,'+filt
 movie=p if real else D.parent.parent/'09-日蚀线/preview.mp4'
 seek=1154
 def sample(f):
  a=sp.check_output(pre+['-i',tmp/('%03d.png'%f),'-f','rawvideo','-pix_fmt','rgba','-'])
  if (tmp/('%03d-%d.raw'%(f,int(real)))).exists():b=(tmp/('%03d-%d.raw'%(f,int(real)))).read_bytes()
  else:
   b=sp.check_output(pre+['-ss',str((seek+f)/24.),'-i',movie,'-vf',filt,'-frames:v','1','-pix_fmt','rgba','-f','rawvideo','-']);(tmp/('%03d-%d.raw'%(f,int(real)))).write_bytes(b)
  return a,b
 try:
  if not preview:
   face=sp.Popen(pre+['-framerate','24','-start_number','0','-i',D/'.格/%03d.png','-frames:v','72','-pix_fmt','rgba','-f','rawvideo','-'],stdout=sp.PIPE)
   sky=sp.Popen(pre+['-ss',str(seek/24.),'-i',movie,'-vf',filt,'-frames:v','72','-pix_fmt','rgba','-f','rawvideo','-'],stdout=sp.PIPE)
  for f in (chosen if preview else range(72)):
   a,b=sample(f) if preview else (face.stdout.read(L*L*4),sky.stdout.read(1920*1080*4))
   assert len(a)==L*L*4 and len(b)==1920*1080*4,f
   app.stdin.write(a);app.stdin.write(b)
  if not preview:assert face.wait()==0 and sky.wait()==0
 finally:
  app.stdin.close();finish=app.wait();encoded=video.wait()
 assert finish==0 and encoded==0
 print(file.name,file.stat().st_size,flush=True)
 if not preview:
  if file.parent==D:
   sp.run(pre+['-ss',str(66/24),'-i',file,'-vf','scale=in_color_matrix=bt709:out_color_matrix=bt601:in_range=tv:out_range=full:flags=lanczos+accurate_rnd+full_chroma_int,format=yuvj444p','-frames:v','1','-q:v','1',D/('抬眸-'+corner+'屏.jpg')],check=True)
if __name__=='__main__':
 trial='出片' not in sys.argv
 for v in (False,True):build(540 if trial else 1080,v,trial)
