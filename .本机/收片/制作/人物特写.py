"""重新剪出 26.5 秒《画里卖花人》。请把 02、03 两包的目录并排放好。
在 02 里执行 python3 制作/人物特写.py，另存新文件，原始素材不变。
两条街景原片每秒都拍了 30 帧。对照分段依次取街景、提篮人和卖花人。
"""
import sys,tempfile,datetime
from pathlib import Path
work=Path(__file__).resolve().parent.parent
src=work if (work/'对照/首版街道.mp4').is_file() else work.parent/'03-花过虹桥-人物建模与音乐制作'
if not (src/'制作/breakdown.py').exists():raise SystemExit('请将 03 包和 02 包解压到同一层。')
sys.path.insert(0,str(src/'制作'))
import breakdown as b

# 左上角的轨迹以原始 1920 × 1080 的像素为单位。两条视频用同一条轨迹。
def pair():
 args=b.source(src/'对照/首版街道.mp4')+b.source(src/'汴河一日/原机位-花摊.mp4')+b.title('街角')
 parts=[
 (0,18,1215,1080,'48+2*n','0',0),
 (26,30,486,432,'860+12.09*n-.76345*n*n+.022831*n*n*n','447+6.6382*n-.36162*n*n+.010241*n*n*n',0),
 (11,33,378,336,'460-8.5813*n+.189613*n*n-.0109425*n*n*n','517+3.1724*n-.149421*n*n+.006149*n*n*n',19)]
 graph=[]
 for channel in [0,1]:
  prefix='view'+str(channel)
  tags=['['+prefix+str(i)+']' for i in range(3)]
  graph+=['[%d:v]format=rgba,setsar=1,split=3'%channel+''.join(tags)]
  inputs=''
  for i,(start,count,w,h,x,y,hold) in enumerate(parts):
   name='['+prefix+'end'+str(i)+']'
   shot=tags[i]+f"trim=start_frame={start}:end_frame={start+count},settb=AVTB,setpts=N/(24*TB),fps=24,crop={w}:{h}:'{x}':'{y}',scale=1080:960:flags=lanczos+accurate_rnd:out_range=full,setsar=1"
   if hold:shot+=f',tpad=stop_mode=clone:stop={hold}'
   graph+=[shot+name]
   inputs+=name
  graph+=[inputs+'concat=n=3:v=1:a=0['+prefix+']']
 graph+=['[view0][view1]vstack=inputs=2:shortest=1[ab]','[ab][2:v]overlay=format=rgb']
 b.render(args,';'.join(graph),100,37,74)

def reveal():
 b.render(b.source(src/'成片/花娘-金线开妆.mp4'),'[0:v]setpts=PTS-STARTPTS,scale=1080:1920:in_color_matrix=bt709:out_range=full,format=rgba',144,194,0)

if __name__=='__main__':
 b.duo=pair
 b.reveal=reveal
 b.master=work/'成片/花过虹桥-竖屏-无歌词.mp4'
 b.name='画里卖花人-近看-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
 b.OUT=work/'成片'
 b.PL=work/'制作/人物篇题签'
 for label in ['一瞥','街角','素胎','上色','片尾']:
  assert (b.PL/(label+'.png')).is_file(),label
 with tempfile.TemporaryDirectory() as tmp:
  b.D=Path(tmp)
  b.main()
 print('已另存',b.OUT/(b.name+'.mp4'))
