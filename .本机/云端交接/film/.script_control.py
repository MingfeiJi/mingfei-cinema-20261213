from pathlib import Path
p=Path("\u6bd4\u539f\u7247.py");s=p.read_text()
assert "len(records)==36" in s, "len(records)==36"
s=s.replace("len(records)==36","len(records)==38")
assert "len(results)==36" in s, "len(results)==36"
s=s.replace("len(results)==36","len(results)==38")
assert "len(refs)==15" in s, "len(refs)==15"
s=s.replace("len(refs)==15","len(refs)==16")
p.write_text(s)
