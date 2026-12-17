from pathlib import Path
p=Path("打开鸣飞放映室.html");s=p.read_text()
assert "01-花过虹桥-放映室与汴河漫游/对照/原机位-花摊.jpg" in s, "01-花过虹桥-放映室与汴河漫游/对照/原机位-花摊.jpg"
s=s.replace("01-花过虹桥-放映室与汴河漫游/对照/原机位-花摊.jpg","04-花过虹桥-27个双机位场景/样张/横23-夜问.jpg")
assert "[0,'虹桥初见']" in s, "[0,'虹桥初见']"
s=s.replace("[0,'虹桥初见']","[0,'花娘抬眼']")
assert "class=\"fs\" id=\"full\">" in s, "class=\"fs\" id=\"full\">"
s=s.replace("class=\"fs\" id=\"full\">","class=\"fs\" id=\"full\" title=\"F 全屏\">")
assert "<button id=\"switcher\">" in s, "<button id=\"switcher\">"
s=s.replace("<button id=\"switcher\">","<button id=\"switcher\" title=\"V 同步切换角度\">")
assert "<button id=\"quit\">" in s, "<button id=\"quit\">"
s=s.replace("<button id=\"quit\">","<button id=\"quit\" title=\"Esc 关闭\">")
assert "const stamp=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(Math.floor(t%60)).padStart(2,'0')" in s, "const stamp=t=>String(Math.floor(t/60))"
s=s.replace("const stamp=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(Math.floor(t%60)).padStart(2,'0')","const stamp=t=>String(Math.floor(Math.round(t)/60)).padStart(2,'0')+':'+String(Math.round(t)%60).padStart(2,'0')")
p.write_text(s)
