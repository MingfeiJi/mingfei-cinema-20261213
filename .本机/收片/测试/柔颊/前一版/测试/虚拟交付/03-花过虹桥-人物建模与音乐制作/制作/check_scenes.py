"""逐个重新打开工程文件，禁用自动脚本，验证相机、时间线、打包纹理与外部依赖。"""
from pathlib import Path
import sys,os,json,csv,bpy
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from score import H,cuts
checks=[[H/s['scene'],s['frames']] for s in cuts.values()]
checks+=[[H/'Blender'/name,n] for name,n in [('汴河人物-四人转台.blend',193),('花娘-转身赠花.blend',168),('花娘-金线开妆.blend',144)]]
store=H/'核验';store.mkdir(exist_ok=True)
with (store/'场景检查.csv').open('w',encoding='utf-8-sig',newline='') as log:
 w=csv.writer(log)
 w.writerow(['工程','摄影机数','镜头初始相机','帧率','帧数','渲染宽度','渲染高度','物件','网格','顶点','多边面','形态键','贴图','外部依赖','说明'])
 for path,n in checks:
  bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
  sc=bpy.context.scene
  r=sc.render
  cams=[x for x in sc.objects if x.type=='CAMERA']
  meshes=set([x.data for x in sc.objects if x.type=='MESH'])
  shapes=sum(len(x.shape_keys.key_blocks)-1 for x in meshes if x.shape_keys)
  images=[x for x in bpy.data.images if x.type=='IMAGE' and x.source=='FILE']
  ext=[x for x in images if not x.packed_file]
  issues=[]
  if ext:issues.append('有未打包贴图')
  if not sc.camera or sc.camera not in cams:issues.append('相机')
  if sc.frame_start!=1 or sc.frame_end!=n or r.fps!=24:issues.append('时长')
  if len(bpy.data.libraries):issues.append('外部库')
  if len(bpy.data.texts):issues.append('文本块')
  if path.parent.name=='镜头' and (r.resolution_x,r.resolution_y,r.resolution_percentage)!=(1920,1080,100):issues.append('分辨率')
  for f in [1,n//2,n]:
   sc.frame_set(f)
   assert sc.camera.type=='CAMERA'
  w.writerow([path.name,len(cams),sc.camera.name,r.fps,sc.frame_end,r.resolution_x,r.resolution_y,len(sc.objects),len(meshes),sum(len(x.vertices) for x in meshes),sum(len(x.polygons) for x in meshes),shapes,len(images),len(ext),'、'.join(issues) or '通过'])
  print('核对',path.name,len(sc.objects),len(images),len(ext),str(issues),flush=True)
  log.flush()

