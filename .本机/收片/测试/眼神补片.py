"""从双摄影机的原始场景精确计算双眼在成片上的位置，沿用原灯位、动作、快门，在周围留出滤光区。每次重建材质缓存。"""
import bpy,os,sys,time,json,math,struct
from pathlib import Path
T=Path(__file__).resolve().parent;P=T.parent;D=T/'明眸'
sys.path[:0]=[str(P/'制作'),str(T)]
from score import cuts
from lens import use_gpu
def job_for(label):
 mode,k=label[:2],int(label[2:]);vert=mode=='竖屏'
 item=next(e for e in json.loads((P/'镜头'/('竖幅队列.json' if vert else '出图队列.json')).read_text())if e['key']==k)
 job=cuts[k].copy();job.update(item);job['scene']='片场/'+cuts[k]['scene']
 return job
def prepare(label,nums):
 mode=label[:2];job=job_for(label);t=D/'眼光'/label;t.mkdir(parents=True,exist_ok=True)
 bpy.ops.wm.open_mainfile(filepath=str(P/job['scene']),load_ui=False,use_scripts=False)
 sc=next(o for o in bpy.data.scenes if o.name.endswith('  ·  '+mode));bpy.context.window.scene=sc
 w,h=[1080,1920]if mode=='竖屏'else [1920,1080]
 r=sc.render;c=sc.cycles;gpu=use_gpu(sc,True)
 c.samples=max(job['samples'],20);c.use_animated_seed=False;c.use_adaptive_sampling=True
 c.adaptive_min_samples=max(job.get('min_samples',6),8);c.adaptive_threshold=min(.055,job.get('threshold',.062));c.use_denoising=True
 r.use_persistent_data=False;r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100
 r.use_motion_blur=True;r.motion_blur_shutter=job['blur'];r.use_border=True;r.use_crop_to_border=False
 r.image_settings.file_format='PNG';r.image_settings.compression=28;r.image_settings.color_depth='8';r.image_settings.color_mode='RGB'
 coords=json.loads((T/('眼与口-'+label+'.json')).read_text())
 groups=json.loads((D/('群像-'+label+'.json')).read_text()) if label.endswith('08') else {}
 shots={}
 for n,d in coords.items():
  a=d['eyes'];pad=48
  if groups:
   a=[(max(x,0),max(y,0),min(l,1),min(b,1)) for who in ['花娘','罗娘']for x,y,l,b in groups[n][who] if 0<l and x<1 and 0<b and y<1]
   assert len(a)>=2
  x=max(0,int(w*min(v[0] for v in a))-pad);y=max(0,int(h*min(v[1] for v in a))-pad)
  z=min(w,math.ceil(w*max(v[2] for v in a))+pad);b=min(h,math.ceil(h*max(v[3] for v in a))+pad)
  rect=[x,y,z,b,0 if x==0 else 18,0 if y==0 else 18,0 if z==w else 18,0 if b==h else 18]
  shots[n]=dict(region=rect,size=[w,h],folder=job['folder'])
 (t/'取景.json').write_text(json.dumps(shots,ensure_ascii=False,indent=1))
 print('场景',label,nums,gpu,flush=True)
 for f in nums:
  dest=t/('%05d.png'%f)
  if dest.exists():continue
  rect=shots[str(f)]['region'];x,y,z,b=rect[:4];assert z>x and b>y
  start=time.monotonic();sc.frame_set(f);bpy.context.view_layer.update()
  r.border_min_x=max(0,x-33)/w;r.border_max_x=min(w,z+33)/w
  r.border_min_y=1.-min(h,b+33)/h;r.border_max_y=1.-max(0,y-33)/h
  temp=t/('_'+dest.name);r.filepath=str(temp)
  bpy.ops.render.render(write_still=True)
  with temp.open('rb')as v:assert struct.unpack('>II',v.read(24)[16:24])==(w,h)
  assert temp.stat().st_size>1900
  temp.replace(dest)
  print('计时',label,f,tuple(rect[:4]),round(time.monotonic()-start,3),flush=True)
if __name__=='__main__':
 for choice in sys.argv[sys.argv.index('--')+1:]:
  lab,part=choice.split(':');q=[]
  for seq in part.split(','):
   lim=list(map(int,seq.split('-')));q.extend(range(lim[0],lim[-1]+1))
  prepare(lab,q)
