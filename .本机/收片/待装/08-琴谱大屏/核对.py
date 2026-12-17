"""检查 4K 录制。把 1080p 版已核对的 75 个起音对应到重绘后再次解码的琴键区域。"""
from pathlib import Path
from 再录 import src,here,audio
import sys,subprocess as sp,json,hashlib,re,numpy as np
def check(path):
 f=Path(path).absolute()
 info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f]))
 v,a=info['streams']
 assert (v['width'],v['height'],v['color_space'],v['avg_frame_rate'],int(v['nb_frames']))==(3840,2160,'bt709','30/1',1165)
 assert (a['codec_name'],a['channels'],int(a['sample_rate']))==('aac',2,44100)
 assert 'CC BY 3.0' in str(info['format']['tags']) and 'Alexander Holm' in str(info['format']['tags'])
 assert audio(f)==audio(src/'preview.mp4')
 z=json.loads((src/'tests/movie.json').read_text())
 assert z['sha256']==hashlib.sha256((src/'preview.mp4').read_bytes()).hexdigest()
 assert z['summary']['verified']==len(z['keys'])==75
 with f.open('rb') as fh:
  blob=fh.read(1000000);assert 0<blob.index(b'moov')<blob.index(b'mdat')
 ff=['ffmpeg','-v','error','-nostdin','-xerror','-threads','2','-i',str(f)]
 rows=[]
 with sp.Popen(ff+['-an','-filter_threads','1','-vf','crop=3840:540:0:1348,scale=480:68','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE) as pipe:
  for j in range(1165):
   raw=pipe.stdout.read(480*68*3)
   assert len(raw)==480*68*3
   rgb=np.frombuffer(raw,np.uint8).reshape(68,480,3)
   rows.append(np.stack([rgb[19:23].mean(axis=0),rgb[47:51].mean(axis=0)]))
  assert pipe.wait()==0
 out=np.stack(rows);audit=[]
 for item in z['keys']:
  pitch=item['m'];red=item['expectedRed'];t=item['t']
  step=[0,.5,1,1.5,2,3,3.5,4,4.5,5,5.5,6][pitch%12]+(pitch//12-6)*7
  x=round(240+step*480/24.35)
  level=0 if step%1 else 1
  r,g,b=out[:,level,x-3:x+3,:].mean(axis=1).T
  good=(r-b>76)&(r>133);alert=(r-g>84)&(r-g>(g-b)*1.42)&(r>140)
  trigger=round(t*30);point=round((t+.132)*30)
  onset=next((k for k in range(max(0,trigger-1),trigger+6) if good[k] and (not red or alert[k])),None)
  assert onset is not None and good[point] and bool(alert[point])==red,(t,pitch,red,onset)
  audit.append(dict(阶段=item['mode'],时间=t,MIDI=pitch,红键=red,亮键帧=onset,偏差毫秒=round(1000*(onset/30-t),2)))
 meter=sp.run(ff+['-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-','-loglevel','info'],capture_output=True,text=True,check=True).stderr.split('Summary:')[-1]
 level=float(re.search(r'I:\s*([-0-9.]+) LUFS',meter)[1]);peak=float(re.search(r'Peak:\s*([-0-9.]+) dBFS',meter)[1]);assert peak<0
 result=dict(片名=f.name,宽=3840,高=2160,帧数=1165,帧率=30,键位与颜色命中=len(audit),校验红键=sum(int(i['红键']) for i in audit),亮键偏差上界毫秒=max(abs(i['偏差毫秒']) for i in audit),LUFS=level,dBTP=peak,原音轨一致=True,音轨=audio(f),SHA256=hashlib.sha256(f.read_bytes()).hexdigest())
 print(result,flush=True)
 (here/'琴键核对.json').write_text(json.dumps({**result,'逐音':audit},ensure_ascii=False,indent=1))
if __name__=='__main__':check(sys.argv[1] if len(sys.argv)>1 else here/'听见错音-4K.mp4')
