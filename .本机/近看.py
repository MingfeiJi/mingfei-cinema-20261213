from pathlib import Path
p=Path("打开鸣飞放映室.html");s=p.read_text()
assert "[2.30,'提篮人'],[3.55,'花娘']" in s, "[2.30,'提篮人'],[3.55,'花娘']"
s=s.replace("[2.30,'提篮人'],[3.55,'花娘']","[2.72,'提篮人'],[4.92,'花娘']")
assert "V 同步切换角度" in s, "V 同步切换角度"
s=s.replace("V 同步切换角度","V 切换横竖屏")
p.write_text(s)
