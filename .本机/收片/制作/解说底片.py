"""给二次创作的 15 秒底片。两条片与先导片同剪点，画面不叠文字、声音不含演唱。
素材齐全时可重做。把 02 和 03 并排解压，在 02 内运行 python3 制作/解说底片.py 竖屏
也可运行 python3 制作/解说底片.py 横屏。优先用原始渲染；在解压包中自动取 02 内的镜头。
实际剪辑时已有两个配好声的 MP4，同名拟音 WAV 用于单独调整声场，勿叠放两遍。
"""
import sys,os,subprocess as sp,csv,json,shutil
from pathlib import Path
from tempfile import TemporaryDirectory
root=Path(__file__).resolve().parent.parent
studio=root if (root/'制作'/'interlude.py').is_file() else root.with_name('03-花过虹桥-人物建模与音乐制作')
sys.path.insert(0,str(studio/'制作'))
from interlude import new,ring,f,env,np,write,wav,S,F
from teaser import plan,outline
from score import cuts
from finalcut import inspectfilm,FF
from scipy import signal,ndimage
tracks=root/'配乐'
cache=root/'测试';cache.mkdir(exist_ok=True)
folder=root/'剪辑'/'配解说'
folder.mkdir(parents=True,exist_ok=True)
audio=tracks/'十五秒-桥下拟音.wav'
def score():
 n=15*S
 t=new(n)
 # 近处船板的两声敲击和木质短回声。留出中频给说话声。
 for beat,p in [(1/24,-.361),(22/24,.34)]:
  f.wood(beat,.23,p,.881,1.52)
  f.wood(beat+.061,.041,-p,.82,.83)
  f.wet(beat+.014,.194,.056,-p,16)
  f.drum(beat,52.731,.159 if p<0 else .163,-p*.26,1.23)
 f.movement(.681,.851,.093,.72)
 f.movement(1.374,1.789,.141,-.91,2)
 f.wet(1.87,1.64,.059,.29,41)
 f.movement(2.84,.864,.083,.72,1)
 f.movement(3.76,.737,.051,-.625,3)
 f.wet(4.974,.347,.087,.088,21)
 f.drop(4.996,698.,.137,.16,.292)
 f.drop(5.091,1048.,.114,-.25,.327)
 f.movement(5.731,.921,.089,-.684,4)
 f.porcelain(5.868,.047,-.318,1391.)
 f.drum(6.5,46.89,.117,.0,1.14)
 f.movement(6.456,2.771,.071,.72,3)
 f.movement(9.394,.84,.044,-.215,1)
 f.movement(10.48,1.067,.058,.627,2)
 f.ink(12.785,.831,-.27,.047)
 f.movement(12.796,1.321,.045,-.932,1)
 f.drum(12.791,48.994,.151,.118,1.071)
 for k,(hz,ts,v) in enumerate([(293.66,5.229,.038),(440.,5.657,.032),(220.,6.514,.082),(587.33,6.597,.049),(880.,7.111,.046),(733.16,7.631,.016),(146.83,12.882,.116),(293.66,12.951,.14),(440.,13.322,.076),(587.33,13.522,.061),(880.,13.694,.034)]):
  ring(ts,1.92,hz,v,.28*(-1)**k)
 f.bounce(f.buf,2.39,.334)
 # 只用沿河环境及乐器拟音，不打开歌声轨。
 x=wav('花过虹桥-环境与动作.wav')
 gate=env(t,5.128,5.86)
 bed=x[1189*2000:1189*2000+n]*(1.-gate)[:,None]+x[1464*2000:1464*2000+n]*gate[:,None]
 duck=np.minimum(np.minimum(env(t,1.45,1.02)+env(t,4.68,4.924),1.),np.minimum(env(t,6.984,6.6)+env(t,12.37,12.741),1.))
 y=(f.buf+.79*bed)*((.641+.359*duck)*env(t,0,.031)*env(t,14.99,14.117))[:,None]
 y*=1.55
 m=np.max(np.abs(y),axis=1)
 width=round(.009*S)
 near=ndimage.maximum_filter1d(m,size=width*3)
 ker=np.hanning(2*width+1).astype('f')
 g=np.minimum(1.,.541/np.maximum(near,1.e-9))
 y*=1.-signal.oaconvolve(1.-g,ker/ker.sum(),mode='same')[:,None]
 write(y,audio)
def cards():
 with (folder/'十五秒-剪点.csv').open('w',encoding='utf-8-sig',newline='') as h:
  c=csv.writer(h)
  c.writerow(['画格从零起，结束帧不含','方向共用镜号','短片首帧','短片结束','在独立镜头中的首帧','在独立镜头中的结束帧','在正片的首帧','在正片的结束帧'])
  for z,(a,i,j) in enumerate(outline):
   b=outline[z+1][0] if z+1<len(outline) else 360
   start=cuts[i]['start']+j-1
   c.writerow([z+1,cuts[i]['slug'],a,b,j-1,j-1+b-a,start,start+b-a])
