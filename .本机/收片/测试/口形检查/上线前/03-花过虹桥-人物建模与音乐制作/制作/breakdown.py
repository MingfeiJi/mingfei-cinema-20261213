"""26.5 秒人物制作花絮。使用横竖两套摄影机拍出的镜头，不把横片裁成竖片。
把 02 和 03 包解压在同一目录，在 03 文件夹中执行 python3 制作/breakdown.py。
也可传 --master 加竖屏无歌词版的路径。--proof 仅在工作目录中检查构图。
"""
from score import H
from finalcut import inspectfilm
from pathlib import Path
import subprocess as sp
import os,sys,json
D=H/'测试'
OUT=H/'成片'
PL=D/'题签'
CHECK='--proof'in sys.argv
album=D/'人物篇监看';album.mkdir(exist_ok=True,parents=True)
ff=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y']
name='花娘-从首版到银幕'
master=OUT/'花过虹桥-竖屏-无歌词.mp4'
if '--master' in sys.argv:master=Path(sys.argv[sys.argv.index('--master')+1]).expanduser().resolve()
elif not master.is_file():
 candidate=H.parent/'02-花过虹桥-剪辑工程与四条分轨'/'成片'/master.name
 if candidate.is_file():master=candidate
music=H/'配乐'/'花娘造型短片.wav'
fps=24
def source(p,start=0):
 return ['-threads','2']+(['-ss','%.8f'%(start/fps)] if start else [])+['-i',str(p)]
def title(s):return source(PL/(s+'.png'))
def render(args,fg,n,index,sample):
 # filter_complex 用同一色度矩阵输出，在单次编码中连接片段。
 global frames
 assert index==frames
 frames+=n
 a=ff+['-filter_complex_threads','2']+args
 raw=',setsar=1,scale=1080:1920:in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p'
 if CHECK:
  g=fg+',select=eq(n\\,%d),scale=360:640:flags=lanczos,format=yuvj444p[o]'%sample
  dest=album/('%04d.jpg'%index)
  sp.run(a+['-filter_complex',g,'-map','[o]','-an','-frames:v','1','-threads','1','-q:v','2',str(dest)],check=True)
  assert dest.exists()
 else:
  sp.run(a+['-filter_complex',fg+raw+'[o]','-map','[o]','-an','-fps_mode','passthrough','-frames:v',str(n),'-c:v','rawvideo','-threads','1','-f','rawvideo','pipe:1'],stdout=encoder.stdin,check=True)
 print('完成片段',index,n,flush=True)
def screen(index,n,start,reference,mark=None,last=False):
 # 构图抽样只示意一帧。成片取真实动态的 9∶16 无歌词版。
 src=source(D/'过片'/('V-%05d.jpg'%reference)) if CHECK else source(master,start)
 fg='[0:v]setpts=PTS-STARTPTS,scale=1080:1920:in_color_matrix=bt709:out_range=full,format=rgba'
 if mark:
  src+=title(mark)
  fg+='[x];[1:v]format=rgba'
  if not CHECK:fg+=',tpad=stop_mode=clone:stop_duration=3,fade=t=in:s=0:n=5:alpha=1'
  fg+='[letter];[x][letter]overlay=format=rgb'
 if last and not CHECK:fg+=',fade=t=out:s=%d:n=11'%(n-11)
 render(src,fg,n,index,0)
def duo():
 a=source(H/'对照'/'首版街道.mp4')+source(H/'汴河一日'/'原机位-花摊.mp4')+title('街角')
 fix="fps=24,trim=end_frame=100,setpts=PTS-STARTPTS,scale=1706:960:flags=lanczos:out_range=full,format=rgba,setsar=1,crop=1080:960:'32+403*(0.5-0.5*cos(PI*clip((t-1.55)/2.27,0,1)))':0"
 g='[0:v]'+fix+'[before];[1:v]'+fix+'[after];[before][after]vstack=inputs=2:shortest=1[ab];[ab][2:v]overlay=format=rgb'
 render(a,g,100,37,34)
def specimens():
 a=['-loop','1','-framerate','24']+title('素胎')
 g=['[0:v]format=rgba[z0]']
 for i,(p,w,h,y) in enumerate([('设定/01-花娘-头部三视图.png',1038,346,284),('定妆/花娘-泥塑.png',1038,420,773),('定妆/花娘-面部.png',1038,420,1299)],1):
  a+=source(H/p)
  g.append('[%d:v]scale=%d:%d:flags=lanczos:out_range=full,format=rgba,tpad=stop_duration=3:stop_mode=clone,fps=24,fade=t=in:s=%d:n=5:alpha=1[x%d]'%(i,w,h,(i-1)*8,i))
  g.append('[z%d][x%d]overlay=x=21:y=%d:format=rgb[z%d]'%(i-1,i,y,i))
 render(a,';'.join(g)+';[z3]null',57,137,36)
def reveal():
 src=(source(D/'开妆校-0072.png') if CHECK else source(OUT/'花娘-金线开妆.mp4'))+title('上色')
 g='[0:v]setpts=PTS-STARTPTS,scale=1080:1920:in_color_matrix=bt709:out_range=full,format=rgba[q];[1:v]format=rgba'
 if not CHECK:g+=',tpad=stop_mode=clone:stop_duration=6,fade=t=in:s=4:n=9:alpha=1,fade=t=out:s=73:n=11:alpha=1'
 render(src,g+'[r];[q][r]overlay=format=rgb',144,194,0)
def main():
 global frames,encoder
 frames=0
 if not CHECK:
  if not master.exists():raise SystemExit('找不到竖屏无歌词版，请用 --master 指定 MP4 文件。')
  if any(not (PL/(n+'.png')).is_file() for n in ['一瞥','街角','素胎','上色','片尾']):
   sp.run(['clang++','-O2','-std=c++17','-fobjc-arc','-framework','AppKit','-framework','CoreText','-framework','ImageIO','titles.mm','-o',str(D/'titles')],cwd=H/'制作',check=True)
   sp.run([str(D/'titles')],cwd=H/'制作',check=True)
  final=D/'花娘造型待检.mp4'
  cmd=ff+['-f','rawvideo','-pix_fmt','yuv420p','-s','1080x1920','-framerate','24','-i','pipe:0','-i',str(music),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-threads','4','-crf','14','-maxrate','40M','-bufsize','49M','-profile:v','high','-level:v','4.1','-preset','medium','-g','48','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-ar','48000','-b:a','288k','-movflags','+faststart','-metadata','title=画里卖花人 · 花过虹桥','-metadata','comment=角色原画由 imagegen 生成，三维角色和表演使用 Blender，声乐由 ACE-Step 合成。',str(final)]
  encoder=sp.Popen(cmd,stdin=sp.PIPE)
 try:
  screen(0,37,1760,1800,'一瞥')
  duo()
  specimens()
  reveal()
  screen(338,66,1277,1283)
  screen(404,55,1357,1382)
  screen(459,75,1620,1689)
  screen(534,45,1797,1800)
  screen(579,57,1703,1689,'片尾',True)
  assert frames==636
 finally:
  if not CHECK:
   encoder.stdin.close();encoder.wait()
 if not CHECK:
  if encoder.returncode:raise RuntimeError('编码未完成')
  inspectfilm(final,636,(1080,1920))
  final.replace(OUT/(name+'.mp4'))
if __name__=='__main__':main()

