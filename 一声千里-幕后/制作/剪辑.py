"""《第三声从哪儿来》72 秒竖屏讲解。保留原生竖镜位。首版与重制的同机位片段采用一条轨迹。
默认导出到未用过的「重剪」目录。只看排版可用 python3 制作/剪辑.py 看样。
"""
from pathlib import Path
import subprocess as sp,numpy as np,os,sys,shutil,csv,datetime,json,time,contextlib
from 混音 import raw,save,rate,n,final
M=Path(__file__).resolve().parent.parent;os.chdir(M)
D=M/'制作';T=M/'检片';T.mkdir(exist_ok=True)
A=M/'声音'
def stage(k):
 return Path(os.environ.get('K'+str(k),M.parent/['三作大屏与手机完整工程','01-花过虹桥-放映室与汴河漫游','02-花过虹桥-剪辑工程与四条分轨','03-花过虹桥-人物建模与音乐制作'][k]))
before=stage(3)/'对照/首版街道.mp4'
after=stage(3)/'汴河一日/原机位-花摊.mp4'
act=stage(2)/'成片/花过虹桥-竖屏-无歌词.mp4'
plate=stage(3)/'设定/01-花娘-头部三视图.png'
gold=stage(3)/'成片/花娘-金线开妆.mp4'
show=stage(0)/'一声千里/一声千里-竖屏.mp4'
ff=['ffmpeg','-nostdin','-v','error','-xerror','-filter_threads','2','-filter_complex_threads','2']
correct='scale=1080:1920:flags=lanczos+full_chroma_int+accurate_rnd:in_color_matrix=bt709:in_range=tv:out_range=full,format=rgba,setsar=1'
to709='scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p'
meta='-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart'.split()
parts=[
 (0,44,act,1760,'先看双眼'),
 (44,108,before,0,'首版走近花摊'),
 (108,160,after,11,'同轨迹分屏'),
 (160,274,M/'取形.mp4',0,'白瓷转台与三视图'),
 (274,342,gold,0,'续接素胎'),
 (342,438,M/'眨眼.mp4',0,'眼睑与金线'),
 (438,654,act,960,'船舷敲两下'),
 (654,729,act,1345,'回头看'),
 (729,792,act,1420,'第三声从哪儿来'),
 (792,1728,show,0,'一声千里')]
person='人物' in sys.argv
runtime=60 if person else 72
targets=[0,20,43,44,65,75,82,93,104,108,124,146,159,160,177,201,209,219,229,238,246,255,265,273,274,312,341,342,360,389,411,437,453,500,533,560,601,672,721,730,751,790,792,973,1129,1187,1230,1332,1413,1441,1567,1696,1727]
if person:
 parts=parts[:7]+[(654,766,act,1374,'唯独这一枝'),(766,1440,stage(1)/'成片/花过虹桥-竖屏.mp4',1486,'送你啦')]
 targets=[v for v in targets if v<654]+[679,712,737,764,766,782,842,931,1006,1049,1106,1170,1223,1280,1333,1360,1379,1395,1410,1438]
