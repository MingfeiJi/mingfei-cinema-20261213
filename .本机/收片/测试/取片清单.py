"""从实物文件生成发布和录制工作台都能用的取片清单。各包内相对路径，避免本机用户名。"""
from pathlib import Path
import json,subprocess as sp,sys,hashlib,os
from 打包 import H,names,take
sys.path.insert(0,str(H/'制作'))
from score import cuts
from teaser import outline
from verses import lines
from mediaaudit import specs
from collections import Counter
base=H/'发布'
rows=[
 ('花过虹桥-十五秒竖屏','手机先导片','竖屏封面'),
 ('花过虹桥-十五秒横屏','横屏先导片','横屏封面'),
 ('花过虹桥-十五秒横屏-4K','大屏先导片','横屏封面'),
 ('花过虹桥','横屏 MV','横屏封面'),
 ('花过虹桥-竖屏','竖屏 MV','竖屏封面'),
 ('花过虹桥-竖屏副歌','副歌片段','副歌封面'),
 ('花娘-从首版到银幕','人物建模前后','人物封面'),
 ('汴河一日-人物重制','汴河一日完整实机录制',''),
 ('从汴河到星海-人物重制','三项合辑',''),
 ('花娘-金线开妆','材质展示',''),
 ('花娘-转身赠花','表演试镜',''),
 ('花过虹桥-无歌词','横屏无歌词母版',''),
 ('花过虹桥-竖屏-无歌词','竖屏无歌词母版','')]
latest={q[0]:q[1:] for q in specs}
latest['花过虹桥-十五秒横屏-4K']=(360,24,2)
avail='--partial'in sys.argv
def sha(src):
 h=hashlib.sha256()
 with src.open('rb') as f:
  for v in iter(lambda:f.read(2**20),b''):h.update(v)
 return h.hexdigest()
def media():
 r=[]
 for name,use,cover in rows:
  source=H/'成片'/(name+'.mp4')
  if not source.is_file() and avail:continue
  info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(source)]))['streams']
  v,a=info
  frames,fps,portrait=latest[name]
  assert (v['width'],v['height'])==((3840,2160) if portrait==2 else ((1080,1920) if portrait else (1920,1080)))
  assert int(v['nb_frames'])==frames and v['r_frame_rate']==f'{fps}/1'
  assert a['channels']==2 and a['sample_rate']=='48000'
  assert abs(float(a['duration'])-frames/fps)<.029
  kit='02' if '无歌词' in name else '01'
  link=str(source.relative_to(H))
  if name=='汴河一日-人物重制':
   link='汴河一日/preview.mp4'
   assert sha(source)==sha(H/link)
  el=dict(usage=use,kit=kit,file=link,frames=frames,fps=fps,width=v['width'],height=v['height'],duration=frames/fps,size=source.stat().st_size,sha256=sha(source))
  if cover:
   art='发布/'+cover+'.jpg'
   assert (H/art).is_file()
   el['cover']=art
  subname=name.replace('-无歌词','').replace('-4K','')+'.srt'
  if (H/'成片'/subname).is_file():el['srt']='成片/'+subname
  if '从汴河到星海' in name:el['credit']='保留钢琴采样署名和许可，详见「发布文案.txt」。'
  r.append(el)
 return r
