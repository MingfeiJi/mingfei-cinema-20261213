from verify import *
import traceback
ids={'04':'doxcn4OKOzgYfjxxVNzg0pP6Uyg','08':'doxcnE7Pj6FOEyeAYQObcgt0YMt','09':'doxcnxsqlWzR3rNx8OVUWW2eR4e'}
anchors={'04':'doxcnLsb9u7RG9bO60QdK7S5Edg','08':'doxcnOs9tyzyx9jZqkGQpSBGCGf','09':'doxcnv5kCecwO41sh9cVANFx1Ph'}
titles={'04':'汴河一日','08':'听见错音','09':'日蚀线'}
points={'04':'doxcnOeLsXXuYjS0UbY77rsn8Lg','08':'doxcnRmKXZ1XFZQZfdgcRgw3fPd','09':'doxcnbhLCKSnaI27uAzc7cOYx2c'}
movie='doxcnwNTBmuQ5w50LNUND9mgUBQ'
copies={
 '04':('39 秒三维漫游','从花摊走上虹桥，跟着同一艘漕船过桥。第 16 秒看船工放倒桅杆，第 24 秒换到船上，桥底的木梁从头顶掠过。'),
 '08':('4K 钢琴盲听','《山雨初歇》里有三个音被改了。先跟着金线听一遍，再看程序从录音里识别出了哪些音。红圈标出与原谱不同的地方，随后依次播放原音和错音。交付文档里另有真人吉他实测结果。'),
 '09':('56 秒 4K 短片','探测器、行星冰环和配乐都由代码生成。记住开头两短一长的信号。第 23 秒探测器进入阴影，第三声断了。等冰晶重新亮起，听听它什么时候回来。')}
credit='<p>钢琴采样取自 Alexander Holm 的 <a href="https://github.com/sfzinstruments/SalamanderGrandPiano">Salamander Grand Piano v3</a>，按 <a href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a> 许可剪辑、移调和混音。</p>'
def section(n,x):
 ss=[s for s in re.split('(?=<h1 )',x) if s.startswith('<h1 id="'+ids[n]+'"')]
 assert len(ss)==1 and '鸣飞' in ss[0].split('</h1>')[0] and 'seq-marker="'+str(int(n))+'."' in ss[0]
 return ss[0]
def make(n,local=False):
 x=rd('放映室')['data']['document']['content']
 src=getsrc(x,n)
 assert points[n] in x and movie in x
 obj=rd('../roundtrip')[names[n]]
 assert obj['sha256']==sha(n+'.mp4') and obj['id_digest']==fingerprint(src['token'])
 kind,txt=copies[n]
 extra='　·　<a href="'+room+'#'+movie+'">看 90 秒 MV《花过虹桥》</a>' if n=='04' else ''
 title='<p><b>鸣飞实测｜《'+titles[n]+'》'+kind+'</b>　·　<a href="'+room+'#'+points[n]+'">完整交付文档</a>'+extra+'</p>'
 video='<figure view-type="Preview"><source '+('path="@./'+n+'.mp4"' if local else 'token="'+src['token']+'"')+' name="'+names[n]+'"/></figure>'
 explain='<p>'+txt+'</p>'
 return title+explain+video+(credit if n=='08' else '')
def write(n,local=False):
 d=fetch(base,'写前'+n+str(time.time_ns()))
 s=section(n,d['content'])
 if '鸣飞实测' in s or names[n] in s or '《'+titles[n]+'》' in s or room in s:
  print(n,'目标下已有提交元素，先核实');return
 assert s.count('id="'+anchors[n]+'"')==1 and '<source ' not in s
 raw=make(n,local)
 Path('提案'+n+'.xml').write_text(raw)
 print(n,clean(raw),flush=True)
 args=['docs','+update','--doc',base,'--as','user','--command','block_insert_after','--block-id',anchors[n],'--revision-id',str(d['revision_id']),'--doc-format','xml','--content','-']
 pre=cli(args+['--dry-run'],'dry'+n,raw)
 print(n,'已校验提交参数',flush=True)
 try:
  res=cli(args,'写入'+n+str(time.time_ns()),raw,timeout=720)
  print(n,res.get('result'),res.get('updated_blocks_count'),clean(res.get('warnings'))[:240],flush=True)
 finally:
  f=fetch(base,'写后'+n)
  s2=section(n,f['content'])
  print(n,clean(s2.split(anchors[n]+'">')[-1].split('</p>',1)[-1])[:850],flush=True)
  if names[n] in s2:print(n,'size',getsrc(s2,n).get('size'),flush=True)
if __name__=='__main__':
 for n in sys.argv[1:]:
  try:write(n[:2],n.endswith('file'))
  except Exception as e:print('检查',n,clean(str(e))[:150],flush=True)
