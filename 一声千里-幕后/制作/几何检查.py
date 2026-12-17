from pathlib import Path
import bpy
import numpy as np
o=Path(__file__).resolve().parents[2]
for root in [*o.glob('03-*/Blender/*.blend'), *o.glob('04-*/镜头/05-*.blend'),*o.glob('04-*/镜头/25-*.blend'),*o.glob('04-*/镜头/26-*.blend')]:
 bpy.ops.wm.open_mainfile(filepath=str(root),load_ui=False,use_scripts=False)
 print("文件",root.name,flush=True)
 for obj in bpy.data.objects:
  if '口腔' not in obj.name:continue
  v=np.array([tuple(k.co) for k in obj.data.vertices])
  print('口腔',obj.name, v.shape,obj.hide_render,tuple(obj.location),obj.parent.name)
  if len(v)==696:
   w=v.reshape((12,58,3))[:,29];print('中线',np.round(w[:,1:]*1000,2).tolist(),flush=True)
