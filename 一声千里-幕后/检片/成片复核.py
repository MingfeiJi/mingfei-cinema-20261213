"""复核真实编码、混音、时序和两版共同的剪辑点。生产完成后对送片副本再运行。"""
from pathlib import Path
import os,sys,subprocess as sp,csv,json,re,numpy as np,hashlib,shutil
T=Path(__file__).resolve().parent
M=T.parent
P=M.parent/'.本机/收片'
A=M/'声音'
S=P/'待装/一声千里'
FF=['ffmpeg','-nostdin','-hide_banner','-threads','2','-filter_threads','2','-xerror','-nostats']
def sig(p):
 h=hashlib.sha256()
 with p.open('rb') as s:
  for b in iter(lambda:s.read(1048576),b''):h.update(b)
 return h.hexdigest()
def probe(p):
 return json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(p)]))['streams']
def hear(p,N):
 u=sp.check_output(FF+['-loglevel','error','-i',str(p),'-vn','-ar','48000','-ac','2','-f','f32le','-'])
 v=np.frombuffer(u,dtype='<f4').reshape((-1,2))
 assert 0<=len(v)-48000*N<1024,(p.name,len(v))
 return v[:N*48000,:]
def grey(p,N):
 u=sp.check_output(FF+['-loglevel','error','-i',str(p),'-an','-vf','scale=63:112:flags=area,format=gray','-fps_mode','passthrough','-threads','1','-f','rawvideo','-'])
 assert len(u)==63*112*N,(len(u),N,p)
 return np.frombuffer(u,dtype='u1').reshape((N,-1)).astype('f')
