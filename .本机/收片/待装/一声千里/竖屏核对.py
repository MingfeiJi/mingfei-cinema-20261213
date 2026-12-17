"""竖屏联映版，逐帧与竖幅的三种片源对位，复核亮键、回光、声音和导出规格。"""
from 竖屏出片 import check,here,material
from 核对 import audio,delta,sha
from pathlib import Path
import subprocess as sp,numpy as np,re,json,sys,csv
def shots(src,count):
 cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',src,'-filter_threads','1','-vf','scale=144:256:flags=area,format=gray','-an','-f','rawvideo','pipe:1']
 im=np.frombuffer(sp.check_output(cmd),np.uint8).reshape(-1,256,144)
 assert len(im)==count
 return im
def signal(f):
 return sp.check_output(['ffmpeg','-nostdin','-v','error','-i',f,'-vn','-c:a','copy','-f','hash','-hash','SHA256','-']).decode().strip()
def audit():
 vpath=here/'一声千里-竖屏.mp4'
 meta=check(vpath,936)
 v,a=meta['streams']
 assert v['color_space']==v['color_primaries']==v['color_transfer']=='bt709'
 assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and a['codec_name']=='aac' and a['sample_rate']=='48000' and a['channels']==2
 assert 'Alexander Holm' in str(meta['format']['tags']) and 'CC BY 3.0' in str(meta['format']['tags'])
 with vpath.open('rb') as f:
  head=f.read(2**20);assert 0<head.index(b'moov')<head.index(b'mdat')
 y=shots(vpath,936)
 d=delta(y)
 assert y[:923].max((1,2)).min()>10 and d[354:437].min()>0 and d[850:919].min()>0
 assert y[872:911,100:131,26:114].max()>210
 mats=[shots(k,n) for k,n in zip(material(),[360,200,276])]
 err=np.full(936,np.nan)
 for at,l,index,pos in [(0,156,0,0),(156,200,1,0),(420,276,2,0),(696,151,0,156)]:
  err[at:at+l]=np.mean(abs(y[at:at+l].astype('i2')-mats[index][pos:pos+l]),(1,2))
 # 440–441 之间粒子已退去，442 起镜头的变焦冲击已开始。558 之后同样留给下一次变焦。
 stable=[(2,142),(167,326),(440,442),(463,490),(525,558),(599,683),(712,837)]
 peak=[[start,stop,round(float(np.mean(err[start:stop])),5),round(float(np.max(err[start:stop])),5)] for start,stop in stable]
 print('独立取景的源画面比对',peak,flush=True)
 assert max(p[-1] for p in peak)<3.6
 # 第三处已经接入月亮特效。在进入特效之前的冰环画面和加入特效的联映成片中各测一次。
 light=[]
 for k,x,y0 in [(653,.341,.765),(665,.50,.681),(692,.678,.502)]:
  xx=round(x*144);yy=round(y0*256)
  gains=[]
  for movie,at in ((mats[2],k-420),(y,k)):
   pair=movie[at-5:at+3,yy-2:yy+3,xx-2:xx+3]
   a=int(pair[-3:].max());b=int(pair[:3].max())
   gains.append(a-b)
  light.append([k,xx,yy]+gains)
 print('竖向回光',light,flush=True)
 assert all(z[3]>8 and z[4]>6 for z in light)
 # 在 13 个琴键位置核对出现的金色或朱红色反光。
 table=json.loads((here/'素材/竖屏琴键.json').read_text())
 cropped=sp.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-threads','2','-ss','6.5','-i',vpath,'-frames:v','200','-filter_threads','1','-an','-vf','crop=1080:260:0:1248,scale=270:65:flags=area,format=rgb24','-f','rawvideo','pipe:1'])
 band=np.frombuffer(cropped,'u1').reshape(200,65,270,3)
 hues=[]
 for j,(t,m,index,key) in enumerate(table):
  start=round(t*24)
  at=int(key/4)
  image=band[start+2:start+5,7:41,at-5:at+6].astype('i2')
  image=image.mean((1,2))
  red=(j<3 or j==10)
  diff=(image[:,0]-image[:,2])
  intensity=float(diff.max())
  hue=float((image[:,0]-image[:,1]).mean())
  hues.append([156+start,m,index,at,round(intensity,2),round(hue,2),red])
 print('键光',hues,flush=True)
 assert len(hues)==13
 assert min(z[4] for z in hues)>29
 assert min(z[5] for z in hues if z[-1])>max(z[5] for z in hues if not z[-1])
 a=audio(vpath);b=audio(here/'声音/一声千里.wav')
 assert len(b)==1872000 and abs(len(b)-len(a))<1024
 co=[round(float(np.corrcoef(a[:len(b),j],b[:,j])[0,1]),7) for j in (0,1)]
 assert min(co)>.99
 msg=sp.run(['ffmpeg','-nostdin','-nostats','-threads','1','-i',vpath,'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True,text=True).stderr.split('Summary:')[-1]
 lufs=float(re.search(r'I:\s*([-0-9.]+) LUFS',msg)[1]);top=float(re.search(r'Peak:\s*([-0-9.]+) dBFS',msg)[1])
 assert -17<lufs<-13 and top<-.25
 horizontal=here/'一声千里-4K.mp4'
 if horizontal.exists():assert signal(horizontal)==signal(vpath)
 with (here/'竖屏逐帧.csv').open('w',encoding='utf-8-sig',newline='') as out:
  c=csv.writer(out);c.writerow(['帧（从零起）','秒','平均亮度','与上一帧平均差','与源画面平均差（含特效）'])
  for j,r in enumerate(y):
   c.writerow([j,round(j/24,5),round(r.mean(),6),'' if j==0 else round(d[j-1],6),'' if np.isnan(err[j]) else round(err[j],6)])
 result=dict(文件=vpath.name,宽=1080,高=1920,画格=936,每秒帧数=24,秒=39,LUFS=lufs,dBTP=top,完整解码=True,相邻相同帧=int(np.sum(d==0)),未叠特效比对帧数=sum(b-a for a,b in stable),分段对位=peak,琴键位置颜色=hues,冰环三处回光=light,音频左右声道与母带相关度=co,音频流=signal(vpath),校验和=sha(vpath))
 (here/'竖屏核对.json').write_text(json.dumps(result,ensure_ascii=False,indent=1))
 print('通过',vpath.name,lufs,top,co,flush=True)
if __name__=='__main__':audit()
