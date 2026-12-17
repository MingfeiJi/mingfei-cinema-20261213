"""只读取 Blender 的逐帧图，取景中心投影自模型。修订前后严格使用相同的缓动轨迹。"""
from pathlib import Path
import math,sys,os,subprocess as sp,json,csv,time
T=Path(__file__).resolve().parent;M=T.parent.parent;E=M/'眼里有灯';P=M.parent/'.本机/收片';B=P/'测试';D=B/'明眸'
eyes=json.loads((B/'眼与口-竖屏11.json').read_text())
lip=json.loads((B/'眼与口-横屏26.json').read_text())
def source(sub,n):return next((P/sub).glob('%02d-*'%n)).relative_to(P)
def take(k):
 def one(n,j):return (P/source('竖帧',n)/('%05d.png'%j),'-',0,0,1080,1920)
 if k<42:return one(23,41+k)
 if k<109:
  n=18+k-42;i=eyes[str(n)]['eyes']
  x=1080*sum((a+c)/4 for a,b,c,d in i);y=1920*sum((b+d)/4 for a,b,c,d in i)
  s=(n-18)/66.
  w=696-61*s*s*(3-2*s);h=w*8/9
  x=max(0,min(1080-w,x-w*.5));y=max(0,min(1920-h,y-.5*h))
  base=source('竖帧',11)/('%05d.png'%n)
  return (D/'原底'/base,P/base,x,y,w,h)
 if k<197:return one(25,k-108)
 if k<249:
  n=20+(k-197)//2;a,b,c,d=lip[str(n)]['mouth']
  x=3840*(a+c)*.5;y=2160*(b+d)*.5
  w=max(893,min(1377,3840*(c-a)*2.386));h=w*8/9
  x=max(0,min(3840-w,x-w*.5));y=max(0,min(2160-h,y-.48*h))
  base=source('大屏/帧',26)/('%05d.png'%n)
  return (B/'柔颊/上一条'/base,P/base,x,y,w,h)
 if k<276:return one(26,k-196)
 return one(27,k-275)
def compile_frames(frames):
 lines=[];i0=[]
 for k in frames:
  u,v,x,y,w,h=take(k)
  assert u.exists()and(v=='-'or v.exists()),(u,v)
  lines.append(' '.join(map(str,[k,u,v,x,y,w,h])))
  i0.append(str(k+1800))
 (T/'相同取景.tsv').write_text('\n'.join(lines)+'\n')
 (T/'调色帧.txt').write_text('\n'.join(i0)+'\n')
def main():
 test='试' in sys.argv
 frames=[0,12,24,41,42,55,80,99,108,109,156,180,196,197,213,224,236,248,249,259,275,279,301,322,341] if test else list(range(360))
 compile_frames(frames)
 env=dict(os.environ,LAYOUT='3',START='1800',BEGIN='1776',END='2160',CLEAN='1',FRAMES_TABLE=str(T/'调色帧.txt'))
 A=sp.Popen([T/'调焦',T/'相同取景.tsv'],stdout=sp.PIPE)
 Bk=sp.Popen([B/'lacquer'],cwd=P/'制作',stdin=A.stdout,stdout=sp.PIPE,env=env);A.stdout.close()
 ff=['ffmpeg','-v','error','-nostdin','-y','-filter_threads','1','-threads','1','-f','rawvideo','-pixel_format','rgba','-s','1080x1920','-framerate','24','-i','pipe:0']
 if test:
  path=T/'试映底片.mkv'
  ff+=['-c:v','ffv1','-pix_fmt','bgr0','-threads','2',path]
  (T/'试映画格.txt').write_text(' '.join(map(str,frames)))
 else:
  path=T/'细节-无字.mp4'
  assert not path.exists()
  ff+=['-i',P/'配乐/花过虹桥-电影混音.wav','-filter_threads','2','-map','0:v:0','-map','1:a:0','-af','atrim=start_sample=3600000:end_sample=4320000,asetpts=PTS-STARTPTS,afade=t=in:d=0.081','-c:a','aac','-ar','48000','-b:a','288k','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p','-c:v','libx264','-preset','medium','-crf','10.5','-maxrate','57M','-bufsize','76M','-threads','3','-r','24','-g','24','-force_key_frames','1.75,4.541667,8.208333,10.375,11.5','-metadata','title=眼里有灯 · 去字底片','-metadata','comment=虹膜与口角的同帧对照。角色设定与演唱含 AI 合成。','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p','-movflags','+faststart',path]
 enc=sp.Popen(ff,stdin=Bk.stdout);Bk.stdout.close()
 assert [p.wait()for p in (A,Bk,enc)]==[0,0,0]
 assert int(sp.check_output(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',path]))==len(frames)
 print('底片完成',len(frames),path.stat().st_size,flush=True)
 if not test:
  dest=E/path.name;assert not dest.exists()
  sp.run(['cp','-c',path,dest],check=True)
if __name__=='__main__':main()
