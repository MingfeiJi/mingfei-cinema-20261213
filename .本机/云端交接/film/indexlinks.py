"""把有声讲解入口放在 4K 片下面，保留原有的所有目录。"""
from assets import *
from roundtrip import report,digest
import hashlib
q=time.strftime('%m%d-%H%M%S')
def segments(x):
 cuts={
  '手机联映':'一声千里｜39 秒手机竖屏',
  '循环':'一眼汴京｜15 秒循环',
  '人物篇':'这一枝不卖｜60 秒人物篇',
  '三作篇':'第三声从哪儿来｜72 秒三作篇',
  '换声':'用自己的声音讲这一段',
  '横屏':'花过虹桥｜90 秒音乐短片',
  '竖屏':'完整竖屏和人物制作过程',
  '三视图':'先定长相，再看模型',
  '眼神':'眼里有灯｜15 秒同帧对照',
  '人脸':'从花摊到特写｜同一张脸怎么做出来',
  '盲听':'听见错音｜你能听出哪一个音变了吗',
  '太空':'日蚀线｜第三声从哪里回来',
  '首页':'把五个工程放到一个放映室',
  '三作工程':'下载合辑与两项独立工程',
  '工程':'下载工程｜看片、剪片、改人物、调镜头',
  '首版':'早期版本｜首版录制、三项原始工程与试镜'
 }
 return {label:url+'#'+anchor(phrase,x) for label,phrase in cuts.items() if phrase in x}
def verify(x):
 info=segments(x)
 assert len(info)==16
 assert all('#'in l for l in info.values())
 assert '一声千里 · 39 秒三作联映 · 4K.mp4'in x[:594]
 for nm in ('一眼汴京 · 15 秒循环 · 手机竖屏.mp4','一眼汴京 · 15 秒循环 · 横屏 4K.mp4','这一枝不卖 · 60 秒人物篇.mp4','第三声从哪儿来 · 72 秒三作篇.mp4','一声千里-幕后.zip'):
  m=ftag(nm,x)[0]
  row=json.loads(report.read_text())[nm]
  assert 'size="'+str(row['size'])+'"' in m and hashlib.sha256(re.search('token="([^"]*)"',m)[1].encode()).hexdigest()==row['id_digest']
 return info
def publish():
 rev,x=fresh('index-'+q);links=verify(x)
 lead='灯市与幕后'
 if lead not in x[:3950]:
  tag=anchor('大屏放映请下载 4K 原片',x)
  book=lambda label,name:'<a href="'+links[name]+'">'+label+'</a>'
  body='<p align="center"><b>'+lead+'</b>　'+book('15 秒一眼汴京','循环')+'　·　'+book('60 秒人物篇','人物篇')+'　·　'+book('72 秒三作篇','三作篇')+'　·　'+book('15 秒同帧','眼神')+'　·　'+book('换声与封面','换声')+'</p>'
  path=Path('有声导航.xml');path.write_text(body)
  cmd=['lark-cli','docs','+update','--as','user','--doc',url,'--revision-id',str(rev),'--command','block_insert_after','--block-id',tag,'--doc-format','xml','--content','@./'+str(path)]
  trial=sp.run(cmd+['--dry-run'],capture_output=True,text=True)
  assert trial.returncode==0
  if '--test' in sys.argv:return
  result=sp.run(cmd,capture_output=True,text=True);Path('index-'+q+'.result').write_text(result.stdout+result.stderr)
  newer,y=fresh('index-check-'+q)
  assert tokens(x)<=tokens(y)
  assert set(re.findall(' id="([^"]+)"',x))<=set(re.findall(' id="([^"]+)"',y))
  rev,x=newer,y
  links=verify(x)
 assert lead in x[:2850] and x[:4800].count(lead)==1
 for name in ('循环','人物篇','三作篇','换声','眼神'):assert links[name] in x[:3700]
 ids=re.findall('href="[^"]*#(dox[a-zA-Z0-9_-]+)"',x)
 assert len(ids)>=12 and all('id="'+k+'"'in x for k in ids)
 Path('可用位置.json').write_text(json.dumps(links,ensure_ascii=False,indent=1))
 print('核对版本',rev,'站内链接',len(ids),'附件',x.count('<source '),'插图',x.count('<img '),flush=True)
if __name__=='__main__':publish()