def level(p):
 a=sp.run(FF+['-i',str(p),'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,text=True,check=True).stderr.rsplit('Summary:',1)[-1]
 return float(re.search(r'I:\s*([-0-9.]+) LUFS',a)[1]),float(re.search(r'Peak:\s*([-0-9.]+) dBFS',a)[1])
def checkCaptions(p,sec):
 def tc(clip):
  h,m,s,i=map(int,clip.replace(',',':').split(':'))
  return 3600*h+60*m+s+i/1000
 parts=p.read_text().strip().split('\n\n');prior=0.
 for i,v in enumerate(parts):
  num,rg,txt=v.splitlines()
  a,b=map(tc,rg.split(' --> '))
  assert int(num)==i+1 and prior<=a<b<=sec and txt
  prior=b
 return len(parts)
def copy(p,f):
 if f.exists():
  if sig(p)!=sig(f):
   back=P/'测试/明眸/幕后接光前'/f.name
   if f.suffix!='.mp4' or not back.is_file() or f.is_symlink() or sig(back)!=sig(f):raise FileExistsError(str(f))
   temp=back.parent/('收-'+p.name)
   assert not temp.exists()
   sp.run(['cp','-c',p,temp],check=True)
   assert sig(temp)==sig(p) and sig(f)==sig(back)
   temp.replace(f)
  return
 sp.run(['cp','-c',str(p),str(f)],check=True)
def movie(person,source=None):
 name='这一枝不卖' if person else '第三声从哪儿来'
 base=M if source is None else source
 secs=60 if person else 72;N=secs*24
 cap=checkCaptions(base/(name+'.srt'),secs)
 assert cap==(22 if person else 23)
 table=base/((name+'-' if base==M else '')+'剪辑点.csv')
 with table.open(encoding='utf-8-sig')as f:timeline=list(csv.reader(f))[1:]
 assert int(timeline[0][0])==0 and int(timeline[-1][1])==N and all(a[1]==b[0]for a,b in zip(timeline[:-1],timeline[1:]))
 if person:
  full=hear(A/'人物篇/人物混音.wav',60)
  original=hear(A/'人物篇/人物解说.wav',60)
  alone=hear(A/'人物篇/留出演唱.wav',60)
 else:
  full=hear(A/'讲解混音.wav',72)
  original=hear(A/'分轨/01-国语旁白.wav',72)
  alone=hear(A/'分轨/02-花市与船声.wav',72)+hear(A/'分轨/03-联映与回响.wav',72)
 error=float(np.max(abs(full-alone-original)))
 assert error<4e-7
 assert np.max(np.abs(original[int(20.44*48000):int(22.54*48000)]))<.0001
 result={'片名':name,'字幕段数':cap,'回混最大振幅误差':round(error,9),'剪辑点':len(timeline),'输出':[]}
 for alt,ref in [('',full),('-换配音',alone)]:
  filename=base/(name+alt+'.mp4')
  v,a=probe(filename)
  assert (v['codec_name'],v['width'],v['height'],int(v['nb_frames']),v['r_frame_rate'],v['color_space'],v['pix_fmt'])==('h264',1080,1920,N,'24/1','bt709','yuv420p')
  assert (int(a['sample_rate']),a['channels'],a['codec_name'])==(48000,2,'aac')
  assert abs(float(a['duration'])-secs)<.009
  aud=hear(filename,secs)
  corr=min(float(np.corrcoef(x,y)[0,1])for x,y in zip(ref.T,aud.T))
  assert corr>.975,(name,corr)
  l,p=level(filename)
  print(filename.name,'音画与声音',N,l,p,corr,flush=True)
  assert -24.<l<-11.2 and p<-.55
  arr=grey(filename,N)
  delta=np.mean(abs(np.diff(arr,axis=0)),axis=1)
  std=np.std(arr,axis=1);black=np.where(std<2.1)[0]
  assert not [i for i in black if i<N-4],black
  # 复核整片每个画格。两处原版定格为有意的细看时间。
  hold=np.where(delta<.011)[0]
  unexpected=[int(i) for i in hold if i not in range(86,109) and i not in range(138,160) and i<N-6]
  if unexpected:print('检查低动作画格',unexpected[:23],flush=True)
  item={'文件':filename.name,'片长秒':secs,'尺寸':[1080,1920],'画格':N,'帧率':24,'完整解码':True,'字节':filename.stat().st_size,'SHA256':sig(filename),'响度':l,'真峰值':p,'音轨相关系数':round(corr,6),'检查低动作画格':unexpected}
  if alt=='':
   refmovie=arr
   first=grey(M/'眨眼.mp4',96)
   # 字幕以下不参与构图核对
   blink=np.abs(first[:,:63*69]-arr[342:438,:63*69]).mean(axis=1)
   assert max(blink)<2.4
   result['眼部特写对位']=round(float(max(blink)),4)
   if person:
    source90=grey(P/'成片/花过虹桥-竖屏.mp4',2160)
    last=np.abs(arr[766:1368]-source90[1486:2088]).mean(axis=1)
    assert max(last)<2.3,(max(last),np.argmax(last))
   else:
    source39=grey(S/'一声千里-竖屏.mp4',936)
    # 避开声部字幕区域的像素。
    last=np.abs(arr[792:,63*32:63*65]-source39[:,63*32:63*65]).mean(axis=1)
    assert np.median(last)<1.5 and max(last)<4.,(max(last),np.argmax(last))
   result['片尾对位']=[round(float(max(last)),4),round(float(np.median(last)),4)]
  else:
   low=np.abs(arr[:,63*29:63*65]-refmovie[:,63*29:63*65]).mean(axis=1)
   assert np.quantile(low,.97)<1.5 and np.max(low)<4.1
   result['换声画面中央误差']=round(float(np.median(low)),4)
  result['输出'].append(item)
  with (T/(filename.stem+'-逐帧.csv')).open('w',encoding='utf-8-sig',newline='') as w:
   h=csv.writer(w);h.writerow(['帧','缩略亮度标准差','较前帧平均亮度差'])
   h.writerows([[i,round(float(std[i]),4),round(float(delta[i-1]),4) if i else ''] for i in range(N)])
 (T/(name+'-核验.json')).write_text(json.dumps(result,ensure_ascii=False,indent=1))
 if base!=M:
  for piece in result['输出']:copy(base/piece['文件'],M/piece['文件'])
  copy(table,M/(name+'-剪辑点.csv'))
  assert sig(base/(name+'.srt'))==sig(M/(name+'.srt'))
 print('已核',name,cap,result['片尾对位'],flush=True)
if __name__=='__main__':
 person='人物'in sys.argv
 if '--recent'in sys.argv:
  root=max(M.glob('重剪-'+('人物' if person else '幕后')+'-*'),key=lambda p:p.stat().st_mtime)
  movie(person,root)
 else:movie(person)
