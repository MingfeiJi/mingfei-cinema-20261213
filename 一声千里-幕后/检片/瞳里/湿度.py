from pathlib import Path
from mathutils import Vector
import bpy
M=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(M/'眨眼.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
for o in s.objects:
 if '泪阜与睑缘' in o.name or '球结膜'in o.name:
  print(o.name,len(o.data.vertices),'keys',o.data.shape_keys)
  if '泪阜与睑缘' in o.name:
   for i in range(6):
    a=len(o.data.vertices)-720+i*61+30
    print(a,[(k.name,tuple(round(x,6)for x in k.data[a].co))for k in o.data.shape_keys.key_blocks])
