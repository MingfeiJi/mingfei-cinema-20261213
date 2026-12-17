"""检查可编辑的循环片。音轨左右分别核对 15 秒，另取实际复开 Blender 渲出的画面对照。
在包内执行 python3 制作/环检.py，可以加「横屏」。先用 Blender 运行 制作/环剪.py -- 复开。
"""
from pathlib import Path
import sys,os,numpy as np,subprocess as sp,json,re,tempfile,hashlib,csv
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import 成环 as edit
M=edit.M;C=edit.C;F=edit.plate
wide=edit.wide;w,h=edit.width,edit.height
W,H=(256,144)if wide else(144,256)
T=edit.origin
title=edit.tag;film=C/(title+'.mp4')
def run(args):
 return sp.check_output(edit.ff+args)
def field(path):
 data=run(['-i',path,'-map','0:v','-vf',f'scale={W}:{H}:flags=area,format=gray','-threads','1','-f','rawvideo','-'])
 return np.frombuffer(data,'u1').reshape(-1,H,W).astype(np.float32)
def wave(q):
 data=run(['-i',q,'-map','0:a:0','-ac','2','-ar','48000','-threads','1','-f','f32le','-'])
 b=np.frombuffer(data,'<f4').reshape(-1,2)
 assert 720000<=len(b)<=721024,(q.name,len(b))
 return b[:720000].astype(float)
def sound(label,a,b):
 cor=[round(float(np.corrcoef(a[:,i],b[:,i])[0,1]),8)for i in (0,1)]
 err=np.sqrt(np.mean((a-b)**2,axis=0)).round(8).tolist()
 peak=float(np.max(np.abs(a[-1]-a[0])))
 assert min(cor)>.986 and max(err)<.016,(label,cor,err)
 assert peak<.082,peak
 return {'每声道样本':len(a),'左右相关系数':cor,'均方根误差':err,'尾首最大样值差':round(peak,7)}
def frames():
 edit.gate(film,360,True)
 tracks=edit.streams(film)
 pkt=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time,dts_time,duration_time,flags','-of','json',film])
 pk=json.loads(pkt)['packets']
 assert len(pk)==360
 for idx,q in enumerate(pk):
  assert abs(float(q['pts_time'])-idx/24.)<.00001 and abs(float(q['dts_time'])-idx/24.)<.00001 and abs(float(q['duration_time'])-1/24.)<.00001,idx
 for k in [0,42,116,256]:assert 'K'in pk[k]['flags'],(k,pk[k])
 with film.open('rb')as f:b=f.read(2**20)
 assert 0<b.find(b'moov')<b.find(b'mdat')
 with (F/'循环剪辑点.csv').open(encoding='utf-8-sig')as f:table=list(csv.reader(f))[1:]
 assert len(table)==360 and len(set(q[3]for q in table))==360
 pos=0;segments=[];actual=field(film)
 assert len(actual)==360
 for name,a,b in edit.plan:
  clip=F/(name+'.mp4');length=b-a+1
  edit.gate(clip,length)
  for j,num in enumerate(range(a,b+1)):assert table[pos+j][:3]==[str(pos+j),name,str(num)]
  assert np.array_equal(actual[pos:pos+length],field(clip))
  segments.append({'文件':clip.name,'首帧':pos,'帧数':length,'源帧':[a,b],'SHA256':edit.uid(clip)})
  pos+=length
 assert int(table[-1][2])+1==int(table[0][2])==105
 delta=np.mean(abs(actual-np.roll(actual,1,axis=0)),axis=(1,2))
 light=np.mean(actual,axis=(1,2));contrast=np.std(actual,axis=(1,2))
 cuts=[0,42,116,256]
 nums=lambda r:[round(float(t),4)for t in r]
 print('逐帧变化',min(delta),max(delta),'接缝和切镜',nums(delta[cuts]),'最低对比度',min(contrast),'亮度',min(light),max(light),flush=True)
 assert min(delta)>.016 and min(light)>12. and min(contrast)>8.5 and max(light)<245.
 assert delta[0]<max(23.,max(delta[1:7])*2.77,max(delta[-5:])*1.91),nums(delta[[359,0,1]])
 header={'文件':film.name,'SHA256':edit.uid(film),'字节':film.stat().st_size,'声道':tracks[1]['channels'],'原生画幅':[w,h],'色彩':tracks[0]['color_space'],'时长':float(tracks[0]['duration']),'帧数':len(actual),'帧率':24,'切点与接缝':{'首尾用到的源帧':[104,105],'画面切点从0计':cuts,'切点与前一帧灰度差':nums(delta[cuts]),'最小逐格差':round(float(min(delta)),4),'最暗帧平均灰度':round(float(min(light)),4)},'片段':segments}
 return header,actual
def voice(meta):
 src=wave(C/'灯市混音.wav')
 meta['影片混音']=sound('AAC',wave(film),src)
 meta['分轨还原']=sound('两轨重叠',wave(C/'演唱.wav')+wave(C/'倒影与过门.wav'),src)
 assert max(meta['分轨还原']['均方根误差'])<.000001
 levels=sp.run(['ffmpeg','-nostdin','-hide_banner','-i',film,'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,text=True,check=True).stderr.split('Summary:')[-1]
 l=float(re.search(r'I:\s*([-0-9.]+) LUFS',levels)[1]);p=float(re.search(r'Peak:\s*([-0-9.]+) dBFS',levels)[1])
 assert -16.7<l<-13.4 and p<-.95
 meta.update(响度LUFS=l,真峰值dBTP=p)
def timeline(meta,actual):
 q=json.loads((T/'环-时间线.json').read_text())
 assert q['工程SHA256']==edit.uid(C/q['文件名']) and q['声音轨']==2 and q['画面段']==4
 diffs=[]
 for n in q['回读帧']:
  path=T/('环-%04d.png'%n)
  a=field(path)[0];ref=actual[n-1]
  diffs.append(round(float(np.mean(abs(a-ref))),5))
 diff=np.abs(field(T/'环-有字.png')[0]-field(T/'环-0019.png')[0])
 print('复开取样',diffs,'歌词像素差',np.max(diff),np.count_nonzero(diff>8),flush=True)
 assert np.max(diff)>20 and np.count_nonzero(diff>8)>12
 assert max(diffs)<6.5 and len(diffs)==16
 q['复开画面平均灰度差']=diffs
 q['歌词开关验证']=True
 q['混合复核']=sound('Blender',wave(T/'环-听音.wav'),wave(C/'灯市混音.wav'))
 meta['剪辑复开']=q
def confirm(meta,check):
 with tempfile.TemporaryDirectory(dir=T,prefix='合片回读')as d:
  test=Path(d)/'检查.mp4'
  result=edit.combine(F,test,True)
  assert result==edit.decodehash(film)
  assert np.array_equal(field(test),check)
  meta['重剪画面SHA256']=result
  meta['重剪音轨']=sound('分轨合成',wave(test),wave(film))
def main():
 meta,check=frames()
 voice(meta)
 if '电影'in sys.argv:print('影片核对通过',meta['响度LUFS'],meta['真峰值dBTP']);return
 timeline(meta,check);confirm(meta,check)
 print('影片、时间线、重剪通过',meta['文件'],meta['字节'],meta['响度LUFS'],meta['真峰值dBTP'],flush=True)
 (T/'循环复核.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1))
if __name__=='__main__':main()
