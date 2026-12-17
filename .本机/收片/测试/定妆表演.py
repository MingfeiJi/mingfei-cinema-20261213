"""在定妆工程保留相同的口角修订，方便后续给同一个模型换歌。"""
from pathlib import Path
import bpy,sys,hashlib,json
T=Path(__file__).resolve().parent;P=T.parent;D=T/'柔颊'
sys.path[:0]=[str(T),str(P/'制作')]
from 柔颊 import soften
bank=D/'金线';bank.mkdir(exist_ok=True)
name='花娘-金线开妆.blend'
p=P/'Blender'/name
q=bank/name
if not q.exists():
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 face=next(o for o in bpy.data.objects if '面部连续曲面'in o.name)
 s=bpy.context.scene
 assert not s.render.use_persistent_data
 info=soften(face)
 assert info and min(o['颏侧收口']!='' for o in bpy.data.objects if '口腔' in o.name)
 s.frame_set(1)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(q),compress=True,relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(q),load_ui=False,use_scripts=False)
face=next(o for o in bpy.data.objects if '面部连续曲面'in o.name)
s=bpy.context.scene;assert face.data.get('柔颊') and (s.frame_start,s.frame_end)==(1,144)
assert not s.render.use_persistent_data and s.camera
keys=face.data.shape_keys.key_blocks
opening=[]
for f in range(1,145):
 s.frame_set(f);opening.append(keys['启唇'].value)
assert max(opening)<.04
print('定妆镜头启唇权重上限',round(max(opening),5),'最大差异不到',round(.4416*.04,3),'毫米',flush=True)
if not (bank/'旧金线.blend').exists():
 p.rename(bank/'旧金线.blend')
 try:q.rename(p)
 except:
  (bank/'旧金线.blend').rename(p);raise
