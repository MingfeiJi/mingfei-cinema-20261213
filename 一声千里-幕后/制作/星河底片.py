"""从《一声千里》三作工程的原始透明画格重做无人名与题字的星河底片。
只用于重拍星河。封面/底片里已有可直接换字的版本。
需要同级的「三作大屏与手机完整工程」及其片头 .格 画面。"""
from pathlib import Path
import os,subprocess as sp,sys,shutil,hashlib
M=Path(__file__).resolve().parents[1]
T=M/'检片/星环题签';T.mkdir(parents=True,exist_ok=True)
D=M/'封面/底片';D.mkdir(parents=True,exist_ok=True)
S=Path(os.getenv('K0',M.parent/'三作大屏与手机完整工程'))
A=S/'一声千里/片头'
V=S/'09-冰环大屏/日蚀线-4K.mp4'
FF=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-filter_threads','2']
def main():
 frames=Path(os.environ.get('ORB_FRAMES',A/'.格'))
 if not all((frames/('%03d.png'%i)).exists() for i in range(72)):
  raise RuntimeError('请先按三作工程说明，用 Blender 运行片头/抬眸.py 拍摄。')
 copy=D/'星河.wav'
 if not copy.exists():shutil.copy2(A/'抬眸.wav',copy)
 lines=(A/'片头.mm').read_text().splitlines()
 lines=[l for l in lines if not l.strip().startswith('row(@"')]
 (T/'星空.mm').write_text('\n'.join(lines)+'\n')
 shade=(A/'片头.metal').read_text()
 shade='\n'.join([l for l in shade.splitlines()if 'col=add(col,seal('not in l])
 # 调整人物与星球在手机封面里的位置，给三比四版留出月轮和头顶。
 shade=shade.replace('float2(.783,.224)','float2(.739,.286)').replace('v?.636:.812','v?.571:.812')
 shade=shade.replace('float2(-.23,.109)','float2(-.195,.174)').replace('v?1.115:1.302','v?1.068:1.302')
 shader=T/'星空.metal';shader.write_text(shade)
 exe=T/'绘星'
 sp.run(['clang++','-std=c++17','-O2','-fobjc-arc','-framework','Metal','-framework','AppKit','-framework','CoreText',T/'星空.mm','-o',exe],check=True)
 target=T/'仰望.mp4'
 enc=sp.Popen(FF+['-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-framerate','24','-i','pipe:0','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1']+
  '-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 10 -threads 3 -g 24 -preset fast -movflags +faststart'.split()+[str(target)],stdin=sp.PIPE)
 compositor=sp.Popen([exe,'1080','1920','1760',shader],stdin=sp.PIPE,stdout=enc.stdin);enc.stdin.close()
 actor=sp.Popen(FF+['-framerate','24','-start_number','0','-i',frames/'%03d.png','-frames:v','72','-f','rawvideo','-threads','2','-pix_fmt','rgba','-'],stdout=sp.PIPE)
 planet=sp.Popen(FF+['-ss','%.9f'%(1154/24.),'-i',V,'-an','-vf','scale=1920:1080:in_color_matrix=bt709:out_range=full,format=rgba','-frames:v','72','-pix_fmt','rgba','-f','rawvideo','-threads','2','-'],stdout=sp.PIPE)
 try:
  for i in range(72):
   face=actor.stdout.read(1760**2*4);sky=planet.stdout.read(1920*1080*4)
   assert len(face)==1760**2*4 and len(sky)==1920*1080*4
   compositor.stdin.write(face);compositor.stdin.write(sky)
   if i%24==23:print('星河',i+1,flush=True)
  compositor.stdin.close()
  for p in (planet,actor,compositor,enc):assert p.wait()==0
 finally:
  for p in (actor,planet,compositor,enc):
   if p.poll() is None:p.terminate();p.wait()
 sp.run(FF+['-xerror','-i',target,'-f','null','-'],check=True)
 out=D/'仰望.mp4'
 if out.exists():print('新片保留在',target)
 else:target.replace(out);print('星河底片',out.stat().st_size)
if __name__=='__main__':main()
