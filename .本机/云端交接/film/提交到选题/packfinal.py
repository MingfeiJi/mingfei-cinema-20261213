from adddocs import *
from packcheck import confirmfile
dest=o/'选题交付-20261214'
def local():
 dest.mkdir(exist_ok=True,mode=0o700)
 for n in names:
  for f in [pdfile(n),arfile(n)]:
   target=dest/f.name
   if not target.exists():sp.run(['cp','-c',str(f),str(target)],check=True)
   assert sha(target)==sha(f)
 print('同版文件夹',dest)
def audit():
 prev=rd('补交前原表')['data']['document']['content']
 d=fetch(base,'补交/原表最后核验')
 x=d['content']
 links={}
 for n in names:
  s1=parts(n,d)
  ids=re.findall('<p id="([^"]+)"><b>工程与说明</b>',s1)
  assert len(ids)==1 and hints[n] in s1
  loc=base+'#'+ids[0]
  assert s1.index(names[n])<s1.index(hints[n])<s1.index(pdfile(n).name)<s1.index(arfile(n).name)
  assert s1.count('href="'+room+'#'+points[n]+'">完整交付文档')==1
  assert fingerprint(getsrc(s1,n)['token'])==rd('原表附件校验'+n)['asset']
  assert s1.count('<source ')==3
  for f in (pdfile(n),arfile(n)):
   info=ftag(s1,f.name)
   actual=rd('补交/回读校验'+n+f.suffix[1:].upper())
   assert info.get('token') and fingerprint(info['token'])==actual['tokenDigest']
   assert x.count('name="'+f.name+'"')==1 and actual['size']==int(info['size'])==f.stat().st_size
   assert actual['sha256']==sha(f)==sha(dest/f.name)
  assert rd('补交/解压复测'+n)['sha256']==rd('补交/回读校验'+n+'ZIP')['sha256']
  links[n]=loc
  print(n,loc,arfile(n).stat().st_size,pdfile(n).stat().st_size,flush=True)
  start=s1.index('<p id="'+ids[0]+'">')
  end=s1.index('</figure>',s1.index(arfile(n).name))+len('</figure>')
  x=x.replace(s1[start:end],'')
 print('除新增附件和提示外原文完全一致',x==prev,flush=True)
 save('补交/原表附件确认',dict(links=links,rev=d['revision_id'],rest_unchanged=x==prev))
 return links
def inform(links,via='bot'):
 u=cli(['auth','status','--json'])['identities']['user']
 assert u['status']=='ready' and u['userName']=='纪鸣飞' and u['openId'].startswith('ou_')
 msg='**工程包和文档都补齐了。**\n\n三条视频下方各有一份工程 ZIP 和一份操作与验收 PDF。点下面的片名就能定位到附件。\n\n[04 《汴河一日》｜三维漫游、三视图和 3 个 Blender 角色工程]('+links['04']+')\n\n[08 《听见错音》｜互动扒谱、真实吉他样例和手机盲听]('+links['08']+')\n\n[09 《日蚀线》｜4K 原片、渲染源码和配乐脚本]('+links['09']+')\n\n6 个附件都从原文档下载核对过，和提交文件一致。请完整解压后按 PDF 第一页的说明打开。\n\n[原选题文档]('+base+')　·　[完整交付文档]('+room+')'
 args=['im','+messages-send','--as',via,'--user-id',u['openId'],'--markdown',msg,'--idempotency-key','mf-04-08-09-zips-pdfs-20261214']
 label='补交/飞书通知'
 if Path(label+'.json').exists():out=rd(label)['data']
 else:
  cli(args+['--dry-run'])
  out=cli(args,label)
 mid=out['message_id']
 assert mid.startswith('om_')
 res=cli(['im','+messages-mget','--as',via,'--message-ids',mid,'--no-reactions'],'补交/通知回读')
 raw=json.dumps(res,ensure_ascii=False)
 assert mid in raw and room in raw and all(t in raw for t in links.values())
 print('私信及链接核验成功')
if __name__=='__main__':
 if 'local' in sys.argv:local()
 if 'final' in sys.argv:inform(audit())
 if 'audit' in sys.argv:audit()
