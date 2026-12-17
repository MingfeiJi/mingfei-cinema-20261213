from post import *
def audit():
 with cf.ThreadPoolExecutor(2) as pool:
  a=pool.submit(fetch,base,'总表交付确认')
  b=pool.submit(fetch,room,'放映室交付确认')
  data=a.result(); x=data['content']; y=b.result()['content']
 links={}
 original=rd('原表')['data']['document']['content']
 for n in names:
  s=section(n,x)
  head=re.findall(r'<p id="([^"]+)"><b>鸣飞实测',s)
  assert len(head)==1 and copies[n][1] in s and s.count('href="'+room+'#'+points[n]+'">完整交付文档</a>')==1
  assert 'id="'+points[n]+'"' in y and names[n] in y
  if n=='04':assert 'href="'+room+'#'+movie+'"' in s and 'id="'+movie+'"' in y
  assert 'view-type="Preview"' in s and s.count(names[n])==1 and x.count(names[n])==1
  src=getsrc(s,n);rec=rd('原表附件校验'+n)
  assert fingerprint(src['token'])==rec['asset'] and int(src['size'])==rec['size'] and rd('解码'+n)==dict(hash=rec['hash'],ok=True)
  start=s.index('<p id="'+head[0]+'"')
  end=s.index('</figure>',start)+len('</figure>')
  if n=='08':end=s.index('</p>',end)+4
  links[n]=base+'#'+head[0]
  x=x.replace(s[start:end],'')
 print('已校验三项，原文一致',x==original,'链接',links,flush=True)
 save('交付回执',dict(links=links,origin_kept=x==original,revision=data['revision_id'],room=room))
 return links
def send(links,identity='bot'):
 info=cli(['auth','status','--json'])['identities']['user']
 assert info.get('userName')=='纪鸣飞' and info.get('status')=='ready' and info['openId'].startswith('ou_')
 msg='**鸣飞，三个选题都已提交，3/3 检查通过。**\n\n点片名就能到原文档里看。每项都附了简短讲解和完整交付链接。\n\n[04 《汴河一日》｜39 秒三维漫游]('+links['04']+')，另附《花过虹桥》MV\n\n[08 《听见错音》｜4K 钢琴盲听]('+links['08']+')\n\n[09 《日蚀线》｜56 秒 4K 短片]('+links['09']+')\n\n三条视频都已在飞书网页里点开试播，下载的原片也和提交前一致。\n\n[打开选题原文档]('+base+')　·　[查看完整交付文档《鸣飞放映室》]('+room+')'
 args=['im','+messages-send','--as',identity,'--user-id',info['openId'],'--markdown',msg,'--idempotency-key','mf-film-04-08-09-doc-final-20261214']
 pre=cli(args+['--dry-run'],'通知预览')
 if not Path('私信回执.json').exists():
  out=cli(args,'私信回执')
 else:out=rd('私信回执')['data']
 print('私信发送回执',list(out.keys()),bool(out.get('message_id')),flush=True)
 mid=out['message_id']
 assert mid.startswith('om_')
 for via in [identity,'user']:
  try:
   res=cli(['im','+messages-mget','--as',via,'--message-ids',mid,'--no-reactions'],'私信核对')
   assert res.get('total')==1 or len(res.get('messages',[]))==1
   encoded=json.dumps(res,ensure_ascii=False)
   print('私信回读',via,mid in encoded,room in encoded,[l in encoded for l in links.values()],all(t in encoded for t in titles.values()),clean(list(res.keys())))
   return
  except Exception as e:print('回读',via,clean(str(e))[:80])
if __name__=='__main__':send(audit(),sys.argv[1] if len(sys.argv)>1 else 'bot')
