"""实装时，只有用户把选配的幕后包也放在同一层时，才增加两条讲解入口。"""
from pathlib import Path
import json,re,sys,hashlib,subprocess as sp,os
O=Path(__file__).resolve().parents[3];P=O/'.本机/收片';T=P/'测试'
name='打开鸣飞放映室.html';f=O/name
raw=f.read_bytes()
assert hashlib.sha256(raw).hexdigest().startswith('5542386ca5a3c0181e20c1fb94')
s=raw.decode()
payload='''
<template id="edition"><div class="path feature">
<span><em>讲解</em>花娘为什么回头</span>
<aside><a href="一声千里-幕后/看幕后.html"><svg><use href="#play"/></svg>人物篇　01:00</a>
<a href="一声千里-幕后/看幕后.html#stars"><svg><use href="#play"/></svg>三作篇　01:12</a>
<a href="一声千里-幕后/看幕后.html#extras">眼睑特写与分轨<svg><use href="#go"/></svg></a></aside></div></template>'''
style="""
.feature{border-top:1px solid var(--hair);margin-top:34px;padding:17px 0}
.feature span{display:flex;align-items:center;gap:8px}
.feature aside a:first-child{color:var(--gold)}
@media(max-width:680px){.feature{margin-top:21px}.feature aside{column-gap:16px;row-gap:13px}}
"""
script="""
const prelude=new Image()
prelude.addEventListener('load',()=>{if(prelude.naturalWidth>50)id('movies').before(id('edition').content.cloneNode(true))},{once:true})
prelude.src='一声千里-幕后/画面/金线.jpg'
"""
assert s.count('<section id="movies"')==1
s=s.replace('</style>',style+'</style>').replace('<section id="movies"',payload+'\n<section id="movies"')
s=s.replace('</script></body>',script+'</script></body>')
s=s.replace('歌声与伴奏由 ACE-Step 合成。','歌声与伴奏由 ACE-Step 合成。两支幕后短片使用本机合成的普通话解说。')
target=P/name
target.write_text(s)
assert target.stat().st_size>f.stat().st_size
q=T/'放映室联排';q.mkdir(exist_ok=True)
(q/'.本机').mkdir(exist_ok=True)
for sub in [*O.glob('0[1-4]-*'),O/'三作大屏与手机完整工程',O/'一声千里-幕后']:
 p=q/sub.name
 if not p.exists():p.symlink_to(sub,target_is_directory=True)
(q/name).write_text(s)
print('网页大小',f.stat().st_size,target.stat().st_size)
