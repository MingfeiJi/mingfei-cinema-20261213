"""《花过虹桥》十五秒版。按镜头原始画格拼接，支持横竖两套场景。
python3 制作/teaser.py --vertical
"""
from pathlib import Path
import os,sys,subprocess as sp
from tempfile import TemporaryDirectory
from score import H,cuts
from verses import lines,tc
from finalcut import FF,D,T,OUT,inspectfilm
# 预告片起点、正片镜号、镜内首帧。正片与预告均为每秒 24 帧。
outline=[
 (0,23,4),(16,14,8),(33,17,22),(68,19,21),
 (92,18,26),(106,20,10),(137,21,46),(156,22,1),
 (225,24,1),(249,26,20),(307,22,88)]
def plan():
 seq=[]
 for j,(start,i,f) in enumerate(outline):
  stop=outline[j+1][0] if j+1<len(outline) else 360
  assert f+stop-start-1<=cuts[i]['frames']
  for off in range(stop-start):seq.append((i,f+off,cuts[i]['start']+f+off-1))
 assert len(seq)==360 and len(set(seq))==360
 return seq
def firstroll(vertical):
 import json,collections
 T.mkdir(exist_ok=True)
 pending=collections.OrderedDict()
 for i,f,g in plan():pending.setdefault(i,[]).append(f)
 q={k['key']:k for k in json.loads((H/'镜头'/('竖幅队列.json' if vertical else '出图队列.json')).read_text())}
 ready=[]
 for k,hs in pending.items():
  v=q[k].copy();v['frames']=hs
  if vertical:
   assert v['upright']==True
   assert v['folder']=='竖帧/'+cuts[k]['slug']
  ready.append(v)
 name='竖屏预告.json' if vertical else '横屏预告.json'
 (T/name).write_text(json.dumps(ready,ensure_ascii=False,indent=1))
 print(name,len(ready),sum(len(v['frames']) for v in ready),flush=True)
def subtitle(name):
 row=[]
 for k,lead in [(10,1189),(15,1464),(16,1464)]:
  a,b,txt=lines[k]
  row.append('%d\n%s --> %s\n%s\n\n'%(len(row)+1,tc(a-lead/24),tc(b-lead/24),txt))
 (OUT/(name+'.srt')).write_text(''.join(row))
def run(vertical,proof):
 os.chdir(D)
 take='竖' if vertical else '横'
 name='花过虹桥-十五秒'+take+'屏-4K'
 size='2160x3840' if vertical else '3840x2160'
 w,h=map(int,size.split('x'))
 music=H/'配乐'/'花过虹桥-十五秒.wav'
 seq=plan()
 if not (T/'lacquer').exists():sp.run(['bash','build_film.sh'],check=True)
 moments=[0,22,36,76,95,120,148,156,174,239,266,305,314,323,344,357] if proof else list(range(360))
 if proof:from sampleset import picks
 with TemporaryDirectory(dir=T,prefix='十五秒-') as folder:
  p=Path(folder);ids=[]
  for j,t in enumerate(moments):
   i,f,a=seq[t];ids.append(a)
   src=H/('竖帧' if vertical else '帧')/cuts[i]['slug']/('%05d.png'%(picks[i-1] if proof else f))
   with src.open('rb') as stream:
    buf=stream.read(24)
    assert (int.from_bytes(buf[16:20],'big'),int.from_bytes(buf[20:24],'big'))==(w,h),src
   (p/('%05d.png'%j)).symlink_to(src)
  (p/'frame').write_text(' '.join(map(str,ids)))
  (p/'short').write_text(' '.join(map(str,moments)))
  opt=dict(os.environ,FRAMES_TABLE=str(p/'frame'),SHORT_TABLE=str(p/'short'),LAYOUT='11' if vertical else '10',CLEAN='0',STILLS='0')
  decode=FF+['-threads','2','-filter_threads','1','-framerate','24','-start_number','0','-i',str(p/'%05d.png'),'-threads','2','-pix_fmt','rgba','-f','rawvideo','pipe:1']
  encode=FF+['-filter_threads','2','-f','rawvideo','-pix_fmt','rgba','-s',size,'-framerate','24','-i','pipe:0']
  if proof:
   encode+=['-vf','scale='+('174:-2' if vertical else '299:-2')+',tile=4x4:padding=2','-frames:v','1','-q:v','1',str(T/('宣传构图'+take+'.jpg'))]
  else:
   encode+=['-i',str(music),'-map','0:v:0','-map','1:a:0','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:v','libx264','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-threads','4','-preset','slow','-crf','14','-maxrate','96M','-bufsize','120M','-g','48','-profile:v','high','-level:v','5.1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart','-metadata','title=花过虹桥 · 十五秒预告 · 4K','-metadata','comment=三维动画短片，女声和伴奏由本地 ACE-Step 合成。',str(p/'preview.mp4')]
  dec=sp.Popen(decode,stdout=sp.PIPE)
  comp=sp.Popen([str(T/'lacquer')],stdin=dec.stdout,stdout=sp.PIPE,env=opt);dec.stdout.close()
  enc=sp.Popen(encode,stdin=comp.stdout);comp.stdout.close()
  try:
   errors=[a.wait() for a in (enc,comp,dec)]
   if any(errors):raise RuntimeError(str(errors))
  finally:
   for a in (dec,comp,enc):
    if a.poll() is None:a.terminate();a.wait()
  if not proof:
   inspectfilm(p/'preview.mp4',360,(w,h))
   (p/'preview.mp4').replace(OUT/(name+'.mp4'))
   subtitle(name)
if __name__=='__main__':
 if '--queue' in sys.argv:firstroll('--vertical' in sys.argv)
 else:run('--vertical' in sys.argv,'--proof' in sys.argv)

