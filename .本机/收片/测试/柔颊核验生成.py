from pathlib import Path
T=Path(__file__).resolve().parent
s=(T/'双机补检.py').read_text()
a=s.index("  bp=T/'正本原样'")
b=s.index("  assert rows[i][1]",a)
s=s[:a]+"""  bpy.ops.wm.open_mainfile(filepath=str(single),load_ui=False,use_scripts=False)
  assert any(ob.type=='MESH' and ob.data.get('柔颊')for ob in bpy.data.objects)
  assert all(min(depth(ob).values())>0 for ob in bpy.data.objects if '口腔' in ob.name)
"""+s[b:]
s=s.replace("测试/两版比对/","测试/柔颊/两版比对/").replace('26,40','26,28').replace('24,35','24,23')
(T/'柔颊核验.py').write_text(s)