def table():
 m={'title':'花过虹桥','version':2,'packs':{str(i).zfill(2):names[i] for i in names},
    'usage':'按 kit 在解压后的对应包中找文件。无歌词版仍有歌声与片名字样。横竖镜头均为独立摄影机，文件时间轴从 0 开始，末帧不计入。发布时保留创作说明和署名。',
    'files':media(),'edit':{'fps':24,'in':0,'out':2160,'audioSampleRate':48000,'samplesPerFrame':2000,'kit':'02',
    'musicAndVoice':'配乐/剪辑分轨/1-歌与器乐.wav','effectsOnly':'配乐/花过虹桥-环境与动作.wav','tracks':['配乐/剪辑分轨/'+f.name for f in sorted((H/'配乐'/'剪辑分轨').glob('*.wav'))],
    'chooser':'剪辑/选镜头.html','landscapeProject':'剪辑/花过虹桥-横屏剪辑.blend','portraitProject':'剪辑/花过虹桥-竖屏剪辑.blend'},
    'shots':[], 'spot':[],'lyrics':[dict(fromSec=a,toSec=b,text=t) for a,b,t in lines]}
 m['capture']={'kit':'01','room':'放映室.html','turntable':'群像/index.html','street':'汴河一日/index.html','copy':'发布/发布文案.txt',
   'directions':'浏览器打开转台，数字 1 至 4 换人，C 看花娘两种材质，H 隐藏操作栏，空格旋转。也可按编号导入各组图片，每组均可无缝接回第 0 帧。街道按 5 近看花摊，6 回街角。',
   'angles':{'numbering':'000.jpg 至 095.jpg','frames':96,'degreesPerFrame':3.75,'folders':['群像/角度/'+k for k in ('花娘','素胎','罗娘','茶娘','船工')]},
   'beforeAfter':{'viewer':'对照/街角.html','stack':'对照/街角同帧.mp4','presets':['?focus=flower','?focus=basket','?clean=1&run=1'],'record':'上半屏首版，下半屏重制。首帧对应原片 7.4 秒。网页中 B 并排，H 隐藏界面，R 从头播放金线过渡，方向键逐帧。','pairs':[],'comparison':'对照/花摊原机位-首版与重制.jpg','cue':'同一机位，头尾对齐到第一个画格。两条视频的帧率都是每秒 30 帧，时长 4.3 秒。'},
   'stills':['设定/01-花娘-头部三视图.png','设定/02-花娘-全身三视图.png','定妆/花娘-面部.png','定妆/花娘-全身.png','定妆/花娘-泥塑.png','定妆/同棚四人.png','发布/花瓣落水与灯市.jpg'],
   'screenCues':[dict(tip=tip,player=f'放映室.html?film={i}&t={a}') for tip,i,a in [
   ('新版街角','walk',8.83),('花娘叫卖','mv',15.25),('两声敲船','mv',42.38),('穿桥','mv',51.1),('落水','mv',62.83),('灯市','mobile',69.45),('赠花','mv',83.3),('4K 睫毛和眼神光','uhd',0.16),('4K 虹桥灯市','uhd',7.68),('素胎上妆','gold',3.26),('人物前后','make',1.72),('三项短片合辑','reel',0.0)]
   ]}
 cap=m['capture']
 cap['beforeAfter']['stackSha256']=sha(H/cap['beforeAfter']['stack'])
 for what,z in [('before','对照/首版街道.mp4'),('after','汴河一日/原机位-花摊.mp4')]:
  src=H/z
  ar=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',str(src)]))['streams'][0]
  assert (int(ar['nb_frames']),int(ar['width']),int(ar['height']),ar['r_frame_rate'])==(129,1920,1080,'30/1')
  cap['beforeAfter']['pairs'].append(dict(state=what,file=z,frames=129,fps=30,width=1920,height=1080,sha256=sha(src)))
 for sub in cap['angles']['folders']:assert all((H/sub/('%03d.jpg'%n)).is_file() for n in range(96))
 m['narration']={'usage':'解说底片有自制拟音，未加歌唱、字幕或片名。如需换成独立 WAV，请先静音 MP4 里的音轨。SRT 是可选的旁白文案，没有配音。','kit':'02','files':{},'fps':24,'in':0,'out':360}
 for what,obj in [('landscape','剪辑/配解说/十五秒-横屏-配解说.mp4'),('portrait','剪辑/配解说/十五秒-竖屏-配解说.mp4'),('ambience','配乐/十五秒-桥下拟音.wav'),('sampleText','剪辑/配解说/十五秒-旁白示例.srt'),('editList','剪辑/配解说/十五秒-剪点.csv')]:
  path=H/obj
  if not path.is_file() and avail:continue
  m['narration']['files'][what]={'file':obj,'sha256':sha(path),'size':path.stat().st_size}
 assert len(m['edit']['tracks'])==4
 assert all((H/p).is_file() for p in m['edit']['tracks'])
 for i,d in cuts.items():
  j=d['start'];e=j+d['frames'];slug=d['slug']
  q=dict(shot=i,title=slug,fromFrame=j,untilFrame=e,cue=d['cue'],stage=d['stage'],wide='剪辑/横屏镜头/'+slug+'.mp4',tall='剪辑/竖屏镜头/'+slug+'.mp4',scene04=d['scene'])
  if not avail:assert all((H/q[k]).is_file() for k in ('wide','tall')) and (H/'片场'/q['scene04']).is_file()
  m['shots'].append(q)
 for z,(start,i,f) in enumerate(outline):
  end=outline[z+1][0] if z+1<len(outline) else 360
  j=cuts[i]['start']+f-1
  m['spot'].append(dict(fromFrame=start,untilFrame=end,shot=i,sourceFromFrame=j,sourceUntilFrame=j+end-start))
 assert m['shots'][-1]['untilFrame']==2160 and m['spot'][-1]['untilFrame']==360
 if not avail and (H/'验收.md').is_file():
  packages=[{},take(1),take(2)]
  assert len(m['files'])==len(latest)
  for item in m['narration']['files'].values():assert item['file'] in packages[2]
  for f in cap['stills']+[cap[k] for k in ('room','turntable','street','copy')]+[v['file'] for v in cap['beforeAfter']['pairs']]+[cap['beforeAfter'][s] for s in ('viewer','stack','comparison')]:assert f in packages[1],f
  for sub in cap['angles']['folders']:assert all(sub+'/%.3d.jpg'%n in packages[1] for n in range(96))
  for i in m['files']:
   assert i['file'] in packages[int(i['kit'])]
   if 'srt' in i:assert i['srt'] in packages[int(i['kit'])]
  for v in ['musicAndVoice','effectsOnly','chooser','landscapeProject','portraitProject']:
   assert m['edit'][v] in packages[2],v
 save=(H/'测试' if avail else base)/'取片清单.json'
 save.write_text(json.dumps(m,ensure_ascii=False,indent=2))
 print(save,len(m['files']),len(m['shots']),len(m['spot']))
if __name__=='__main__':table()
