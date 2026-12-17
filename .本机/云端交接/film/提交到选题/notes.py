from packs import *
import markdown,base64
from playwright.sync_api import sync_playwright
scheme={'04':('#9B4029','#FCF1E7','名画变成开放世界','39 秒三维漫游','解压后打开「汴河一日 / index.html」。按 5 看花娘，按 2 走上虹桥，按 3 登上漕船。','汴河一日'),
'08':('#236356','#E9F4ED','听音乐自动扒谱','4K 钢琴盲听','解压后打开「08-听见错音 / index.html」。按空格听一遍，按 M 标记，再点「揭晓错音」。','08-听见错音'),
'09':('#24577F','#EBF2F9','纯代码制作电影短片','56 秒电影短片','先看「09-冰环大屏 / 日蚀线-4K.mp4」。想改光向或运镜，再打开「09-日蚀线」里的源文件。','09-日蚀线')}
css="""
@page{size:210mm 297mm;margin:0}*{box-sizing:border-box}
body{margin:0;background:white;font-family:"PingFang SC","Heiti SC",sans-serif;color:#192933}
article{width:210mm;height:296.85mm;position:relative;break-after:page;padding:12mm 15mm 12mm;overflow:hidden}
article:last-child{break-after:auto}
header,footer{display:flex;justify-content:space-between;align-items:center;font-size:12px;letter-spacing:0.4px}
header{border-top:3px solid var(--ink);padding:12px 0 8px;color:var(--ink);font-weight:600}
footer{position:absolute;bottom:9mm;border-top:1px solid #d5dede;padding-top:11px;left:15mm;right:15mm;font-size:12px;color:#667480}
main{font-size:16px;line-height:1.63;overflow-wrap:anywhere;display:flow-root}
h1,h2,p,ol,ul,table,pre{margin:0}
h1{font-size:38px;color:#132739;font-family:"Songti SC",serif;font-weight:800;line-height:1.2;letter-spacing:1.5px;margin:12px 0 14px}
h2{font-size:1.43em;margin-top:1.05em;margin-bottom:.34em;font-weight:650;line-height:1.24;color:var(--ink);letter-spacing:.4px}
main>h2:first-child{font-size:1.94em;margin-top:.43em;margin-bottom:.48em}
p,table,pre,ol,ul{margin-top:.56em}li{margin:0.35em 0}ol,ul{padding-left:1.35em}
li::marker{color:var(--ink);font-weight:600}
table{font-size:.92em;line-height:1.49;width:100%;border-spacing:0;border-collapse:collapse}
th{background:var(--ink);color:#fff;text-align:left;white-space:nowrap;font-size:.96em}
td,th{padding:.48em .53em;vertical-align:top}
td{border-bottom:1px solid #d5dede}
tr:nth-child(even) td{background:#F4F7F7}
td:first-child{font-weight:520;max-width:225px;min-width:4.6em}
a{color:var(--ink);text-decoration:none;border-bottom:1px solid #B6C5C9}
code{font: .90em/1.45 Menlo,monospace;word-break:break-word}
pre{background:#EFF3F5;border-left:2px solid var(--ink);padding:.52em .78em;white-space:pre-wrap;line-height:1.3}
pre code{font-size:.85em}
u{text-decoration:none;color:var(--ink);font-weight:530}
.banner{border-left:3px solid var(--ink);background:var(--pale);padding:10px 13px;margin:13px 0 10px;font-weight:550;line-height:1.55}
figure{display:flex;gap:7px;margin:.9em 0 .55em;align-items:center;justify-content:center}
figure img{display:block;min-width:0;flex:1;width:0;height:auto}
figure.solo img{max-height:382px;object-fit:contain}
figure.mobile img{max-height:260px;width:auto;flex:none}
.caption{font-size:.83em;color:#526975;margin-bottom:1em}
.sub{font-size:.88em;color:#586675}
"""
def pic(name):
 data=base64.b64encode((out/(name+'.jpg')).read_bytes()).decode()
 return '<img src="data:image/jpeg;base64,'+data+'">'
def group(imgs,caption):
 return '<figure class="'+('mobile' if imgs[0][0]=='m' else 'solo' if len(imgs)==1 else 'row')+'">'+''.join(pic(i)for i in imgs)+'</figure><div class="caption">'+caption+'</div>'
def mdr(text):
 text=re.sub(r'\[([^\]]+?)\]\((?!https?://)([^)]+)\)',r'<u>\1</u>',text)
 return markdown.markdown(text,extensions=['tables','fenced_code','sane_lists'])
