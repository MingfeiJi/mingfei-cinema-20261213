from pathlib import Path
import bpy,sys,json
P=Path(__file__).resolve().parents[1]
D=P/'测试/口形检查/重算'
D.mkdir(exist_ok=True)
src=P/'Blender/花娘-金线开妆.blend'
out=D/src.name
def content(s):
 return dict(objects=len(s.objects),curves=sum(1 for a in s.objects if a.type=='CURVE'),poly=sum(len(a.data.polygons) for a in s.objects if a.type=='MESH'),end=s.frame_end,cam=s.camera.name,used=[a.name for a in bpy.data.images if a.type=='IMAGE' and a.source=='FILE' and a.packed_file])
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
s=bpy.context.scene;before=content(s)
print('预检',before,[(q.name,q.source,q.users,bool(q.packed_file)) for q in bpy.data.images],flush=True)
assert before['end']==144 and before['objects']==79
assert not [x for x in bpy.data.images if x.type=='IMAGE' and x.source=='FILE' and not x.packed_file]
s.render.use_persistent_data=False
s['逐格渲染']='描金与转眼叠加时，每帧重新同步材质和几何数据，避免个别显卡上的瞳色缓存。'
assert not out.exists()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=False,use_scripts=False)
s=bpy.context.scene
print('复核',content(s),flush=True)
assert before==content(s) and not s.render.use_persistent_data
assert not [x for x in bpy.data.images if x.type=='IMAGE' and x.source=='FILE' and not x.packed_file]
print('复开',before,flush=True)
(D/'数目.json').write_text(json.dumps(content(s),ensure_ascii=False))
