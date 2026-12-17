"""核对飞书附件、原文档保留和目录链接。只在确认原题名未被另改时调整为这次的片名。"""
from assets import *
import hashlib
def title(x):
 return html.unescape(re.search(r'<title[^>]*>([^<]*)</title>',x)[1])
def check(labels):
 rev,x=fresh('archive-'+time.strftime('%m%d-%H%M%S'))
 old=json.loads(Path('../pre-film-update.json').read_text())['data']['document']['content']
 assert tokens(old)<=tokens(x)
 assert all(key in x for key in re.findall(' id="([^"]+)"',old))
 downloaded=json.loads(Path('roundtrip.json').read_text())
 total=0;qty=0;photos=old.count('<img')
 for label in labels:
  y=Path(label+'.xml').read_text()
  if label!='legacy':photos+=y.count('<img')
  for file,name in re.findall('<source path="@(.*?)" name="(.*?)"',y):
   item=html.unescape(name)
   hit=ftag(item,x)
   assert hit and x.count('name="'+name+'"')==1,item
   token=re.search('token="([^"]*)"',hit[0])[1]
   rec=downloaded[item]
   assert hashlib.sha256(token.encode()).hexdigest()==rec['id_digest']
   local=Path(file)
   if not local.exists():local=Path('/Users/temptrip/Documents/鸣飞放映室-首版-20261213/film')/file
   assert 'size="'+str(rec['size'])+'"' in hit[0] and local.stat().st_size==rec['size'],item
   total+=rec['size'];qty+=1
 assert x.count('<source ')>=qty and x.count('<img')>=photos
 print('版本',rev,'附件比对',qty,'字节',total,'图片',x.count('<img'),'标题',title(x),flush=True)
 if 'first' in labels:
  assert '一声千里 · 39 秒三作联映 · 4K.mp4' in x[:585]
  order=['一声千里 · 39 秒三作联映 · 4K.mp4','一声千里 · 39 秒手机联映.mp4','一眼汴京 · 15 秒循环 · 横屏 4K.mp4','一眼汴京 · 15 秒循环 · 手机竖屏.mp4','这一枝不卖 · 60 秒人物篇.mp4','第三声从哪儿来 · 72 秒三作篇.mp4','花过虹桥 · 90 秒横屏 MV.mp4','花过虹桥 · 15 秒先导片 · 4K.mp4','花过虹桥 · 15 秒竖屏先导片.mp4','花过虹桥 · 39 秒竖屏副歌.mp4','花过虹桥 · 90 秒竖屏 MV.mp4','画里卖花人 · 26.5 秒人脸重制过程.mp4','金线开妆 · 6 秒材质展示.mp4','听见错音 · 竖屏盲听挑战.mp4','听见错音 · 4K 钢琴对听.mp4','日蚀线 · 56 秒满幅 4K.mp4','一声千里 · 39 秒横屏解说底片.mp4','一声千里 · 三作大屏与手机完整工程.zip','下载工程｜看片、剪片、改人物、调镜头']
  pos=[x.index(s) for s in order];assert pos==sorted(pos),pos
  spots=[x.index('name="'+json.loads((Path('/Users/temptrip/Movies/鸣飞放映室-20261213/.本机/收片')/'测试'/('已验'+str(n)+'.json')).read_text())['name']+'"') for n in range(1,5)]
  assert spots==sorted(spots)
  ids=re.findall('href="[^"]*#(dox[a-zA-Z0-9_-]+)"',x)
  assert len(ids)>=9 and all(('id="'+v+'"') in x for v in ids)
  print('首屏和目录',len(ids),'下载顺序 01 至 04',flush=True)
 return rev,x
def rename(rev,x):
 if title(x)==new:return
 if title(x)!=current:
  print('保留用户改过的标题',title(x));return
 ver,y=fresh('title-prior')
 assert (ver,y)==(rev,x)
 z=sp.run(['lark-cli','drive','+update-title','--as','user','--url',url,'--title',new],capture_output=True,text=True)
 Path('title.result').write_text(z.stdout+z.stderr)
 print('题名更新',z.returncode)
 r2,x2=fresh('title-readback')
 assert title(x2)==new
 assert tokens(x)==tokens(x2)
if __name__=='__main__':
 labels=[x for x in sys.argv[1:] if not x.startswith('--')]
 if not labels:labels=['legacy','retake','kit3','kit4','kit2','kit1','backstage','pocket','hero','hook','mobile','landscape','ear','orbit','pair','bundle','phone','first','portal','making','eyes','loop','loop4']
 rev,x=check(labels)
 if '--title' in sys.argv:
  assert 'first' in labels
  rename(rev,x)

