"""按 3.75° 间隔为离线转台拍摄真实模型，颜色与素胎共用镜位。只读 .blend 文件。
bash 制作/batch.sh turn.py 小样
bash 制作/batch.sh turn.py 全部
bash 制作/batch.sh turn.py 花娘 素胎
"""
import os,sys,math,time,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stage import *
names=['花娘','罗娘','茶娘','船工','素胎']
def choose(name):
 clay=name=='素胎';actor='花娘' if clay else name
 n=names.index(actor)
 path=H/'Blender'/'汴河人物-四人转台.blend'
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 s=bpy.context.scene;s.frame_set(1)
 root=bpy.data.objects[actor+' | 站位'];root.animation_data_clear()
 root.location.x=0
 h=next(o for o in s.objects if o.type=='CAMERA' and actor+'的面部' in o.name).location.z-.034
 tau=mat('白瓷',0xc7bab1,.619,.229)
 visible=[]
 for o in list(s.objects):
  if o.type=='LIGHT':o.hide_render=True
  if o.type!='MESH':continue
  parent=o
  while parent.parent:parent=parent.parent
  if parent!=root:
   o.hide_render=True
   continue
  visible.append(o)
  if clay:o.data.materials[0]=tau
 assert len(visible)>22
 print('ACTOR',name,'height',h,'parts',len(visible),flush=True)
 # 柔光从右上落到眼睛，左后方用一盏窄灯勾出发丝，肩部有小块冷色天光。
 col=coll('摄影 · 绢台')
 c=(0,0,h)
 env(0x91abc3,.195)
 area(col,'绢窗',(.651,-.849,h+.381),c,.93,21.21,0xffe4cb,1.12)
 area(col,'左侧天光',(-.785,-.56,h+.217),c,1.21,(4.17 if clay else 7.812),0xa1cafe)
 area(col,'束发',(-.517,.385,h+.511),c,.333,24.886,0xffb260,.649)
 area(col,'江水',(.235,.522,h+.226),c,.177,4.84,0xa9deff,.407)
 area(col,'反光',(.024,-.583,h+.131),c,.128,.62,0xffe7cb)
 area(col,'袖口',(.134,-.3,h-.54),c,.399,.74,0xffac82)
 # 暗色绫罗背景，只向相机可见。每人的色调区别来自底布，灯位保持一致。
 tone=[(0x061721,0x317580),(0x210e0b,0x9b5240),(0x0d1d1a,0x637f63),(0x071220,0x334a64)][n]
 paper=Batch('绢台 · 裱背',paint('素绢',emit=1.223),XYZ,None,col)
 def wall(u,v):
  x=(u-.5)*.893;z=(v-.5)*.913
  glow=g((x+.095)/.213,(z-.099)/.322)
  color=V(hexv(tone[0])).lerp(V(hexv(tone[1])),glow*.942+.034)
  return (x,1.3,h+z),None,color
 paper.grid(wall,88,99)
 o=paper.done()
 o.visible_glossy=False;o.visible_diffuse=False;o.visible_shadow=False
 m=o.data.materials[0];m.cycles.emission_sampling='NONE'
 bs=m.node_tree.nodes['Principled BSDF'];m.node_tree.links.remove(bs.inputs['Base Color'].links[0])
 bs.inputs['Base Color'].default_value=(.0,.0,.0,1.)
 bs.inputs['Specular IOR Level'].default_value=0.
 cc=camera(col,'正交 · 群像');s.camera=cc
 level=h+[.004,.004,.011,.008][n]
 cc.location=(0.,-3.5,level);at(cc,(0.,0.,level));cc.data.type='ORTHO';cc.data.ortho_scale=[.412,.416,.431,.441][n]
 s.view_settings.exposure=-.039 if not clay else -.132
 use_gpu(s,os.getenv('DEVICE')!='cpu')
 return s,root
def circle(name,proof=False):
 root=H/('测试/试转台' if proof else '群像/角度')/name
 root.mkdir(exist_ok=True,parents=True)
 indices=[0,11,24,40,48,72,86] if proof else list(range(96))
 if os.getenv('ANGLE'):indices=list(map(int,os.getenv('ANGLE').split(',')))
 pending=[v for v in indices if not (root/('%03d.jpg'%v)).exists() or proof]
 if not pending:return
 s,model=choose(name)
 r=s.render;cy=s.cycles
 r.resolution_x=1080;r.resolution_y=1350;r.resolution_percentage=40 if proof else 100
 r.image_settings.file_format='JPEG';r.image_settings.quality=98
 r.image_settings.color_mode='RGB';r.use_motion_blur=False
 r.use_persistent_data=False
 cy.samples=(6 if proof else 10 if name=='素胎' else 13)
 cy.use_animated_seed=False;cy.use_adaptive_sampling=True
 cy.adaptive_threshold=.051;cy.adaptive_min_samples=4 if not proof else 3
 s.frame_set(1)
 for k in pending:
  if shutil.disk_usage(H).free<9*1024**3:raise RuntimeError('磁盘不足九 GB，暂停')
  if (H/'.暂停转台').exists():break
  t=time.monotonic();model.rotation_euler.z=TAU*k/96.
  bpy.context.view_layer.update()
  dst=root/('%03d.jpg'%k);tmp=dst.with_name('_'+dst.name)
  r.filepath=str(tmp)
  bpy.ops.render.render(write_still=True)
  assert tmp.is_file() and tmp.stat().st_size>9000,tmp
  os.replace(tmp,dst)
  print('TURN',name,k,round(time.monotonic()-t,3),flush=True)
if __name__=='__main__':
 keys=sys.argv[sys.argv.index('--')+1:]
 if not keys:print(__doc__)
 else:
  if '全部' in keys and '小样' not in keys:
   tpl=Path(__file__).with_name('汴河群像.template')
   entry=H/'群像'/'index.html'
   if tpl.is_file() and not entry.exists():
    entry.parent.mkdir(exist_ok=True)
    shutil.copyfile(tpl,entry)
  for a in (names if '全部' in keys or keys==['小样'] else keys):
   if a in names:circle(a,'小样' in keys)

