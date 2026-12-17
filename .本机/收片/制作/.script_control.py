from pathlib import Path
p=Path("rouge.py");s=p.read_text()
assert " s.render.image_settings.compression=56" in s, " s.render.image_settings.compression=56"
s=s.replace(" s.render.image_settings.compression=56"," s.render.image_settings.compression=56\n s.render.use_persistent_data=False\n s['\u9010\u683c\u6e32\u67d3']='\u63cf\u91d1\u4e0e\u8f6c\u773c\u53e0\u52a0\u65f6\uff0c\u6bcf\u5e27\u91cd\u65b0\u540c\u6b65\u6750\u8d28\u548c\u51e0\u4f55\u6570\u636e\uff0c\u907f\u514d\u4e2a\u522b\u663e\u5361\u4e0a\u7684\u77b3\u8272\u7f13\u5b58\u3002'")
p.write_text(s)
