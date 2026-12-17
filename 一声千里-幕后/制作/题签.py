"""给三秒动态封面排字。直接运行 python3 制作/题签.py 人物、联映、眼神 或 灯市，成品另存在重排目录。
在终端设置 TITLE='自己的片名' BYS='自己写的副题' 可换字。底片自带，无需重拍。
若要从 Blender 镜头开始，先运行「花雨.py」，再给本程序加「新底片」。"""
from pathlib import Path
from datetime import datetime
import sys,os,subprocess as sp,json,hashlib,numpy as np,csv,re
D=Path(__file__).resolve().parent;M=D.parent;T=M/'检片';T.mkdir(exist_ok=True)
B=M/'封面';B.mkdir(exist_ok=True);F=B/'底片';F.mkdir(exist_ok=True)
ff=['ffmpeg','-nostdin','-xerror','-loglevel','error','-threads','2','-filter_threads','2','-y']
to='scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1'
color='-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart'.split()
out='-threads 3 -c:v libx264 -profile:v high -level 4.1 -preset medium -g 24 -maxrate 48M -bufsize 63M'.split()
def uid(p):
 h=hashlib.sha256()
 with p.open('rb') as fo:
  for b in iter(lambda:fo.read(65536),b''):h.update(b)
 return h.hexdigest()
def streams(src):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',src]))['streams']
def check(src,sound):
 v,*a=streams(src)
 assert len(a)==int(sound) and int(v['nb_frames'])==72 and v['width']==1080 and v['height']==1920 and v['r_frame_rate']=='24/1' and v['color_space']=='bt709'
 if sound:assert int(a[0]['sample_rate'])==48000 and abs(float(a[0]['duration'])-3.)<.001
 sp.run(ff+['-i',src,'-f','null','-'],check=True)
def base():
 src=T/'入夜'
 assert all((src/('%04d.png'%i)).is_file()for i in range(73,145))
 file=T/'花雨合底.mp4';dest=F/'花雨.mp4'
 sp.run(ff+['-framerate','24','-start_number','73','-i',src/'%04d.png','-vf',to,'-frames:v','72']+out+['-crf','9']+color+[file],check=True)
 check(file,False)
 if dest.is_file():
  if uid(dest)!=uid(file):raise RuntimeError('保留原底片。新片存为检片/花雨合底.mp4，改名存副本后再试。')
 else:file.replace(dest)
def new_bases(kind):
 if kind=='眼神':
  src=T/'瞳里/底片';start=83;slug='瞳里';fmt='%04d.png'
 else:
  root=Path(os.getenv('VERTICAL_RAW',str(M.parent/'04-花过虹桥-27个双机位场景/竖帧')))
  src=root/'22-汴京月';start=34;slug='月照虹桥';fmt='%05d.png'
  sound=M/'一眼汴京'/'倒影与过门.wav';audio=F/(slug+'.wav')
  premix=T/(slug+'试听.wav')
  sp.run(ff+['-ss','11.98','-i',sound,'-af','atrim=duration=3,afade=t=in:d=0.12,afade=t=out:st=2.45:d=0.55,volume=2.9dB','-ar','48000','-ac','2','-c:a','pcm_s24le',premix],check=True)
  if audio.exists():assert uid(audio)==uid(premix)
  else:premix.replace(audio)
 for i in range(start,start+72):assert (src/(fmt%i)).is_file(),str(src/(fmt%i))
 file=T/(slug+'合底.mp4');dest=F/(slug+'.mp4')
 sp.run(ff+['-framerate','24','-start_number',str(start),'-i',src/fmt,'-vf',to,'-frames:v','72']+out+['-crf','9']+color+[file],check=True)
 check(file,False)
 if dest.is_file():
  if uid(dest)!=uid(file):raise RuntimeError('保留原底片。新片存为检片/'+file.name)
 else:file.replace(dest)
def build():
 exe=T/'题签'
 if not exe.exists() or exe.stat().st_mtime<(D/'题签.mm').stat().st_mtime:
  sp.run(['clang++','-std=c++17','-O2','-fobjc-arc','-framework','Metal','-framework','AppKit','-framework','CoreText',D/'题签.mm','-o',exe],check=True)
 return exe
def snap(path,idx,out,rect=False):
 vf=('crop=1080:1440:0:240,'if rect else '')+'scale=in_color_matrix=bt709:out_color_matrix=bt601:in_range=tv:out_range=full:flags=lanczos+accurate_rnd+full_chroma_int,format=yuvj444p'
 sp.run(ff+['-ss','%.8f'%(idx/24.),'-i',path,'-vf',vf,'-frames:v','1','-q:v','1',out],check=True)
 v=streams(out)[0];assert v['width']==1080 and v['height']==(1440 if rect else 1920)
