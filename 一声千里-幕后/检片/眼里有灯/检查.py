from pathlib import Path
import subprocess as sp,numpy as np,hashlib,json,os,re
T=Path(__file__).resolve().parent;M=T.parent.parent;E=M/'眼里有灯';P=M.parent/'.本机/收片';B=P/'测试/明眸'
ff=['ffmpeg','-v','error','-nostdin','-xerror','-filter_threads','1','-threads','2']
res={};sound=None
for name in ['眼里有灯','细节-无字']:
 p=E/(name+'.mp4')
 v,a=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',p]))['streams']
 assert (v['width'],v['height'],v['nb_frames'],v['r_frame_rate'],v['pix_fmt'],v['color_space'])==(1080,1920,'360','24/1','yuv420p','bt709')
 assert (a['sample_rate'],a['channels'])==('48000',2)
 wav=sp.check_output(ff+['-i',p,'-vn','-f','f32le','-'])
 raw=np.frombuffer(wav,np.float32).reshape(-1,2)[:720000]
 assert len(raw)==720000
 if sound is not None:assert wav==sound
 sound=wav
 vid=sp.check_output(ff+['-i',p,'-an','-vf','scale=180:320:flags=area,format=gray','-threads','1','-f','rawvideo','-'])
 px=np.frombuffer(vid,np.uint8).reshape(360,320,180).astype('f')
 black=np.where(px.std((1,2))<1.5)[0];assert all(k>=354 for k in black)
 # 取离题字渐变、标记圈与分隔线都足够远的上半屏中央，比较无字与有字两份视频的取景与时刻。
 regions=px[:350,56:108,59:158]
 common=regions if name=='眼里有灯' else common
 diff=np.abs(common-regions).mean((1,2))
 before=px[46:104,50:107,25:154];after=px[46:104,210:267,25:154]
 edge=[float(np.mean(np.abs(x-y)))for x,y in zip(before,after)]
 assert np.median(edge)>1.8 and np.max(edge)<16.,(np.min(edge),np.median(edge),np.max(edge))
 assert np.percentile(diff,95)<2.3,(np.max(diff),np.percentile(diff,95))
 rec={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'总画格':360,'尺寸':[1080,1920],'每秒画格':24,'全黑帧':black.tolist(),'和底片的取景均差P95':round(float(np.percentile(diff,95)),3),'时长':15,'音轨采样':len(raw),'采样率':48000}
 res[name]=rec
 print(name,rec,flush=True)
p=E/'眼里有灯.mp4'
run=sp.run(['ffmpeg','-hide_banner','-nostats','-nostdin','-i',p,'-vn','-af','ebur128=peak=true','-f','null','-'],stderr=sp.PIPE,text=True,check=True).stderr.split('Summary:')[-1]
l=float(re.search(r'I:\s+([-\d.]+) LUFS',run)[1]);r=float(re.search(r'Peak:\s+([-\d.]+) dBFS',run)[1])
print('听测',l,r,flush=True);assert -22.<l<-10 and r<-.4
res['响度LUFS']=l;res['峰值dBTP']=r;res['两版音轨相同']=True
res['同帧区间']=[dict(成片首帧=42,末帧含=108,原镜头='11-不答',镜头首帧=18,镜头末帧=84,倍率=1),dict(成片首帧=197,末帧含=248,原镜头='26-送你啦',镜头首帧=20,镜头末帧=45,倍率=.5)]
(E/'同帧核验.json').write_text(json.dumps(res,ensure_ascii=False,indent=1))
