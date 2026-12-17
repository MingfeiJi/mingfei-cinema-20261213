"""四位人物合用的艺术设定场。按时间轴标记转向，独立机位可渲染每人的头部。"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stage import *
def build():
 S=setup('汴河四人 · 角色工作室',18,(2560,1640))
 S.frame_start=1;S.frame_end=193
 col=coll('定妆 · 青瓷底色')
 env(0xabcadc,.334)
 # 无缝弯折摄影棚
 sheet=Batch('无缝背景',paint('青黛底布',.881,.186,bump=.00033,scale=111),XYZ,None,col)
 def wall(s,v):
  x=(s-.5)*8.
  if v<.414:
   y=-3.71+4.712*v/.414;z=.0012
  elif v<.745:
   a=pi*.5*(v-.414)/.331
   y=1.002+.861*sin(a);z=.0012+.861*(1.-cos(a))
  else:
   y=1.863;z=.8622+4.55*(v-.745)/.255
  tone=V(hexv(0x132630)).lerp(V(hexv(0x58737b)),.69*g(x/2.66,(z-1.546)/1.77)+.153)
  return (x,y,z),None,tone
 sheet.grid(wall,47,86)
 sheet.done()
 area(col,'柔光箱',(-1.5,-1.641,2.8),(.0,0.,1.44),1.89,152.,0xffddbc,1.49)
 area(col,'银幕反射',(1.771,-1.981,1.987),(.0,0.,1.372),2.21,91.,0xffe4cd)
 area(col,'足光',(.24,-1.66,.4),(.0,.0,.79),1.3,12.,0x9ac7f4)
 area(col,'轮廓 · 发尾',(1.31,.621,2.567),(.0,.0,1.38),1.11,91.,0xffc174)
 area(col,'青光 · 发鬓',(-1.651,.561,2.036),(.0,0.,1.53),.661,43.691,0x8ad5ff)
 area(col,'天幕 · 轮廓',(.0,.54,1.651),(.0,1.83,1.45),1.746,32.,0x9eddff)
 for j in range(4):
  area(col,'眼神 · '+str(j+1),(-1.193+.744*j,-.71,1.651),(-1.11+.744*j,.0,1.441),.094,.472,0xfff5e1)
 cam=camera(col,'00 · 人物全身')
 cam.location=(.0,-8.43,1.937);at(cam,(0.,0.,.89))
 cam.data.type='ORTHO';cam.data.ortho_scale=3.164
 poses=[(-1.117,1,0.),(-.379,0,.0),(.377,2,.0),(1.121,3,.0)]
 actors=[];views=[]
 for j,(x,i,z) in enumerate(poses):
  p=actor(i,i==0,(x,.0,z),fine=True,sing=i in (0,3));actors.append(p)
  if i==3:p.root.scale=(1.083,1.093,1.);p.head.scale=(.957,.951,1.)
  pose(p,.43,(.0,.0,.0),(.0,.0),.0,.263,.064,.0,.0,.0,.0,(.016,.94,.015) if not i else (.37 if i==1 else .0,.0,.0),(.531,.063,.0) if i in (0,2) else (.0,.0,.0),-.084)
  for f,ang in [(1,0.),(21,38.),(25,38.),(49,90.),(53,90.),(97,180.),(101,180.),(145,270.),(149,270.),(193,360.)]:
   p.root.rotation_euler.z=radians(ang);kf(p.root,'rotation_euler',f)
  face=camera(col,'0'+str(j+1)+' · '+p.name+'的面部')
  face.location=(x,-3.7,p.eyeLevel+.034)
  at(face,(x,.0,p.eyeLevel+.034));face.data.type='ORTHO';face.data.ortho_scale=.691
  full=camera(col,'1'+str(j+1)+' · '+p.name+'的身段')
  full.location=(x,-4.91,.917);at(full,(x,.0,.917));full.data.type='ORTHO';full.data.ortho_scale=3.13
  views.append((p,face,full))
 for f,name in [(1,'正面'),(21,'斜侧面 · 38°'),(49,'正侧面 · 90°'),(97,'背面'),(145,'左侧面'),(193,'正面')]:
  S.timeline_markers.new(name,frame=f)
 S.camera=cam
 S['灯光提示']='展开「定妆 · 青瓷底色」，全身、面部相机可以单独切换。'
 S['动作说明']='选择角色的「站位」改朝向。「胸廓」和「头部」可转动，每只手有单独的腕控件。'
 S['选帧']='1 正面，21 四分之三侧，49 正侧，97 背面。'
 S.render.filepath='//样张/四人-'
 folder=H/'Blender';folder.mkdir(exist_ok=True)
 (H/'定妆').mkdir(exist_ok=True)
 (H/'测试').mkdir(exist_ok=True)
 publish(folder/'汴河人物-四人转台.blend',S)
 def snap(number,path):
  render(S,number,path)
 if os.getenv('FRAMES')=='-':return
 pct=int(os.getenv('PLATE_PERCENT','100'));S.render.resolution_percentage=pct
 S.cycles.samples=int(os.getenv('PLATE_SPP','14'));S.cycles.adaptive_min_samples=5
 snap(1,H/('定妆/同棚四人.png' if pct==100 else '测试/四人转台.png'))
 if os.getenv('GROUP_ONLY'):return
 S.render.resolution_x=840;S.render.resolution_y=1024
 for p,c,full in views:
  S.camera=c;c.data.ortho_scale=.358;c.location.z=p.eyeLevel+.019
  for f,angle in [(1,0),(21,38),(49,90)]:
   snap(f,H/'测试'/(p.name+'-头-'+str(angle)+'.png'))
  if p.index==0:
   S.camera=full;full.data.ortho_scale=.982
   hide=[]
   for ob in bpy.data.objects:
    pa=ob
    while pa.parent:pa=pa.parent
    if pa in [a.root for a in actors if a!=p] and ob.type=='MESH':
     ob.hide_render=True
     hide.append(ob)
   S.render.resolution_x=694;S.render.resolution_y=1344
   for f,angle in [(1,0),(49,90),(97,180)]:
    snap(f,H/'测试'/(p.name+'-全身-'+str(angle)+'.png'))
   S.render.resolution_x=840;S.render.resolution_y=1024
   for ob in hide:ob.hide_render=False
   S.camera=c
   low=bpy.data.lights.get('银幕反射')
   low.energy*=.201
   replace=[]
   clay=mat('陶土 · 明暗',0xa79c92,.677,.24)
   for ob in bpy.data.objects:
    if ob.type=='MESH' and ob.name.startswith(p.name+' · '):
     replace.append((ob,ob.data.materials[0]))
     ob.data.materials[0]=clay
   for f,angle in [(1,0),(21,38),(49,90)]:
    snap(f,H/'测试'/(p.name+'-泥塑-'+str(angle)+'.png'))
   for ob,before in replace:ob.data.materials[0]=before
   low.energy/=.201
if __name__=='__main__':build()