def blocks(p):
 bits=re.split(r'(?m)(?=^## )',p.read_text())
 bits[0]=bits[0].split('\n',3)[3]
 return list(map(mdr,bits))
def pages(n):
 b=blocks(docsrc[n]);fg,tint,subject,duration,guide,subdir=scheme[n]
 top='<h1>'+titles[n]+'</h1>'+group([{'04':'04_2','08':'08_6','09':'09_11'}[n]],{'04':'从汴河上空看虹桥和桥市。画面取自人物重制版。','08':'钢琴盲听片段。金线从正在演奏的音符连到对应的琴键。','09':'探测器从行星上方掠过。画面取自 4K 满幅版。'}[n])+'<div class="banner">'+guide+'</div>'
 note='<p class="sub">以下文件名按解压后的目录查找。可点击的本地文件链接保留在包内的「'+subdir+' / 验收.md」。</p>'
 if n=='04':
  return [top+b[0]+b[1]+note,group(['04_9','04_24','04_33'],'花摊近景　／　甲板上仰看桥底　／　回望虹桥')+''.join(b[2:5]),b[5]+'<div class="banner">随包的「Blender」内有四人转台、花娘开妆和转身赠花三份工程。「设定」存放三视图，人物导出脚本在「制作」。请在副本上运行。</div>'+b[6]]
 if n=='08':
  m=blocks(s/'08-手机盲听/验收.md')
  return [top+b[0]+note,b[1]+group(['08_20','08_27'],'左右对听原谱与实际演奏。红色标出第二遍弹偏的音。'),b[2]+b[5],b[3],b[4]+b[6],'<h2>手机盲听 · 十个音的挑战</h2>'+group(['m_2','m_5','m_10'],'看谱听第一遍　／　第二遍只看音序　／　单独重听改动的音')+m[0]+m[1],m[2]+'<div class="banner">本页按「08-手机盲听」目录执行。横屏钢琴的复现方法见第 4 页。</div>'+m[3],m[4]+m[5]+group(['08_6','08_27'],'同一段旋律在 4K 横屏版中的盲听与对听。')]
 return [top+b[0]+note,b[1]+b[2],b[3]+b[4]+b[5],group(['09_4','09_33','09_49'],'探测器镜片　／　冰晶重新亮起　／　冰环回光')+b[6]+'<div class="banner">「09-手机取景」用于竖版合辑。重拍前，将工作副本「一声千里 / 素材」里的竖屏冰环视频移到别处，保留这个目录。</div>']
def render(browser,n):
 body=pages(n);fg,tint,subject,duration,guide,subdir=scheme[n]
 title='《'+titles[n]+'》操作与验收'
 doc='<html lang="zh-CN"><meta charset="utf-8"><title>'+title+'</title><style>'+css+'</style><body style="--ink:'+fg+';--pale:'+tint+'">'
 for i,content in enumerate(body):
  label=duration if i==0 else ('手机盲听' if n=='08' and i>=5 else '操作与验收')
  doc+='<article><header><span>'+n+'　 /　'+subject+'</span><span>'+titles[n]+'　·　'+label+'</span></header><main>'+content+'</main><footer><span>鸣飞放映室　 /　 <a href="'+room+'#'+points[n]+'">打开完整交付文档 ↗</a></span><span>'+str(i+1).zfill(2)+'　/　'+str(len(body)).zfill(2)+'</span></footer></article>'
 page=browser.new_page(viewport={'width':800,'height':1123},offline=True)
 page.set_content(doc+'</body></html>');page.emulate_media(media='print')
 res=page.evaluate('''async()=>{await document.fonts.ready;return Array.from(document.querySelectorAll('article')).map(a=>{let e=a.querySelector('main'),j=a.querySelector('footer'),z=17.4;let diff=()=>j.getBoundingClientRect().top-e.getBoundingClientRect().bottom;do{z-=0.1;e.style.fontSize=z.toFixed(1)+'px'}while((diff()<18||e.scrollWidth>e.clientWidth+1)&&z>11);return [+z.toFixed(1),Math.round(diff()),e.scrollWidth-e.clientWidth]})}''')
 print(n,res,flush=True)
 (out/(n+'-印刷稿.html')).write_text(page.content())
 page.pdf(path=str(pdfile(n)),print_background=True,prefer_css_page_size=True,tagged=True)
 page.close()
if __name__=='__main__':
 with sync_playwright()as pw:
  exe=next(Path.home().glob('Library/Caches/ms-playwright/chromium_headless_shell-1254/*/chrome-headless-shell'))
  br=pw.chromium.launch(headless=True,executable_path=str(exe))
  for n in names:render(br,n)
  br.close()
