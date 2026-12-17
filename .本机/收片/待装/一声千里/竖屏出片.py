"""把三项各自的竖屏画格做成 39 秒联映版。使用 Mac 上的 Metal 和 FFmpeg。
python3 竖屏出片.py 看样
python3 竖屏出片.py 出片
"""
from pathlib import Path
from 出片 import here,pack
import os,sys,tempfile,subprocess as sp,time,json
def material():
 return [pack/'04-行舟/花过虹桥-十五秒竖屏.mp4',here/'素材/竖屏琴谱.mp4',here/'素材/竖屏冰环.mp4']
def check(f,n):
 info=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams','-show_format',f]))
 x=info['streams'][0]
 assert (x['width'],x['height'],x['avg_frame_rate'],int(x['nb_frames']))==(1080,1920,'24/1',n)
 return info
def paint(draft):
 begin=time.monotonic()
 tech=here/'技术'
 cache=here/'.build';cache.mkdir(exist_ok=True)
 eye=cache/'phone'
 src=tech/'竖屏星河.mm'
 if not eye.exists() or eye.stat().st_mtime<=src.stat().st_mtime:
  sp.run(['clang++','-O2','-std=c++17','-fobjc-arc','-framework','Metal','-framework','AppKit','-framework','CoreText',src,'-o',eye],check=True)
 mats=material()
 for p,n in zip(mats,[360,200,276]):check(p,n)
 sections=[(0,156,mats[0],0),(156,200,mats[1],0),(420,276,mats[2],0),(696,151,mats[0],156)]
 spots=[4,112,152,188,223,266,324,336,344,350,356,362,370,377,385,393,398,404,413,421,428,439,449,455,491,504,518,541,557,589,627,653,664,691,695,696,702,732,789,844,849,857,867,884,907]
 width=432 if draft else 1080;height=width*16//9
 waves=here/'声音/一声千里.wav'
 root=here/'试片' if draft else here
 root.mkdir(exist_ok=True)
 target=root/('竖版试镜.jpg' if draft else '一声千里-竖屏.mp4')
 if target.exists() and not draft:target=root/('一声千里-竖屏重剪-'+time.strftime('%m%d-%H%M%S')+'.mp4')
 tmp=target.with_name('.临时-'+target.name)
 cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','1','-f','rawvideo','-pix_fmt','rgba','-s',f'{width}x{height}','-r','24','-i','pipe:0','-filter_threads','1']
 if draft:cmd+=['-an','-vf','scale=152:-2:flags=lanczos,tile=9x5:padding=2','-frames:v','1','-q:v','1',tmp]
 else:
  cmd+=['-i',waves,'-map','0:v','-map','1:a','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-profile:v','high','-level:v','4.1','-pix_fmt','yuv420p','-preset','fast','-threads','3','-crf','14','-g','48','-maxrate','41M','-bufsize','52M','-movflags','+faststart','-c:a','aac','-b:a','320k','-metadata','title=一声千里 · 手机竖屏','-metadata','artist=鸣飞 · 听见错音为可达鸭与鸣飞共同选题','-metadata','comment=Salamander Grand Piano v3 by Alexander Holm · CC BY 3.0 · edited and mixed. https://github.com/sfzinstruments/SalamanderGrandPiano · https://creativecommons.org/licenses/by/3.0/ · AI-generated singing and instrumental performance for 花过虹桥.',tmp]
 enc=sp.Popen(cmd,stdin=sp.PIPE)
 gpu=sp.Popen([eye,str(width),tech/'竖屏星河.metal']+([str(k) for k in spots] if draft else []),stdin=sp.PIPE,stdout=enc.stdin)
 enc.stdin.close()
 def dec(src,offset,n):
  sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-ss',str(offset/24),'-i',src,'-an','-filter_threads','1','-vf',f'scale={width}:{height}:flags=lanczos:in_color_matrix=bt709:out_range=full,format=rgba','-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgba','-threads','1','pipe:1'],stdout=gpu.stdin,check=True)
 try:
  for s,l,source,skip in sections:
   if draft:
    for f in spots:
     if s<=f<s+l:dec(source,skip+f-s,1)
   else:
    print('入点',s,source.name,skip,l,round(time.monotonic()-begin,1),flush=True)
    dec(source,skip,l)
  gpu.stdin.close()
  assert gpu.wait()==0 and enc.wait()==0
 finally:
  for p in (gpu,enc):
   if p.poll() is None:p.terminate();p.wait()
 if not draft:
  info=check(tmp,936)
  assert info['streams'][1]['channels']==2 and float(info['format']['duration'])==39.
 tmp.replace(target)
 print(target.name,round(time.monotonic()-begin,1),'秒',flush=True)
if __name__=='__main__':
 if len(sys.argv)!=2 or sys.argv[1] not in ('出片','看样'):raise SystemExit(__doc__)
 paint(sys.argv[1]=='看样')
