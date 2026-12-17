"""将横、竖摄影机装入同一个镜头工程，演员、表情、光源、道具及灯光动画共享。
同一工程的两个场景分别保存相机、分辨率与采样设置。未改变单机位制作底稿。
"""
from pathlib import Path
import os,sys,json,csv,math,bpy
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from score import H,cuts
from phone import camera,sizeat,keys
from lens import publish
target=H/'片场'/'镜头'
dst=H/'核验'
def queue(name):
 return {d['key']:d for d in json.loads((H/'镜头'/(name+'.json')).read_text())}
q=queue('出图队列');v=queue('竖幅队列')
def capture(s,j):
 r=s.render;c=s.cycles
 r.resolution_percentage=100
 c.samples=j['samples'];c.adaptive_min_samples=j.get('min_samples',max(3,min(9,c.samples//2)))
 c.use_adaptive_sampling=True;c.adaptive_threshold=j.get('threshold',.062)
 c.use_animated_seed=False
 r.use_persistent_data=not any('虹膜与瞳孔' in obj.name for obj in s.objects)
 r.use_motion_blur=True;r.motion_blur_shutter=j['blur']
 r.image_settings.compression=55;r.fps=24
 r.filepath='//'+('竖幅/' if r.resolution_y>r.resolution_x else '横幅/')+cuts[j['key']]['slug']+'-'
def snapshot(s):
 c=s.camera;d=c.data
 return [*sum([list(a) for a in c.matrix_world],[]),d.lens,d.sensor_width,d.shift_x,d.shift_y,d.dof.focus_distance]
def points(s,frames):
 if bpy.context.window.scene!=s:bpy.context.window.scene=s
 out=[]
 for z in frames:
  s.frame_set(z);out.append(snapshot(s))
 s.frame_set(1)
 return out
def augment(i,branch=True):
 k=cuts[i];out=target/(k['slug']+'.blend')
 input=H/k['scene']
 if out.resolve()==input.resolve():raise RuntimeError('双机位工程另存，请使用原始制作目录。')
 bpy.ops.wm.open_mainfile(filepath=str(input),load_ui=False,use_scripts=False)
 sc=bpy.context.scene
 sc.name=k['slug']+'  ·  横屏'
 frames=sorted(set([1,k['frames']//4,k['frames']//2,k['frames']*3//4,k['frames']]))
 base=points(sc,frames)
 assert min(x[-4] for x in base)==max(x[-4] for x in base)
 if branch:
  portrait=sc.copy();portrait.use_fake_user=True;sc.use_fake_user=True;portrait.name=k['slug']+'  ·  竖屏'
  c=sc.camera.copy();c.name='竖屏 · '+sc.camera.name;c.data=sc.camera.data.copy()
  c.data.name='竖屏 · '+sc.camera.data.name
  if c.data.animation_data and c.data.animation_data.action:
   c.data.animation_data.action=c.data.animation_data.action.copy()
  portrait.collection.objects.link(c);portrait.camera=c
  for tag in portrait.timeline_markers:
   if tag.camera==sc.camera:tag.camera=c
  assert portrait.camera!=sc.camera and c.data!=sc.camera.data
  camera(portrait,i);capture(portrait,v[i]);capture(sc,q[i])
  for s in [portrait,sc]:
   s['画幅切换']='右上角场景菜单选横屏或竖屏。两个场景的演员与布景是同一份数据，摄影机独立。'
   s['镜头提示']=k['cue']
   s['剪辑位置']='原片 '+str(k['start'])+' 至 '+str(k['start']+k['frames']-1)+' 帧，首帧为 0。'
  bpy.context.window.scene=sc;sc.frame_set(1);portrait.frame_set(1)
  target.mkdir(exist_ok=True,parents=True);publish(out,sc)
 bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=True,use_scripts=False)
 print('场景',bpy.data.scenes.keys(),flush=True)
 assert len(bpy.data.scenes)==2
 h=next(x for x in bpy.data.scenes if '横屏' in x.name);u=next(x for x in bpy.data.scenes if '竖屏' in x.name)
 assert (h.render.resolution_x,h.render.resolution_y)==(1920,1080)
 assert (u.render.resolution_x,u.render.resolution_y)==(1080,1920)
 assert (h.frame_end,u.frame_end)==(k['frames'],k['frames'])
 assert all(x.packed_file for x in bpy.data.images if x.type=='IMAGE' and x.source=='FILE')
 assert h.camera.data!=u.camera.data
 assert len(set(h.objects)&set(u.objects))>=len(h.objects)-1
 horiz=points(h,frames)
 vert=points(u,frames)
 expected=[]
 for t,src in zip(frames,base):
  cx,cy,span=sizeat(keys[i],(t-1)/(k['frames']-1))
  expected.append(src[:-4]+[src[-4]*span,(cx-.5)/span,(.5-cy)*.5625/span,src[-1]])
 def deviation(obs,exp):return max(abs(a-b) for u0,v0 in zip(obs,exp) for a,b in zip(u0,v0))
 dh=deviation(horiz,base);dv=deviation(vert,expected)
 print('校对',i,h.name,u.name,'差值',dh,dv,len(h.objects),len(u.objects),len(bpy.data.images),flush=True)
 if dv>=.0005:
  print('不符',[[k,j,round(a,4),round(b,4)] for k,(va,vb) in enumerate(zip(vert,expected)) for j,(a,b) in enumerate(zip(va,vb)) if abs(a-b)>=.0005][:12],flush=True)
 assert dh<.0005 and dv<.0005,(i,dh,dv)
 return [i,k['slug'],k['frames'],len(frames),h.name,u.name,h.cycles.samples,u.cycles.samples,len(bpy.data.images),round(dh,7),round(dv,7),out.stat().st_size]
if __name__=='__main__':
 sel=sys.argv[sys.argv.index('--')+1]
 selection=list(cuts.keys()) if sel=='all' else list(map(int,sel.split(',')))
 rows=[augment(i,not os.getenv('ONLY_CHECK')) for i in selection]
 if len(selection)==27:
  dst.mkdir(exist_ok=True,parents=True)
  with (dst/'摄影机检查.csv').open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.writer(f)
   w.writerow(['序号','镜头','帧数','比对位置数','横屏场景','竖屏场景','横屏采样','竖屏采样','场景图像数','横屏误差上限','竖屏误差上限','文件字节'])
   w.writerows(rows)

