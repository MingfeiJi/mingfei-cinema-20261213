"""读取两个成片确认每一帧、三个音的波形和发片封面。"""
import subprocess as sp,hashlib,numpy as np,sys,json,re
from pathlib import Path
D=Path(__file__).resolve().parent
def hashfile(p):
 return hashlib.sha256(p.read_bytes()).hexdigest()
def extract(p,*opts):
 return sp.check_output(['ffmpeg','-xerror','-nostdin','-v','error','-threads','1','-i',p,'-filter_threads','1',*opts,'pipe:'])
def audio(p):return np.frombuffer(extract(p,'-vn','-f','f32le','-ar','48000','-ac','2'),'<f4').reshape(-1,2)
def info(p):return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))['streams']
def verify(save):
 snd=audio(D/'抬眸.wav'); assert len(snd)==144000
 data=dict(片头=[],音轨SHA256=hashfile(D/'抬眸.wav'))
 raw=[]
 for name,w,h in [('横',1920,1080),('竖',1080,1920)]:
  p=D/('抬眸-'+name+'屏.mp4');cover=p.with_suffix('.jpg')
  v,a=info(p)
  assert v['codec_name']=='h264' and v['color_space']==v['color_transfer']==v['color_primaries']=='bt709'
  assert int(v['nb_frames'])==72 and v['r_frame_rate']=='24/1' and (v['width'],v['height'])==(w,h)
  assert a['sample_rate']=='48000' and a['channels']==2 and a['codec_name']=='aac' and abs(float(a['duration'])-3)<.002
  with p.open('rb') as handle:
   head=handle.read(65536)
   assert 0<head.index(b'moov')<head.index(b'mdat')
  b=info(cover)[0]
  assert (b['width'],b['height'])==(w,h)
  def sample(f):
   # JPEG 是全范围 601，视频是有限范围 709。两边先解到 RGB 再按同一权重求亮度。
   filt='scale=iw:ih:in_color_matrix=%s:flags=accurate_rnd+full_chroma_int+lanczos,format=rgb24,scale=%d:%d:flags=area,format=rgb24'%('bt601' if f.suffix=='.jpg' else 'bt709',w//6,h//6)
   rgb=np.frombuffer(extract(f,'-an','-vf',filt,'-pix_fmt','rgb24','-f','rawvideo'),np.uint8).reshape(-1,h//6,w//6,3)
   return np.sum(rgb*np.array([.2126,.7152,.0722],np.float32),axis=-1)
  y=sample(p);d=abs(np.diff(y,axis=0)).mean((1,2));assert d.min()>.06 and d.max()<10
  still=sample(cover)[0];match=abs(y-still).mean((1,2));assert match[66]<1.8 and int(np.argmin(match))==66, (match[66],np.argmin(match))
  decoded=audio(p);assert abs(len(decoded)-len(snd))<1024
  cuts=[(.0,1.08),(1.08,1.65),(1.65,2.65)]
  notes=[]
  for t0,t1 in cuts:
   win=slice(round(t0*48000),round(t1*48000))
   notes.append(min(round(float(np.corrcoef(snd[win,i],decoded[win,i])[0,1]),5) for i in [0,1]))
  assert min(notes)>.982,notes
  raw.append(hashlib.sha256(extract(p,'-vn','-c','copy','-f','adts')).hexdigest())
  meter=sp.run(['ffmpeg','-nostdin','-threads','2','-nostats','-i',p,'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,text=True,check=True).stderr.split('Summary:')[-1]
  loud=float(re.search(r'I:\s*([-0-9.]+) LUFS',meter)[1]);top=float(re.search(r'Peak:\s*([-0-9.]+) dBFS',meter)[1]);assert top<-.4 and -22.<loud<-10
  data['片头'].append(dict(名称=p.name,封面=cover.name,宽度=w,高度=h,帧数=72,每秒画格=24,三段与配乐的相关性=notes,响度LUFS=loud,真峰值dBTP=top,单帧差值区间=[round(float(d.min()),4),round(float(d.max()),4)],封面帧=int(np.argmin(match)),SHA256=hashfile(p),封面SHA256=hashfile(cover)))
 assert raw[0]==raw[1];data['两条片的音轨相同']=True
 if save:(D/'片头核对.json').write_text(json.dumps(data,ensure_ascii=False,indent=1))
 print(data,flush=True)
if __name__=='__main__':verify('--保存' in sys.argv)
