from pathlib import Path
p=Path("打开鸣飞放映室.html");s=p.read_text()
assert "<section class=\"hero\">" in s, "<section class=\"hero\">"
s=s.replace("<section class=\"hero\">","<div id=\"missing\" role=\"status\" hidden></div>\n<section class=\"hero\">")
assert "<h2>取片与剪辑</h2></div>" in s, "<h2>取片与剪辑</h2></div>"
s=s.replace("<h2>取片与剪辑</h2></div>","<h2>取片与剪辑</h2></div>")
assert "<div class=\"path\"><span><em>04</em>" in s, "<div class=\"path\"><span><em>04</em>"
s=s.replace("<div class=\"path\"><span><em>04</em>","<div class=\"path\"><span><em>04</em>")
assert "\n</section>\n<footer>" in s, "\n</section>\n<footer>"
s=s.replace("\n</section>\n<footer>","\n<div class=\"path\"><span><em>08</em>听见错音</span><aside><a href=\"三作大屏与手机完整工程/08-手机盲听/preview.mp4\" data-film=\"guess\">竖屏挑战 · 21 秒<svg><use href=\"#play\"/></svg></a><a href=\"三作大屏与手机完整工程/08-手机盲听/preview.mp4\" download>挑战原片<svg><use href=\"#down\"/></svg></a><a href=\"三作大屏与手机完整工程/08-琴谱大屏/听见错音-4K.mp4\" download>4K 原片<svg><use href=\"#down\"/></svg></a></aside></div>\n<div class=\"path\"><span><em>09</em>日蚀线</span><aside><a href=\"三作大屏与手机完整工程/09-日蚀线/preview.mp4\" download>宽银幕原片<svg><use href=\"#down\"/></svg></a><a href=\"三作大屏与手机完整工程/09-冰环大屏/日蚀线-4K.mp4\" download>满幅 4K 原片<svg><use href=\"#down\"/></svg></a></aside></div>\n</section>\n<footer>")
assert "<video id=\"film\"" in s, "<video id=\"film\""
s=s.replace("<video id=\"film\"","<p id=\"fileWarn\" role=\"status\" hidden></p><video id=\"film\"")
assert "</style>" in s, "</style>"
s=s.replace("</style>","#fileWarn,#missing{background:rgba(130,67,32,.28);color:var(--ink);padding:18px 24px;line-height:1.9;margin:0 auto 16px;border-left:2px solid var(--gold);overflow-wrap:anywhere}#fileWarn{margin-top:14px;max-width:90%}#missing strong{color:var(--gold)}\n</style>")
assert " space:['日蚀线'" in s, " space:['日蚀线'"
s=s.replace(" space:['日蚀线'"," guess:['听见错音 · 挑战',S+'08-手机盲听/preview.mp4','',[[0,'原谱'],[4.267,'只听旋律'],[8.18,'想好了吗'],[9.267,'揭晓'],[11.7,'再听一次']]],\n space:['日蚀线'")
assert " film.pause();film.onloadedmetadata" in s, " film.pause();film.onloadedmetadata"
s=s.replace(" film.pause();film.onloadedmetadata"," id('fileWarn').hidden=true\n film.onerror=()=>{if(epoch!==last||!room.open||!film.error)return;id('fileWarn').hidden=false;id('fileWarn').textContent='影片没能载入。请用浏览器打开这份网页，并确认「'+src.split('/')[0]+'」已解压到网页所在的文件夹，且文件夹名称没有改动。也可直接打开 '+src+'。'}\n film.pause();film.onloadedmetadata")
assert "if(!matchMedia('(prefers-reduced-motion: reduce)').matches) id('trailer')" in s, "if(!matchMedia('(prefers-reduced-motion"
s=s.replace("if(!matchMedia('(prefers-reduced-motion: reduce)').matches) id('trailer')","const lost=new Set()\nfunction hint(m){const f=m.getAttribute('src').split('/')[0];if(!roots.includes(f))return;lost.add(f);const block=id('missing');block.hidden=false;block.textContent='没有载入'+[...lost].map(q=>'「'+q+'」').join('、')+'。请先解压这些包，保持文件夹原名，与这个网页并排放好，再刷新。其余已下载的作品仍可播放。'}\nfor(const el of [...document.images,id('trailer')]){el.addEventListener('error',()=>hint(el));if(el.error||el.complete&&el.naturalWidth===0)hint(el)}\nif(!matchMedia('(prefers-reduced-motion: reduce)').matches) id('trailer')")
p.write_text(s)
