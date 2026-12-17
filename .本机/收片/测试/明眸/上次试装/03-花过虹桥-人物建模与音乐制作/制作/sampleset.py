"""取片场索引和剪辑台所用的关键帧。索引上的图来自成片摄影机。"""
from score import H,cuts
import os,sys,json
from pathlib import Path
picks=[38,46,46,39,79,28,34,36,38,30,44,36,30,14,45,42,60,38,33,30,37,70,41,34,44,40,42]
def plans():
 for v in [True,False]:
  mode='竖' if v else '横'
  src=H/'镜头'/('竖幅队列.json' if v else '出图队列.json')
  queue={q['key']:q for q in json.loads(src.read_text())}
  jobs=[]
  for i in [23,26,22,17,18,25,21,16,3,13,20,19,24,12,14,15,27,1,2,5,9,8,7,6,4,10,11]:
   k=cuts[i];place=('竖帧/' if v else '帧/')+k['slug']
   frame=picks[i-1]
   if (H/place/('%05d.png'%frame)).is_file():continue
   job=queue[i].copy()
   job.update(dict(frames=[frame],folder=place if v else '测试/先行画格/'+k['slug']))
   jobs.append(job)
  (H/'测试'/('取景'+mode+'.json')).write_text(json.dumps(jobs,ensure_ascii=False,indent=1))
  print(mode,len(jobs))
def release():
 # 对于仍然未渲染的远期镜头，保留本次以正式采样率绘制的关键帧。
 for i,s in cuts.items():
  n='%05d.png'%picks[i-1]
  src=H/'测试'/'先行画格'/s['slug']/n
  if not src.exists():continue
  target=H/s['folder']/n
  if target.exists() or target.with_name('_'+n).exists():continue
  assert src.stat().st_size>10000
  with src.open('rb') as t:
   buf=t.read(24)
   assert int.from_bytes(buf[16:20],'big')==1920 and int.from_bytes(buf[20:24],'big')==1080
  target.parent.mkdir(exist_ok=True)
  os.link(src,target)
  print('已纳入',s['slug'],n,flush=True)
if __name__=='__main__':
 if '--release' in sys.argv:release()
 else:plans()

