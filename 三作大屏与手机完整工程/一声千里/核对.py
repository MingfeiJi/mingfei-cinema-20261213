"""检验 39 秒联映母片及解说底片。先运行 出片.py，再运行 python3 核对.py 。
全片解码。用源文件同一时刻的缩略亮度阵列比对构图，不在转场帧判定失真。
"""
from 出片 import source,seq,pack,here,check
from pathlib import Path
import numpy as np
import sys,hashlib,csv,subprocess as sp,json,re
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as src:
  for z in iter(lambda:src.read(2**20),b''):h.update(z)
 return h.hexdigest()
def frames(f,possible=0):
 cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',f,'-an','-filter_threads','1','-vf','scale=256:144:flags=area,format=gray','-f','rawvideo','pipe:1']
 y=np.frombuffer(sp.check_output(cmd),np.uint8).reshape(-1,144,256)
 if possible:assert len(y)==possible,(f,len(y))
 return y
def audio(f):
 b=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-i',f,'-vn','-ar','48000','-ac','2','-f','f32le','pipe:1'])
 return np.frombuffer(b,'<f').reshape(-1,2)
def delta(a):
 return np.concatenate([np.mean(abs(np.diff(a[i:i+33].astype('i2'),axis=0)),(1,2)) for i in range(0,len(a)-1,32)])
def master(alt,common):
 name='解说' if alt else '母片'
 path=here/('一声千里-配解说.mp4' if alt else '一声千里-4K.mp4')
 wav=here/'声音'/('一声千里-解说底乐.wav' if alt else '一声千里.wav')
 print('检查',path.name,flush=True)
 w=1920 if alt else 3840
 meta=check(path,w,936)
 v,a=meta['streams']
 assert v['color_space']==v['color_transfer']==v['color_primaries']=='bt709'
 assert v['avg_frame_rate']=='24/1' and v['pix_fmt']=='yuv420p' and v['codec_name']=='h264'
 assert abs(float(v['start_time']))<.002
 assert a['channels']==2 and a['codec_name']=='aac' and a['sample_rate']=='48000'
 assert abs(float(a['duration'])-39.)<.002
 assert 'Alexander Holm' in str(meta['format']['tags'])
 with path.open('rb') as f:
  head=f.read(2**20); assert 0<head.find(b'moov')<head.find(b'mdat')
 y=frames(path,936)
 d=delta(y);assert len(d)==935
 print('画格',len(y),'前 923 帧全黑',np.where(y[:923].max((1,2))<10)[0].tolist(),'相同帧数',int(np.sum(d==0)),flush=True)
 assert y[:923].max((1,2)).min()>10
 assert d[354:437].min()>0 and d[850:920].min()>0
 assert y[870:915,47:81,78:177].max()>195
 # 不同片源的剪辑入点。前后叠化、变焦、调色、调焦以及纯特效的片段不参与误差阈值。
 # 440–441 之间粒子已退去，442 起镜头的变焦冲击已开始。558 之后同样留给下一次变焦。
 stable=[(2,142),(167,326),(440,442),(463,490),(525,558),(599,683),(712,837)]
 src=source('')
 if alt:src['04']=pack/'04-行舟/十五秒-横屏-配解说.mp4'
 err=np.full(len(y),np.nan);matched=0
 for z in ['04','08','09']:
  if z not in common:raw=frames(src[z],{'04':360,'08':200,'09':1344}[z])
  else:raw=common[z]
  if z!='04':common[z]=raw
  for start,n,k,first,action in seq:
   if k!=z:continue
   err[start:start+n]=np.mean(abs(y[start:start+n].astype('i2')-raw[first:first+n]),(1,2))
  del raw
 peak=[]
 for a1,b1 in stable:
  current=err[a1:b1]
  peak.append([a1,b1,round(float(np.mean(current)),4),round(float(np.max(current)),4)])
  matched+=b1-a1
 print('源画面对位',matched,peak,flush=True)
 assert max(r[-1] for r in peak)<3.6
 # 检查键盘与冰环。这里比对的是原画，不把缩略图差异当作人耳听感评分。
 left=audio(wav);right=audio(path)
 assert len(left)==39*48000 and abs(len(right)-len(left))<1024
 voice=[]
 for a1,b1 in [(0,6.5),(6.5,14.41),(14.41,17.5),(17.5,21.25),(21.25,29),(29,35.28),(35.28,39)]:
  a1i,b1i=round(a1*48000),round(b1*48000)
  q=left[a1i:b1i];r=right[a1i:b1i];l=min(len(q),len(r))
  co=[round(float(np.corrcoef(q[:l,j],r[:l,j])[0,1]),7) for j in (0,1)]
  voice.append([a1,b1]+co)
 print('音频',voice,flush=True)
 assert min(min(c[2:]) for c in voice)>.984
 meter=sp.run(['ffmpeg','-nostdin','-nostats','-threads','1','-i',path,'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True,text=True).stderr.split('Summary:')[-1]
 lufs=float(re.search(r'I:\s*([-0-9.]+) LUFS',meter)[1]);top=float(re.search(r'Peak:\s*([-0-9.]+) dBFS',meter)[1])
 assert (-24<lufs<-18 if alt else -17<lufs<-13) and top<-.25
 with (here/(name+'逐帧.csv')).open('w',encoding='utf-8-sig',newline='') as out:
  q=csv.writer(out)
  q.writerow(['帧（从 0 起）','秒','灰度均值','与前帧平均差','与源画面平均差（含转场）','亮部近白占比'])
  for i,pic in enumerate(y):
   q.writerow([i,round(i/24,5),round(float(pic.mean()),6),'' if i==0 else round(float(d[i-1]),6),'' if np.isnan(err[i]) else round(float(err[i]),6),round(float(np.mean(pic>=250)),7)])
 rec=dict(文件=path.name,宽=w,高=w*9//16,画格=936,每秒帧数=24,秒=39,音频='48 kHz 双声道',LUFS=lufs,dBTP=top,完整解码=True,片头支持渐进播放=True,相邻相同帧=int(np.sum(d==0)),未叠特效比对帧数=matched,逐段与源画面亮度平均差及上限=peak,各段声道与混音文件相关度=voice,校验和=sha(path))
 (here/(name+'核对.json')).write_text(json.dumps(rec,ensure_ascii=False,indent=1))
 print('通过',path.name,lufs,top,rec['校验和'],flush=True)
if __name__=='__main__':
 common={}
 for alt,key in [(False,'母片'),(True,'解说')]:
  if len(sys.argv)==1 or key in sys.argv:master(alt,common)