def info(folder):
 with (folder/'剪辑点.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['时间线首帧','时间线末帧不含','秒','文件','源首帧','用途'])
  for a,b,src,p,actn in parts:w.writerow([a,b,round(a/24.,4),src.name,p,actn])
def cook():
 binary=T/'上字'
 if not binary.exists() or binary.stat().st_mtime<(D/'镜内字.mm').stat().st_mtime:
  sp.run(['clang++','-std=c++17','-O3','-fobjc-arc','-framework','AppKit','-framework','CoreText','-framework','ImageIO',str(D/'镜内字.mm'),'-o',str(binary)],check=True)
 if not (T/'话字.tsv').is_file() or not (A/'讲解混音.wav').is_file():final()
 if person:
  import 人物混音
  人物混音.main()
 a=raw(A/'分轨/02-花市与船声.wav')+raw(A/'分轨/03-联映与回响.wav')
 save(T/'换配音.wav',a)
 points=np.array(json.loads((D/'取形坐标.json').read_text()))
 assert points.shape==(114,3,2)
 np.savetxt(T/'定位.tsv',points.reshape(-1,2),fmt='%.4f')
 z=raw(A/'原声/船上两声.wav')[n(20.-17.35):n(22.5-17.35)]
 power=[np.mean(k**2)**.36 for k in np.array_split(z,225)]
 peak=max(power);np.savetxt(T/'波形.tsv',np.maximum(.001,np.array(power)/peak),fmt='%.6f')
def encodeclay():
 target=M/'取形.mp4'
 if target.exists():return
 if not all((M/'取形'/('%04d.png'%f)).exists() for f in range(1,115)):raise RuntimeError('请先运行 Blender 拍摄 114 帧素胎。')
 tmp=T/'素胎待验.mp4'
 sp.run(ff+['-y','-framerate','24','-start_number','1','-threads','2','-i','取形/%04d.png','-vf',to709]+
  '-frames:v 114 -c:v libx264 -preset medium -crf 12 -threads 4 -g 24 -maxrate 47M -bufsize 56M -profile:v high -level:v 4.1'.split()+meta+[str(tmp)],check=True)
 test(tmp,114,False);tmp.replace(target)
def test(file,nf,audio=True):
 tracks=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(file)]))['streams']
 v=tracks[0]
 assert (v['width'],v['height'],v['r_frame_rate'],v['color_space'])==(1080,1920,'24/1','bt709')
 assert int(v['nb_frames'])==nf and v['codec_name']=='h264'
 if audio:
  a=tracks[1];assert a['codec_name']=='aac' and a['sample_rate']=='48000' and a['channels']==2 and abs(float(a['duration'])-nf/24.)<.006
 with file.open('rb') as s:
  h=s.read(2**20);assert 0<h.index(b'moov')<h.index(b'mdat')
 sp.run(ff+['-threads','2','-i',str(file),'-f','null','-'],check=True)
def media(p,start=0):
 return ['-threads','2','-ss','%.8f'%(start/24),'-i',str(p)]
def mono(start,p,offset,length):
 if start==44:
  # 前景花娘从右上向左下走，追随这一位，避免切到另一位同衣色的行人。
  t='(n-11)'
  x=f"max(0,433-8.5813*{t}+.189613*{t}*{t}-.0109425*{t}*{t}*{t})"
  return media(p)+['-vf',f"trim=end_frame=44,settb=AVTB,setpts=N/(24*TB),fps=24,crop=432:768:'{x}':312,"+correct+',tpad=stop_mode=clone:stop=20']
 if start==108:
  # 机位、取样时刻和放大率完全相同。第 44 格留给观众停眼。
  x='460-8.5813*n+.189613*n*n-.0109425*n*n*n'
  y='517+3.1724*n-.149421*n*n+.006149*n*n*n'
  filt=f"trim=start_frame=11:end_frame=44,settb=AVTB,setpts=N/(24*TB),fps=24,format=rgba,crop=378:336:'{x}':'{y}',scale=1080:960:flags=lanczos+accurate_rnd:out_range=full,setsar=1,tpad=stop_mode=clone:stop=19"
  graph=f'[0:v]{filt}[a];[1:v]{filt}[b];[a][b]vstack=inputs=2:shortest=1[out]'
  return media(before)+media(after)+['-filter_complex',graph,'-map','[out]']
 return media(p,offset)+['-vf',correct]
def runpipe(cmd,enc):
 p=sp.Popen(cmd,stdout=enc.stdin)
 code=p.wait()
 assert not code,(code,cmd[9:13])
