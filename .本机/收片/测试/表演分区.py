"""把改过口角的区域按原摄影机重新采样。光圈、快门、灯、演员动画都继承正式工程。
读出每个被修正的形态键顶点，计算左右颊在相机上的投影。画外和没有发音的画面直接复用。"""
from pathlib import Path
import sys,time,os,json,bpy,numpy as np,struct,math
T=Path(__file__).resolve().parent;P=T.parent;D=T/'柔颊'
sys.path[:0]=[str(P/'制作'),str(T)]
from 补拍 import jobs
from lens import use_gpu
def vectors(data):
 q=np.empty(len(data)*3,dtype='f');data.foreach_get('co',q);return q.reshape(-1,3)
def openit(p,vert):
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 name='竖屏' if vert else '横屏';s=next(q for q in bpy.data.scenes if q.name.endswith('  ·  '+name))
 bpy.context.window.scene=s
 o=next(q for q in s.objects if '面部连续曲面' in q.name and q.data.shape_keys and '圆唇' in q.data.shape_keys.key_blocks)
 return s,o
def region(x,w,h,f,k):
 low=x.min(0);high=x.max(0)
 # 深景移焦和动作虚影超出顶点中心的余量，另留约 30 个像素的滤光边。
 d=max(w,h)/1920.
 pad=int(d*(50 if k==26 and f>=45 else 26))
 x0,y0=[int(a)-pad for a in low];x1,y1=[math.ceil(a)+pad for a in high]
 if x1<1 or y1<1 or x0>w-1 or y0>h-1:return None
 width=math.ceil(19*d)
 l,t,r,b=max(0,x0-width),max(0,y0-width),min(w,x1+width),min(h,y1+width)
 return (l,t,r,b,0 if l==0 else width,0 if t==0 else width,0 if r==w else width,0 if b==h else width)
def main(arg,proof):
 mode=arg[:2];k=int(arg[2:]);vert=mode=='竖屏'
 job=next(q for q in jobs(mode) if q['key']==k)
 if k in (25,5):raise ValueError('这一镜已整场重拍')
 st=D/'新灯'/arg;st.mkdir(parents=True,exist_ok=True)
 s,o=openit(D/'恢复'/job['scene'],vert)
 before=[vectors(o.data.shape_keys.key_blocks[k].data) for k in ('启唇','圆唇')]
 del o,s
 s,o=openit(P/job['scene'],vert);assert o.data.get('柔颊')
 keys=o.data.shape_keys.key_blocks
 diffs=[vectors(keys[n].data)-old for old,n in zip(before,('启唇','圆唇'))]
 delta=np.maximum(*[np.linalg.norm(a,axis=1)for a in diffs]);ids=np.where(delta>.0000009)[0]
 print(arg,o.name,len(ids),'位移',delta.max(),flush=True)
 assert 1150<len(ids)<3900 and delta.max()<.00083
 base=vectors(keys[0].data)[ids];offsets={v.name:vectors(v.data)[ids]-base for v in list(keys)[1:]}
 w,h=job.get('size',[1080,1920] if vert else [1920,1080])
 r=s.render;cy=s.cycles;gpu=use_gpu(s,True)
 cy.samples=job['samples'];cy.use_animated_seed=False;cy.use_adaptive_sampling=True
 cy.adaptive_min_samples=job['min_samples'];cy.adaptive_threshold=job['threshold'];cy.use_denoising=True
 r.use_persistent_data=True;r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100
 r.use_motion_blur=True;r.motion_blur_shutter=job['blur']
 r.use_border=True;r.use_crop_to_border=False
 r.image_settings.file_format='PNG';r.image_settings.compression=28;r.image_settings.color_depth='8';r.image_settings.color_mode='RGB'
 shots={}
 for f in job['frames']:
  s.frame_set(f);bpy.context.view_layer.update()
  power=np.linalg.norm(diffs[0][ids]*keys['启唇'].value+diffs[1][ids]*keys['圆唇'].value,axis=1).max()
  pts=base.copy()
  for name,off in offsets.items():pts+=keys[name].value*off
  cam=s.camera;deps=bpy.context.evaluated_depsgraph_get()
  M=cam.calc_matrix_camera(deps,x=w,y=h,scale_x=1.,scale_y=1.)@cam.matrix_world.inverted()@o.matrix_world
  lin=np.c_[pts,np.ones(len(pts))]@np.array(M).T
  assert np.min(lin[:,3])>0
  a=lin[:,:2]/lin[:,3:4]
  pixels=(a*[.5,-.5]+[.5,.5])*[w,h]
  rect=region(pixels,w,h,f,k)
  if power<.0000015:rect=None
  shots[f]=dict(region=rect,displacement=round(float(power)*1000,5),lip=round(keys['启唇'].value,5),round=round(keys['圆唇'].value,5),size=[w,h])
 (st/'取景.json').write_text(json.dumps(shots,ensure_ascii=False,indent=1))
 print('区域',arg,len(shots),len([v for v in shots.values() if v['region']]),'GPU',gpu,flush=True)
 if '准备'in sys.argv:return
 if proof:seq=[n for n in ([28,43,52]if k==26 else [23])if n in shots]
 else:seq=list(shots)
 for f in seq:
  spec=shots[f];rect=spec['region']
  if not rect:continue
  file=st/('%05d.png'%f)
  if file.is_file():continue
  x,y,z,b=rect[:4]
  begin=time.monotonic();s.frame_set(f)
  r.border_min_x=max(0,x-24)/w;r.border_max_x=min(w,z+24)/w
  r.border_min_y=1.-min(h,b+24)/h;r.border_max_y=1.-max(0,y-24)/h
  temp=st/('_'+file.name);r.filepath=str(temp)
  bpy.ops.render.render(write_still=True)
  with temp.open('rb')as v:
   a=v.read(24);assert struct.unpack('>II',a[16:24])==(w,h)
  assert temp.stat().st_size>1100
  temp.replace(file)
  print('实拍',arg,f,rect[:4],round(time.monotonic()-begin,2),flush=True)
if __name__=='__main__':
 for label in sys.argv[sys.argv.index('--')+1:]:
  if label.endswith(('24','26')):main(label,'试拍'in sys.argv)
