"""《日蚀线》全画幅重拍。用 Mac 上的 Metal 直接计算整张 16:9 画面。
与 09-日蚀线 同级。在本目录执行 python3 再拍.py 试片 或 python3 再拍.py 出片。
保留原工程。需要有 macOS、Xcode 命令行工具、Python 3、Pillow、FFmpeg 和 ffprobe。
"""
from pathlib import Path
import subprocess as sp,sys,json,tempfile,os,shutil,time,hashlib
here=Path(__file__).resolve().parent
src=here.parent/'09-日蚀线'
if not src.is_dir():src=here.parents[1]/'09-日蚀线'
def fix(p,items):
 q=p.read_text()
 for left,right in items:
  assert q.count(left)==1,left
  q=q.replace(left,right)
 p.write_text(q)
def build(base,optics,ns,compileNow=True):
 for o in src.iterdir():
  if o.suffix in ['.hpp','.mm','.metal','.h'] or o.name in ('titles.py','Makefile'):shutil.copyfile(o,base/o.name)
 ratio=f'{optics:.5f}f'
 fix(base/'Film.hpp',[
 ('u.offsetX=dx;u.offsetY=dy;u.focal=1/fov;',f'const float gate={ratio};u.offsetX=dx*gate;u.offsetY=dy*gate;u.focal=gate/fov;'),
 ('u.title=ramp(49.4,51.6,time)*ramp(55.3,53.8,time);','u.title=ramp(51.12,52.84,time)*ramp(55.57,54.1,time);')
 ])
 fix(base/'Optics.metal',[('float2(1.12,-.46))/float2(1.27,.423)','float2(.97,-.465))/float2(1.18,.393)')])
 if ns>=12:fix(base/'Render.mm',[('shadow=allocTex(2048,2048','shadow=allocTex(4096,4096')])
 if compileNow:sp.run(['make'],cwd=base,check=True)
def voice(path):
 return sp.check_output(['ffmpeg','-nostdin','-v','error','-i',path,'-vn','-c:a','copy','-hash','sha256','-f','hash','-']).decode().strip()
def work(test=True,outfile='重拍.mp4',gate=.785):
 mark=time.time()
 temp=here/'试片';temp.mkdir(exist_ok=True)
 out=here/outfile
 if not test and out.exists():raise FileExistsError(out)
 with tempfile.TemporaryDirectory(dir=temp) as d:
  base=Path(d)
  width,height,ns=(1024,576,8) if test else (3840,2160,28)
  build(base,gate,ns)
  short=[round(t*24) for t in (1.4,4.6,7.9,12.6,14.82,18.25,21.,22.1,23.8,26.3,29.3,31.6,32.3,33.6,35.8,38.6,41.,44.45,46.2,47.3,48.55,49.85,51.,53.73)]
  job=['.build/lens',str(width),str(height),str(ns),'1','0','0',('1' if test else '1344')]+(list(map(str,short)) if test else [])
  cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',str(width)+'x'+str(height),'-r','24','-i','pipe:0','-filter_threads','2']
  if test:
   tempout=temp/('九镜-%03d.jpg'%int(gate*1000))
   cmd+=['-vf','scale=325:-2:flags=lanczos,tile=4x6:padding=2','-frames:v','1','-q:v','2',str(tempout)]
  else:
   tempout=base/'放映画幅.mp4'
   cmd+=['-i',str(src/'preview.mp4'),'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-profile:v','high','-crf','15','-threads','3','-preset','fast','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-c:a','copy','-maxrate','110M','-bufsize','150M','-metadata','title=日蚀线 · 4K 满幅版','-g','48','-movflags','+faststart',str(tempout)]
  with sp.Popen(job,cwd=base,stdout=sp.PIPE) as lens:
   try:sp.run(cmd,stdin=lens.stdout,check=True)
   finally:lens.stdout.close()
   assert lens.wait()==0
  if test:print(tempout.name,time.time()-mark,flush=True);return
  check=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',tempout]))
  v,a=check['streams']
  assert (v['width'],v['height'],v['nb_frames'],v['color_space'],v['r_frame_rate'])==(3840,2160,'1344','bt709','24/1')
  assert voice(tempout)==voice(src/'preview.mp4')
  assert abs(float(a['duration'])-56)<.002
  tempout.rename(out)
  print('原生画幅',width,height,ns,'次采样',out.name,round(time.time()-mark,1),'秒',voice(out),flush=True)
if __name__=='__main__':
 if len(sys.argv)<2 or sys.argv[1] not in ('试片','出片'):raise SystemExit(__doc__)
 work(sys.argv[1]=='试片',sys.argv[2] if len(sys.argv)>2 else '重拍.mp4',float(sys.argv[3]) if len(sys.argv)>3 else .785)
