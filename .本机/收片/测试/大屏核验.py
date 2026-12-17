from pathlib import Path
import sys,re,subprocess as sp,hashlib,csv,json,os,shutil
import numpy as np
D=Path(__file__).resolve().parent;H=D.parent
sys.path.insert(0,str(H/'制作'))
from audit import features
from teaser import plan,outline
from score import cuts
B=H/'大屏'
title='花过虹桥-十五秒横屏-4K'
file=B/'成片'/(title+'.mp4')
base=H/'成片'/'花过虹桥-十五秒横屏.mp4'
def marker(path):
 h=hashlib.sha256()
 with path.open('rb') as s:
  for chunk in iter(lambda:s.read(2**20),b''):h.update(chunk)
 return h.hexdigest()
def listen(path):
 snd=np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-vn','-ar','48000','-ac','2','-f','f32le','-']),dtype='<f4').reshape(-1,2)
 assert 720000<=len(snd)<=721024
 return snd[:720000]
def check():
 summary=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(file)]))
 v,a=summary['streams'];assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['color_space']=='bt709'
 assert a['codec_name']=='aac' and a['sample_rate']=='48000' and a['channels']==2
 assert (int(v['width']),int(v['height']),int(v['nb_frames']))==(3840,2160,360)
 assert v['r_frame_rate']=='24/1' and all(abs(float(z['duration'])-15)<.028 for z in [a,v])
 with file.open('rb') as read:
  header=read.read(2**20)
  assert 0<header.find(b'moov')<header.find(b'mdat')
 with (B/'测试'/'原生画格-360.csv').open(encoding='utf-8-sig') as r:
  raw=list(csv.reader(r))[1:]
 rawmap={(s,int(n)):rec for s,n,*rec in raw}
 assert len(rawmap)==360
 for (slug,n),r in rawmap.items():
  assert int(r[0])==3840 and int(r[1])==2160
  src=B/'帧'/slug/('%05d.png'%n);assert src.stat().st_size==int(r[2]) and marker(src)==r[3]
 x=features(['-i',str(file)],360).astype('f')
 y=features(['-i',str(base)],360).astype('f')
 step=abs(np.diff(x,axis=0)).mean(1)
 delta=abs(x-y).mean(1)
 print('亮度平均绝对差值',float(np.mean(delta)),float(delta.max()),'变化下限',float(step.min()),flush=True)
 column=[]
 for idx,(k,n,g) in enumerate(plan()):
  slug=cuts[k]['slug']
  column.append([idx,slug,n,g,rawmap[(slug,n)][3],round(float(delta[idx]),4),'' if idx==0 else round(float(step[idx-1]),4)])
 assert delta.max()<10.0 and np.median(delta)<4 and (step<.01).sum()<6
 assert np.std(x[:350],axis=1).min()>4
 for cut,_,_ in outline[1:]:
  assert step[cut-1]>2,(cut,step[cut-1])
 origin=listen(H/'配乐'/'花过虹桥-十五秒.wav')
 sound=listen(file)
 corr=min(float(np.corrcoef(sound[:,i],origin[:,i])[0,1]) for i in (0,1))
 meters=sp.run(['ffmpeg','-hide_banner','-nostdin','-nostats','-xerror','-i',str(file),'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],check=True,text=True,stderr=sp.PIPE).stderr.rsplit('Summary:',1)[-1]
 level=float(re.search(r'I:\s*([-0-9.]+) LUFS',meters).group(1));peak=float(re.search(r'Peak:\s*([-0-9.]+) dBFS',meters).group(1))
 print('音频相关',corr,level,peak,flush=True);assert corr>.96 and peak<-.8 and -17<level<-10
 assert (B/'成片'/(title+'.srt')).read_text()==base.with_suffix('.srt').read_text()
 with (H/'核验'/'大屏逐帧.csv').open('w',encoding='utf-8-sig',newline='') as s:
  w=csv.writer(s);w.writerow(['时间线帧','镜位','镜内帧','正片对应帧','原生 3840 × 2160 PNG 的 SHA256','与横屏 1080P 相同帧的缩略灰度平均绝对差','与前帧的缩略灰度平均绝对差']);w.writerows(column)
 item={'片名':file.name,'原生画格':len(rawmap),'镜段':len(outline),'宽':3840,'高':2160,'帧率':24,'时长':15,'声道':2,'采样率':48000,'响度 LUFS':level,'真峰值 dBTP':peak,'原声相关系数':round(corr,6),'大小':file.stat().st_size,'SHA256':marker(file)}
 target=H/'成片'/file.name
 if target.exists() and marker(target)!=item['SHA256']:raise RuntimeError('已有另一份文件，先核对')
 if not target.exists():
  if sp.run(['cp','-c',str(file),str(target)],capture_output=True).returncode:shutil.copyfile(file,target)
 assert marker(target)==item['SHA256']
 (H/'核验'/'大屏成片.json').write_text(json.dumps(item,ensure_ascii=False,indent=1))
 print(item,flush=True)
if __name__=='__main__':check()

