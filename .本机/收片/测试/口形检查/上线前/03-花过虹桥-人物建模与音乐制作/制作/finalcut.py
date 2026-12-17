"""读取 27 个镜头的真实画格，合成全长 MV、无歌词版及从中选出的段落。
在制作目录运行 bash build_film.sh，然后运行 python3 finalcut.py。
可用 python3 finalcut.py --from-frame 338 --through 456 --name 天亮啦 验证某一段。
"""
import argparse,subprocess as sp,sys,os,json,math,time
from tempfile import TemporaryDirectory
from pathlib import Path
from score import H,cuts,fps
from verses import verses
D=H/'制作'
T=H/'测试'
OUT=H/'成片'
M=H/'配乐'/'花过虹桥-电影混音.wav'
FF=['ffmpeg','-loglevel','error','-hide_banner','-nostdin','-y']
def inspectfilm(path,expected,dim,strict=True):
 info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
 print(path.name,round(path.stat().st_size/1024**2,2),'MB',[(s['codec_name'],s['duration']) for s in info],flush=True)
 assert len(info)==2
 v,a=info
 assert v['codec_name']=='h264' and (v['width'],v['height'])==dim and v['pix_fmt']=='yuv420p'
 assert v['r_frame_rate']=='24/1' and int(v['nb_frames'])==expected
 assert a['channels']==2 and int(a['sample_rate'])==48000
 assert all(abs(float(s['duration'])-expected/fps)<.027 for s in info)
 if strict:sp.run(FF+['-xerror','-threads','3','-i',str(path),'-map','0','-f','null','-'],check=True)
def assemble(args,tmp,dim):
 # 每个镜头的本地帧从 1 开始，整片的第一个画格为 0。
 files=[]
 lens=[None]*2160
 for i,z in cuts.items():
  target=('竖帧/' if args.vertical else '帧/')+z['slug']
  for k in range(z['frames']):
   g=z['start']+k;name='%05d.png'%(k+1)
   lens[g]=H/target/name
 for index,p in enumerate(lens[args.low:args.high]):
  if not p or not p.is_file():raise RuntimeError('未找到画格 '+str(p))
  with p.open('rb') as f:
   u=f.read(24)
  if (int.from_bytes(u[16:20],'big'),int.from_bytes(u[20:24],'big'))!=dim:
   raise ValueError('分辨率异常 '+str(p))
  target=tmp/('%05d.png'%index)
  target.symlink_to(p)
  files.append(p)
 assert len(files)==args.high-args.low
 return tmp/'%05d.png'
def finish(args):
 os.chdir(D); T.mkdir(exist_ok=True);OUT.mkdir(exist_ok=True)
 assert 0<=args.low<args.high<=2160
 if not (T/'lacquer').is_file():sp.run(['bash','build_film.sh'],check=True)
 w,h=dim=((1080,1920) if args.vertical else (1920,1080))
 n=args.high-args.low
 layout=(5 if args.vertical else 0)
 if args.no_title:layout|=2
 name=args.name or ('花过虹桥-竖屏' if args.vertical else '花过虹桥')
 if args.low!=0 or args.high!=2160:
  name=args.name or (name+'-'+str(args.low))
 target=T if args.test else OUT
 with TemporaryDirectory(prefix='临时画格-',dir=T) as tmp:
  tmp=Path(tmp);png=assemble(args,tmp,dim)
  duration=n/fps
  begin=args.low/fps
  decode=FF+['-framerate','24','-start_number','0','-threads','3','-i',str(png),'-vf','format=rgba','-threads','2','-pix_fmt','rgba','-f','rawvideo','pipe:1']
  sound='atrim=start_sample=%d:end_sample=%d,asetpts=PTS-STARTPTS'%(args.low*2000,args.high*2000)
  if args.low:sound+=',afade=t=in:d=.117'.replace('=.','=0.')
  if args.high<2160:sound+=',afade=t=out:st=%.8f:d=0.53'%(max(.0,duration-.54))
  codec=['-c:v','libx264','-threads',str(args.threads),'-pix_fmt','yuv420p','-profile:v','high','-level:v','4.1','-preset',args.speed,'-crf',str(args.crf),'-g','48','-maxrate','42M','-bufsize','54M','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-video_track_timescale','24000']
  # 所有剪点都作为关键帧。便于按镜号无损拆条。
  points=[s['start']-args.low for s in cuts.values() if args.low<=s['start']<args.high]
  if points:codec+=['-force_key_frames',','.join('%.8f'%(v/fps) for v in points)]
  fmt='scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p'
  def encoder(label):
   meta=['-metadata','title='+label,'-metadata','comment=花过虹桥 · 三维动画与原创歌词。人声与伴奏由 ACE-Step 合成。']
   return FF+['-filter_threads','2','-f','rawvideo','-pix_fmt','rgba','-s','%dx%d'%dim,'-framerate','24','-i','pipe:0','-i',str(M),'-map','0:v:0','-map','1:a:0','-vf',fmt,'-af',sound]+codec+['-c:a','aac','-ar','48000','-b:a','288k','-movflags','+faststart']+meta+[str(tmp/(label+'.mp4'))]
  double=not args.single
  items=[name]+([name+'-无歌词'] if double else [])
  if args.dryonly:items=[name+'-无歌词'];double=False
  sinks=[sp.Popen(encoder(k),stdin=sp.PIPE) for k in items]
  fd=[sinks[1].stdin.fileno()] if double else []
  opts=dict(os.environ,START=str(args.low),END=str(args.high),BEGIN=str(args.low),LAYOUT=str(layout),CLEAN=str(int(args.dryonly)),DRYFD=str(fd[0] if fd else 0))
  dec=sp.Popen(decode,stdout=sp.PIPE)
  try:
   comp=sp.Popen([str(T/'lacquer')],stdin=dec.stdout,stdout=sinks[0].stdin,pass_fds=tuple(fd),env=opts)
   dec.stdout.close()
   for f in sinks:f.stdin.close()
   results=[p.wait() for p in [comp,dec]+sinks]
   if any(results):raise RuntimeError(str(results))
  finally:
   for sub in [dec]+sinks:
    if sub.poll() is None:sub.terminate();sub.wait()
  for k in items:inspectfilm(tmp/(k+'.mp4'),n,dim)
  for k in items:
   (tmp/(k+'.mp4')).replace(target/(k+'.mp4'))
  verses(target/(name+'.srt'),begin,args.high/fps)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--from-frame',type=int,dest='low',default=0)
 p.add_argument('--through',type=int,dest='high',default=2160,help='终点，不含这个画格')
 p.add_argument('--name');p.add_argument('--crf',type=float,default=15.)
 p.add_argument('--speed',default='medium')
 p.add_argument('--threads',type=int,default=4)
 for a in ('single','dryonly','test','vertical','no-title'):p.add_argument('--'+a,action='store_true')
 finish(p.parse_args())
