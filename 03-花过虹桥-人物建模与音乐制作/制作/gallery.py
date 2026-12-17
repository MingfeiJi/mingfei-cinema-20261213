"""从真实场景画格输出选镜台，片场工程和剪辑包各有一份，可按镜号或歌词定位。"""
import os,sys,json,csv,subprocess as sp,shutil
from pathlib import Path
from score import H,cuts
from sampleset import picks
from sample import samples,resolve
D=H/'制作'
def table(d,kind):
 d.mkdir(exist_ok=True,parents=True)
 select=[dict([(k,v) for k,v in s.items() if k in ['slug','key','frames','start','cue','stage']]) for s in cuts.values()]
 text=(D/'选镜头.template').read_text().replace('@@DATA@@',json.dumps(select,ensure_ascii=False,separators=(',',':'))).replace('@@IS_SCENE@@','true' if kind=='片场' else 'false')
 (d/'选镜头.html').write_text(text)
def cue(i):
 return '%02d:%02d:%02d'%(i//1440,(i//24)%60,i%24)
def chart(folder):
 charts=folder/'镜头位置.csv'
 with charts.open('w',encoding='utf-8-sig',newline='') as h:
  w=csv.writer(h)
  w.writerow(['段名','布景','动作或歌词','起点（分秒帧）','终点不含（分秒帧）','时间线首帧（从 0 计）','时间线末帧（含）','帧数','48 kHz 起始采样点（从 0 计）','48 kHz 终点采样（不含）'])
  for s in cuts.values():
   a=s['start'];n=s['frames']
   w.writerow([s['slug'],s['stage'],s['cue'],cue(a),cue(a+n),a,a+n-1,n,a*2000,(a+n)*2000])
def make(quick):
 os.chdir(D)
 if not (H/'测试'/'lacquer').is_file():sp.run(['bash','build_film.sh'],check=True)
 stage=H/'测试'/'选镜验证' if quick else H/'片场'
 edit=H/'测试'/'选段验证' if quick else H/'剪辑'
 stills=stage/'样张';stills.mkdir(parents=True,exist_ok=True)
 skim=edit/'样张';skim.mkdir(parents=True,exist_ok=True)
 for upright in (False,True):
  os.environ.update(dict(STILLS='1',LAYOUT='5' if upright else '0',CLEAN='1'))
  jobs=[]
  for i,s in cuts.items():
   a=picks[i-1]
   root=H/('竖帧' if upright else '帧')/s['slug']
   if not (root/('%05d.png'%a)).exists():
    if not quick:raise ValueError(str(root)+' 需要先渲染第 '+str(a)+' 帧')
    a=round(s['frames']/2)
   resolve(i,a,upright)
   jobs.append((i,a))
  samples(jobs)
  for i,j in jobs:
   x=cuts[i]
   a=H/'测试'/'过片'/(('V' if upright else 'H')+'-%05d.jpg'%(x['start']+j-1))
   f=stills/(('竖' if upright else '横')+x['slug']+'.jpg')
   sp.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-threads','1','-i',str(a),'-filter_threads','1','-vf',('scale=594:1056:' if upright else 'scale=1056:594:')+'flags=lanczos','-frames:v','1','-q:v','2','-threads','1',str(f)],check=True)
   shutil.copy2(f,skim/f.name)
 for out,tag in [(stage,'片场'),(edit,'剪辑')]:
  table(out,tag);chart(out)
 if not quick:
  sp.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-i',str(H/'配乐'/'花过虹桥-电影混音.wav'),'-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',str(H/'配乐'/'同步试听.m4a')],check=True)
 print('目录与画面已保存',stage,edit,flush=True)
if __name__=='__main__':make('--draft' in sys.argv)

