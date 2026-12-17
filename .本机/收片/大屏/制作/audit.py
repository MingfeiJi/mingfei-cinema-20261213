"""校验每一格图像的尺寸、可解码性、相邻帧亮度变化、黑场、异常停帧和片尾响度。
有标记只表示应在片中复看该处。推广版和母版各自解码，不从规格推断画面。
"""
from score import H,cuts
import os,sys,json,csv,subprocess as sp
from pathlib import Path
import numpy as np
D=H/'核验';D.mkdir(exist_ok=True)
cache=H/'测试'/'扫帧';cache.mkdir(exist_ok=True,parents=True)
def features(args,n,portrait=False):
 w,h=(90,160) if portrait else (160,90)
 cmd=['ffmpeg','-nostdin','-loglevel','error','-xerror','-threads','2','-filter_threads','1']+args+['-map','0:v:0','-vf',f'scale={w}:{h}:in_range=auto:out_range=full:flags=area,format=gray','-threads','1','-f','rawvideo','-pix_fmt','gray','pipe:1']
 buf=sp.check_output(cmd)
 assert len(buf)==w*h*n,(args,len(buf),w*h*n)
 return np.frombuffer(buf,np.uint8).reshape(n,-1)
def metrics(x,k):
 s=cuts[k];t=s['start']
 u=x.astype('f')
 delta=np.abs(np.diff(u,axis=0))
 means=u.mean(axis=1);spread=u.std(axis=1)
 dif=delta.mean(axis=1)
 target=max(float(np.median(dif)),.15)
 rec=[]
 for j in range(len(u)):
  change=round(float(dif[j-1]),4) if j else None
  notes=[]
  if spread[j]<1.15 or means[j]<3.25:notes.append('近纯色')
  if j:
   if change==0.:notes.append('无变化')
   elif change<.0199:notes.append('近静止')
   if change>max(12.,target*5.66) or abs(means[j]-means[j-1])>12.:notes.append('突变')
  rec.append([s['slug'],j+1,t+j,round((t+j)/24,4),round(float(means[j]),3),round(float(spread[j]),3),change,round(float(np.mean(x[j]==0)),6),round(float(np.mean(x[j]==255)),6),'、'.join(notes)])
 return rec
def save(label,rows):
 path=D/(label+'.csv');tmp=path.with_suffix('.partial')
 with tmp.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f)
  w.writerow(['镜头','镜内第几帧','整片画格（从零计）','起点秒','平均亮度','亮度标准差','镜内亮度平均变化','黑点比例','白点比例','复看提示'])
  w.writerows(rows)
 tmp.replace(path)
 marked=[str(x[2])+x[-1] for x in rows if x[-1]]
 print(label,len(rows),'复看',len(marked),' '.join(marked[:15]),flush=True)
def inspectcast(up=False):
 rows=[]
 root='竖帧' if up else '帧'
 dim=(1080,1920) if up else (1920,1080)
 for i,s in cuts.items():
  path=H/root/s['slug']
  n=s['frames']
  pics=sorted(path.glob('[0-9]*.png'))
  if len(pics)<n:continue
  assert len(pics)==n and pics[-1].name=='%05d.png'%n
  output=cache/(root+'-'+s['slug']+'.json')
  fresh=max(x.stat().st_mtime_ns for x in pics)
  if output.is_file() and output.stat().st_mtime_ns>fresh:r=json.loads(output.read_text())
  else:
   for j,file in enumerate(pics):
    assert file.name=='%05d.png'%(j+1)
    with file.open('rb') as f:
     head=f.read(24)
     f.seek(-8,2);end=f.read()
    assert head[:4]==b'\x89PNG' and (int.from_bytes(head[16:20],'big'),int.from_bytes(head[20:24],'big'))==dim and end[:4]==b'IEND',file
   r=metrics(features(['-framerate','24','-start_number','1','-i',str(path/'%05d.png')],n,up),i)
   output.write_text(json.dumps(r,ensure_ascii=False))
   print('PNG已解码',s['slug'],n,flush=True)
  rows.extend(r)
 if rows:save(root+'序列',rows)
def inspectmovie(path,low=0,high=2160):
 path=Path(path);label=path.stem
 v=json.loads(sp.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(path)]))
 a,b=v['streams'][:2];n=high-low
 assert a['codec_name']=='h264' and b['codec_name']=='aac'
 assert int(a['nb_frames'])==n and a['r_frame_rate']=='24/1' and b['channels']==2
 up=a['height']>a['width']
 assert (a['width'],a['height'])==((1080,1920) if up else (1920,1080))
 assert abs(float(b['duration'])-n/24.)<.03
 with path.open('rb') as f:prefix=f.read(2**20)
 assert prefix.index(b'moov')<prefix.index(b'mdat')
 gray=features(['-i',str(path)],n,up)
 rows=[]
 for k,s in cuts.items():
  t=s['start'];m=s['frames']
  if t>=low and t+m<=high:rows.extend(metrics(gray[t-low:t+m-low],k))
 assert len(rows)==n
 save(label,rows)
 levels=sp.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-xerror','-i',str(path),'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],text=True,stderr=sp.PIPE,check=True).stderr
 stats=levels.rsplit('Summary:',1)[-1].split('dBFS',1)[0].strip()+' dBFS'
 meta={'片名':path.name,'文件字节':int(v['format']['size']),'帧':int(a['nb_frames']),'视频':[a[i] for i in ['codec_name','r_frame_rate','width','height','pix_fmt','color_space','duration']],'声音':[b[i] for i in ['codec_name','duration','sample_rate','channels']],'响度':stats}
 (D/(label+'-媒体.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=1))
 print(' '.join(stats.split()),flush=True)
if __name__=='__main__':
 if len(sys.argv)==1:
  inspectcast();inspectcast(True)
 else:
  inspectmovie(sys.argv[1],*[int(x) for x in sys.argv[2:]])