def checkFilm(tgt,original,mix):
 def read(p):
  x=sp.check_output(ff+['-i',p,'-an','-vf','scale=72:128:flags=area,format=gray','-pix_fmt','gray','-threads','1','-f','rawvideo','pipe:1'])
  return np.frombuffer(x,np.uint8).reshape((72,128,72)).astype('f')
 src=read(original);a=read(tgt)
 diff=abs(a[:,:68]-src[:,:68]).mean(axis=(1,2))
 # 时间线与底片的上半画幅亮度对齐。边缘有设计的压暗。
 motion=abs(np.diff(a,axis=0)).mean(axis=(1,2))
 assert min(motion)>.095 and max(diff)<14.3,(min(motion),max(diff))
 def audio(f):
  z=sp.check_output(ff+['-i',f,'-vn','-ac','2','-ar','48000','-f','f32le','pipe:1'])
  return np.frombuffer(z,'<f4')[:288000]
 r=float(np.corrcoef(audio(tgt),audio(mix))[0,1])
 assert r>.985,r
 levels=sp.run(['ffmpeg','-nostdin','-hide_banner','-i',tgt,'-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,text=True,check=True).stderr.split('Summary:')[-1]
 l=float(re.search(r'I:\s*([-0-9.]+) LUFS',levels)[1]);p=float(re.search(r'Peak:\s*([-0-9.]+) dBFS',levels)[1])
 assert -19.5<l<-11.5 and p<-.81,(l,p)
 return dict(响度LUFS=l,真峰值dBTP=p,音画时长=3.,画格=72,音轨相关系数=round(r,6),最小画幅变化=round(float(min(motion)),4),上部对照最大灰度差=round(float(max(diff)),4),文件校验=uid(tgt))
def produce(story):
 kind=next((x for x in sys.argv[1:]if x in ('人物','联映','眼神','灯市')),'联映')
 if kind in ('眼神','灯市'):
  story=True
  nm,material,small=('眼里有灯','瞳里','花过虹桥　 · 　同帧对照') if kind=='眼神' else ('一眼汴京','月照虹桥','花过虹桥　 · 　灯市篇')
  if '新底片' in sys.argv:new_bases(kind)
  os.environ.setdefault('TITLE',nm);os.environ.setdefault('BYS',small)
 else:
  if story and '新底片'in sys.argv:base()
  nm='这一枝不卖'if story else '第三声从哪儿来'
 dest=B if '收片'in sys.argv else M/('重排-'+nm+'-'+datetime.now().strftime('%m%d-%H%M%S'))
 dest.mkdir(exist_ok=True)
 file=dest/(nm+'-动态封面.mp4')
 raw=F/('花雨.mp4' if story else '仰望.mp4')
 snd=F/('花雨.wav' if story else '星河.wav')
 if kind in ('眼神','灯市'):raw=F/(material+'.mp4');snd=F/(material+'.wav')
 check(raw,False)
 assert snd.is_file()
 temp=T/(nm+'-题字.mp4')
 if not file.exists():
  executable=build()
  writer=sp.Popen(ff+['-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-framerate','24','-i','pipe:0','-i',snd,
   '-map','0:v','-map','1:a','-vf',to]+out+['-crf','12','-c:a','aac','-ar','48000','-b:a','288k','-metadata','title='+os.getenv('TITLE',nm)+' · 动态封面']+color+[temp],stdin=sp.PIPE)
  title=sp.Popen([executable,D/'题签.metal','1' if story else '0'],stdin=sp.PIPE,stdout=writer.stdin);writer.stdin.close()
  reader=sp.Popen(ff+['-i',raw,'-an','-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=full:flags=lanczos+accurate_rnd+full_chroma_int,format=rgba','-frames:v','72','-threads','2','-pix_fmt','rgba','-f','rawvideo','pipe:1'],stdout=title.stdin)
  title.stdin.close()
  try:
   for a in (reader,title,writer):assert a.wait()==0
  finally:
   for a in (reader,title,writer):
    if a.poll() is None:a.terminate();a.wait()
  check(temp,True);temp.replace(file)
 data=checkFilm(file,raw,snd)
 pick=45 if story else 65
 data['静帧']=pick
 for flag,shape in [(False,'竖版'),(True,'三比四')]:
  card=dest/(nm+'-'+shape+'.jpg')
  snap(file,pick,card,flag);data[shape]=uid(card)
 (T/(nm+'-封面.json')).write_text(json.dumps(data,ensure_ascii=False,indent=1))
 sp.run(ff+['-i',file,'-vf',"select='eq(n,0)+eq(n,23)+eq(n,45)+eq(n,65)',scale=266:-2,tile=4x1",'-frames:v','1','-q:v','1',T/(nm+'-封面小样.jpg')],check=True)
 print(nm,file.stat().st_size,data['响度LUFS'],data['真峰值dBTP'],data['音轨相关系数'],flush=True)
if __name__=='__main__':produce('人物' in sys.argv)