def paint(vertical,p,w,h):
 # 颜色和光学效果用原版 Metal 调色。停用标题和所有歌词。
 if not (studio/'测试'/'lacquer').is_file():sp.run(['bash','build_film.sh'],cwd=studio/'制作',check=True)
 ids=[]
 for j,(i,m,n) in enumerate(plan()):
  img=root/('竖帧' if vertical else '帧')/cuts[i]['slug']/('%05d.png'%m)
  with img.open('rb') as fi:head=fi.read(24)
  assert (int.from_bytes(head[16:20],'big'),int.from_bytes(head[20:24],'big'))==(w,h)
  (p/('%05d.png'%j)).symlink_to(img)
  ids.append(n)
 (p/'source').write_text(' '.join(map(str,ids)))
 # 保留剪点 33 和 156 的闪光。末镜只留夜景，定格标题的着墨进度不再推进。
 (p/'timing').write_text(' '.join(str(min(n,300)) for n in range(360)))
 opt=dict(os.environ,FRAMES_TABLE=str(p/'source'),SHORT_TABLE=str(p/'timing'),LAYOUT='11' if vertical else '10',CLEAN='1',STILLS='1')
 dec=sp.Popen(FF+['-threads','2','-filter_threads','1','-framerate','24','-start_number','0','-i',str(p/'%05d.png'),'-threads','2','-pix_fmt','rgba','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
 comp=sp.Popen([str(studio/'测试'/'lacquer')],cwd=studio/'制作',env=opt,stdin=dec.stdout,stdout=sp.PIPE);dec.stdout.close()
 return [dec,comp],'rgba'
def replay(side,p,w,h):
 # 解压后无需补拍或安装 Blender，可直接从成片镜头恢复剪点。这个分支保留正片本来的过渡。
 with (p/'raw').open('wb') as stream:
  for z,(a,i,k) in enumerate(outline):
   b=outline[z+1][0] if z+1<len(outline) else 360
   src=root/'剪辑'/(side+'镜头')/(cuts[i]['slug']+'.mp4')
   assert src.is_file(),src
   sp.run(FF+['-threads','2','-i',str(src),'-vf','trim=start_frame=%d:end_frame=%d'%(k-1,k-1+b-a),'-threads','2','-pix_fmt','yuv420p','-f','rawvideo','pipe:1'],stdout=stream,check=True)
 assert (p/'raw').stat().st_size==360*w*h*3//2
 return [sp.Popen(['cat',str(p/'raw')],stdout=sp.PIPE)],'yuv420p'
def film(side):
 v=side=='竖屏'
 w,h=(1080,1920) if v else (1920,1080)
 work=all((root/('竖帧' if v else '帧')/cuts[i]['slug']/('%05d.png'%m)).is_file() for i,m,_ in plan())
 target=folder/('十五秒-'+side+'-配解说.mp4')
 with TemporaryDirectory(dir=cache,prefix='旁白-') as z:
  p=Path(z)
  stages,pix=paint(v,p,w,h) if work else replay(side,p,w,h)
  encode=FF+['-filter_threads','2','-f','rawvideo','-pix_fmt',pix,'-s',str(w)+'x'+str(h),'-framerate','24','-i','pipe:0','-i',str(audio),'-map','0:v:0','-map','1:a:0']
  if pix=='rgba':encode+=['-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p']
  encode+=['-c:v','libx264','-threads','4','-preset','slow','-crf','14','-maxrate','38M','-bufsize','50M','-g','48','-profile:v','high','-level:v','4.1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','aac','-b:a','288k','-ar','48000','-movflags','+faststart','-metadata','title=花过虹桥 · 十五秒解说底片','-metadata','comment=Blender 角色与场景动画。带拟音，无演唱，无片名与字幕。',str(p/'mix.mp4')]
  enc=sp.Popen(encode,stdin=stages[-1].stdout);stages[-1].stdout.close();stages.append(enc)
  try:
   codes=[s.wait() for s in stages[::-1]]
   if any(codes):raise RuntimeError(str(codes))
  finally:
   for s in stages:
    if s.poll() is None:s.terminate();s.wait()
  inspectfilm(p/'mix.mp4',360,(w,h))
  (p/'mix.mp4').replace(target)
 print(target,flush=True)
if __name__=='__main__':
 if '声场' in sys.argv or not audio.is_file():score()
 cards()
 for dim in ('横屏','竖屏'):
  if dim in sys.argv:film(dim)

