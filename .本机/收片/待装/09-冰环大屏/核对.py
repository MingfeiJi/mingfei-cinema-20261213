"""对新画幅逐帧检查过曝、声画长度和三个回光点。"""
from 再拍 import src,here,voice
from pathlib import Path
import sys,subprocess as sp,numpy as np,hashlib,json,csv,re
def video(path,params):
 cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',path,'-filter_threads','1','-an','-vf',params,'-pix_fmt','gray','-f','rawvideo','pipe:']
 return np.frombuffer(sp.check_output(cmd),np.uint8).reshape(-1,180,320)
def hashfile(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for z in iter(lambda:f.read(2**20),b''):h.update(z)
 return h.hexdigest()
def run(path):
 f=Path(path).resolve()
 info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f]))
 v,a=info['streams']
 assert (v['width'],v['height'],v['color_space'],v['avg_frame_rate'],int(v['nb_frames']))==(3840,2160,'bt709','24/1',1344)
 assert (a['codec_name'],a['channels'],int(a['sample_rate']))==('aac',2,48000)
 assert voice(f)==voice(src/'preview.mp4')
 with f.open('rb') as fh:
  blob=fh.read(2**20);assert 0<blob.index(b'moov')<blob.index(b'mdat')
 scene=video(f,'scale=320:180')
 assert len(scene)==1344
 d=np.concatenate([abs(np.diff(scene[k:k+31].astype('i2'),axis=0)).mean((1,2)) for k in range(0,len(scene),30)])
 assert len(d)==1343
 assert d[31:-55].min()>0
 assert np.mean(scene[60:380,:9])>12 and np.mean(scene[800:1099,-10:])>12
 iris=[]
 # 三个原始坐标来自 1920 × 816 的有效画幅，纵向中心为 408。满幅版焦距改为原先的 0.785 倍，按画面有效高度换算。
 for t,x,y in [(49.35,381,741),(49.82,559,729),(50.96,871,597)]:
  xx=round(160+(x-960)/6*.785*1080/816);yy=round(90+(y-408)/6*.785*1080/816)
  k=round(t*24)
  win=scene[k-4:k+4,yy-2:yy+3,xx-2:xx+3]
  rise=int(win[3:6].max())-int(win[:2].max())
  iris.append([t,xx,yy,rise])
 print('三个回光点',iris,'夜场',float(scene[552:660].mean()),float(scene[660:768].mean()),flush=True)
 assert min(i[-1] for i in iris)>40
 with (here/'逐帧检查.csv').open('w',encoding='utf-8-sig',newline='') as output:
  writer=csv.writer(output);writer.writerow(['帧','时间（秒）','灰度均值','与前帧平均差','近白占比'])
  for j,z in enumerate(scene):
   writer.writerow([j,round(j/24,5),round(z.mean(),4),'' if not j else round(float(d[j-1]),5),round(np.mean(z>=250),6)])
 meter=sp.run(['ffmpeg','-nostdin','-nostats','-threads','1','-i',f,'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,text=True,check=True).stderr.split('Summary:')[-1]
 lufs=float(re.search(r'I:\s*([-0-9.]+) LUFS',meter)[1]);peak=float(re.search(r'Peak:\s*([-0-9.]+) dBFS',meter)[1]);assert peak<0
 data=dict(片名=f.name,分辨率='3840 × 2160',帧率=24,帧数=1344,画幅='16:9',时长=56,LUFS=lufs,dBTP=peak,原音轨一致=True,音轨=voice(f),回光点时刻与缩略图坐标和亮度增量=iris,独立取样数=28,片中相邻完全相同帧=int((d[31:-55]==0).sum()),SHA256=hashfile(f))
 (here/'满幅检查.json').write_text(json.dumps(data,ensure_ascii=False,indent=1))
 print(data,flush=True)
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else here/'日蚀线-4K.mp4')
