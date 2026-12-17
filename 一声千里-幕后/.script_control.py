from pathlib import Path
p=Path("\u5236\u4f5c/\u73af\u526a.py");s=p.read_text()
assert "\u82e5\u9700\u91cd\u5efa\uff0c\u5728\u526f\u672c\u4e2d\u79fb\u5f00\u300c\u5faa\u73af\u526a\u8f91.blend\u300d\u5e76\u7701\u7565\u300c-- \u590d\u5f00\u300d\u3002" in s, "\u82e5\u9700\u91cd\u5efa\uff0c\u5728\u526f\u672c\u4e2d\u79fb\u5f00\u300c\u5faa\u73af\u526a\u8f91.blend\u300d\u5e76\u7701\u7565\u300c-- \u590d\u5f00\u300d\u3002"
s=s.replace("\u82e5\u9700\u91cd\u5efa\uff0c\u5728\u526f\u672c\u4e2d\u79fb\u5f00\u300c\u5faa\u73af\u526a\u8f91.blend\u300d\u5e76\u7701\u7565\u300c-- \u590d\u5f00\u300d\u3002","\u52a0\u5165\u300c\u6a2a\u5c4f\u300d\u4f7f\u7528 4K \u65f6\u95f4\u7ebf\u3002\u82e5\u9700\u91cd\u5efa\uff0c\u5728\u526f\u672c\u4e2d\u79fb\u5f00\u539f\u526a\u8f91\uff0c\u7701\u7565\u300c\u590d\u5f00\u300d\u3002")
assert "videos=['01-\u706f\u5728\u773c\u5e95'" in s, "videos=['01-\u706f\u5728\u773c\u5e95'"
s=s.replace("videos=['01-\u706f\u5728\u773c\u5e95'","wide='\u6a2a\u5c4f'in args\nw,h=(3840,2160)if wide else(1080,1920)\nfolder=L\nif wide:\n T=T/'\u6a2a\u5411';T.mkdir(parents=True,exist_ok=True)\n dest=L/'\u5faa\u73af\u526a\u8f91-4K.blend';folder=L/'\u6a2a\u5c4f'\nvideos=['01-\u706f\u5728\u773c\u5e95'")
assert "r.resolution_x=1080;r.resolution_y=1920" in s, "r.resolution_x=1080;r.resolution_y=1920"
s=s.replace("r.resolution_x=1080;r.resolution_y=1920","r.resolution_x=w;r.resolution_y=h")
assert "r.filepath='//\u5bfc\u51fa/\u4e00\u773c\u6c74\u4eac-'" in s, "r.filepath='//\u5bfc\u51fa/\u4e00\u773c\u6c74\u4eac-'"
s=s.replace("r.filepath='//\u5bfc\u51fa/\u4e00\u773c\u6c74\u4eac-'","r.filepath='//\u5bfc\u51fa/\u4e00\u773c\u6c74\u4eac-'+('4K-'if wide else '\u7ad6\u5c4f-')")
assert "  p=L/(title+'.mp4')" in s, "  p=L/(title+'.mp4')"
s=s.replace("  p=L/(title+'.mp4')","  p=folder/(title+'.mp4')")
assert "u.filepath='//'+p.name" in s, "u.filepath='//'+p.name"
s=s.replace("u.filepath='//'+p.name","u.filepath='//'+p.relative_to(L).as_posix()")
assert "u.location=(.484,.216);u.color=(1.,.955,.84,1.);u.font_size=55" in s, "u.location=(.484,.216);u.color=(1.,.955"
s=s.replace("u.location=(.484,.216);u.color=(1.,.955,.84,1.);u.font_size=55","u.location=(.5,.138)if wide else(.484,.216);u.color=(1.,.955,.84,1.);u.font_size=73 if wide else 55")
assert "  assert Path(bpy.path.abspath(path)).resolve().parent==L" in s, "  assert Path(bpy.path.abspath(path)).r"
s=s.replace("  assert Path(bpy.path.abspath(path)).resolve().parent==L","  assert Path(bpy.path.abspath(path)).resolve().parent==(folder if u.type=='MOVIE' else L)")
assert " s.render.resolution_percentage=50" in s, " s.render.resolution_percentage=50"
s=s.replace(" s.render.resolution_percentage=50"," assert (s.render.resolution_x,s.render.resolution_y)==(w,h)\n s.render.resolution_percentage=25 if wide else 50")
p.write_text(s)