def decode(enc,spec,sel,quick=False):
 a,b,p,off,nm=spec
 if a==160 and not p.exists() and quick:
  bank=sorted((T/'取形').glob('[0-9]*.png'))
  assert bank
  for ix in sel:
   num=ix-a+1
   plate=M/'取形'/('%04d.png'%num)
   if not plate.exists():plate=min(bank,key=lambda z:abs(num-int(z.stem)))
   runpipe(ff+['-i',str(plate),'-vf','scale=1080:1920:flags=lanczos,format=rgba','-frames:v','1','-pix_fmt','rgba','-f','rawvideo','-threads','1','-'],enc)
  return
 args=mono(a,p,off,b-a)
 if quick:
  dec='select='+"'"+'+'.join('eq(n,'+str(i-a)+')' for i in sel)+"'"
  if '-vf' in args:args[-1]+=','+dec
  else:
   ix=args.index('-filter_complex')+1
   args[ix]=args[ix].replace('[out]',','+dec+'[out]')
 reel=ff+args+['-an','-fps_mode','passthrough','-frames:v',str(len(sel)),'-pix_fmt','rgba','-threads','2','-f','rawvideo','-']
 runpipe(reel,enc)
def recode(file,audio,title):
 cmd=ff+['-y','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-framerate','24','-i','pipe:0','-i',str(audio),'-map','0:v','-map','1:a','-vf',to709]
 cmd+='-c:v libx264 -threads 3 -preset medium -crf 14 -maxrate 43M -bufsize 57M -g 48 -profile:v high -level:v 4.1 -c:a aac -ar 48000 -b:a 288k'.split()
 return sp.Popen(cmd+meta+['-metadata','title='+title,'-metadata','comment=原创三维角色、场景与配乐。演唱与解说均含合成声音。','-t',str(runtime),str(file)],stdin=sp.PIPE)
def run(quick):
 marks=list(map(int,os.getenv('FRAMES','').split(','))) if os.getenv('FRAMES') else targets
 marks=sorted(set(marks))
 home=T/('人物排字' if person else '排字') if quick else M/('重剪-'+('人物-' if person else '幕后-')+datetime.datetime.now().strftime('%m%d-%H%M%S'))
 home.mkdir(parents=True,exist_ok=quick)
 if not quick:encodeclay()
 cook()
 call=[str(T/'上字')];conf=dict(os.environ,DESIGN=str(plate));fds=()
 tasks=[]
 started=time.monotonic()
 movie='这一枝不卖' if person else '第三声从哪儿来'
 names=[movie,movie+'-换配音']
 tracks=[A/'人物篇/人物混音.wav',A/'人物篇/留出演唱.wav'] if person else [A/'讲解混音.wav',T/'换配音.wav']
 if person:conf.update(PERSON='1',EMBLEM=str(stage(3)/'设定/08-片名字标.png'))
 if quick:
  conf['PROOF']=home.name
  call.extend(map(str,marks))
 else:
  for name,audio in zip(names,tracks):tasks.append(recode(home/(name+'.mp4'),audio,name))
  fd=tasks[1].stdin.fileno();fds=(fd,);conf['CLEAN']=str(fd)
 compositor=sp.Popen(call,stdin=sp.PIPE,pass_fds=fds,env=conf,stdout=None if quick else tasks[0].stdin)
 for enc in tasks:enc.stdin.close()
 try:
  for part in parts:
   a,b,p,frame,nm=part
   sel=[k for k in marks if a<=k<b] if quick else range(a,b)
   if not sel:continue
   print('镜段',nm,a,b,len(sel),flush=True)
   decode(compositor,part,sel,quick)
  compositor.stdin.close()
  assert compositor.wait()==0
  for enc in tasks:assert enc.wait()==0
 finally:
  for cp in [compositor]+tasks:
   if cp.poll() is None:cp.terminate();cp.wait()
 if quick:
  for f in marks:assert (home/('%04d.jpg'%f)).is_file()
 else:
  for name in names:test(home/(name+'.mp4'),runtime*24)
  info(home)
  shutil.copy2(M/(movie+'.srt'),home/(movie+'.srt'))
 print('已导出',home,'耗时',round(time.monotonic()-started,1),'秒',flush=True)
if __name__=='__main__':run('看样' in sys.argv)
