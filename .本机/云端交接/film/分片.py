"""给放映室的大文件留下一份可续传的接收记录。使用当前用户已经登录的 lark-cli。
追加包只在本次制作的标题内落块。更换包在新文件合成后才绑定，不影响原文件观看。
"""
from assets import *
from roundtrip import digest,probe,report
import tempfile,hashlib,uuid,zlib,fcntl
from datetime import datetime
from contextlib import contextmanager
P=Path('/Users/temptrip/Movies/鸣飞放映室-20261213/.本机/收片')
T=P/'测试'
DOC=url.rsplit('/',1)[1]
base='/open-apis/docx/v1/documents/'+DOC+'/blocks/'
media='/open-apis/drive/v1/medias/upload_'
ledger=D/'续传';ledger.mkdir(mode=0o700,exist_ok=True)
class Stalled(Exception):pass
@contextmanager
def doclock():
 with (ledger/'.改动锁').open('a') as lk:
  fcntl.flock(lk,fcntl.LOCK_EX)
  try:yield
  finally:fcntl.flock(lk,fcntl.LOCK_UN)
def seal(path,d):
 tmp=path.with_suffix('.tmp')
 tmp.write_text(json.dumps(d,ensure_ascii=False,indent=1))
 tmp.chmod(0o600);tmp.replace(path)
def rd(p):return json.loads(p.read_text())
def clean(s):return re.sub(r'[a-zA-Z0-9_-]{14,}','[…]',str(s))[:235]
def api(method,route,body=None,params=None,file=None,attempts=1,timeout=65,dry=False):
 assert route.startswith((media,base))
 cmd=['lark-cli','api',method,route,'--as','user']
 if params is not None:cmd+=['--params',json.dumps(params,separators=(',',':'))]
 if body is not None:cmd+=['--data','-']
 if file:cmd+=['--file','file=./'+str(file)]
 if dry:cmd.append('--dry-run')
 for i in range(attempts):
  try:
   r=sp.run(cmd,input=json.dumps(body,ensure_ascii=False) if body is not None else None,capture_output=True,text=True,timeout=timeout)
   x=json.loads(r.stdout) if r.stdout.strip() else {}
   if r.returncode==0 and x.get('ok')is True:return x.get('data') or {}
   er=x.get('error',{})
   info=clean(' '.join(str(er.get(k,''))for k in ['code','type','subtype','message']))or 'lark-cli'
   if not info.strip():info=clean(r.stderr)
  except (ValueError,sp.TimeoutExpired)as e:info=e.__class__.__name__
  print('未完成',method,route.rsplit('/',1)[1]if route.startswith(media)else '文档块',i+1,info,flush=True)
  if i+1<attempts:
   wait=min(90.,3.*1.94**i);time.sleep(wait)
 raise Stalled(info)
def take(docid):
 data=api('GET',base+docid,attempts=4)['block'];assert data['block_id']==docid
 return data
def fileid(wrapper):
 b=take(wrapper);assert b['block_type']==33 and len(b['children'])==1 and b['parent_id']==DOC
 return b['children'][0]
def fingerprint(value):return hashlib.sha256(value.encode()).hexdigest()
def upload(src,name,w,db):
 size=src.stat().st_size
 if 'bound_token'in w:return
 if 'up' not in w:
  d=api('POST',media+'prepare',dict(file_name=name,parent_node=w['inner'],parent_type='docx_file',size=size,extra=json.dumps(dict(drive_route_token=DOC),separators=(',',':'))),attempts=3)
  assert d.get('upload_id') and int(d['block_num'])*int(d['block_size'])>=size
  w.update(up=d,done={});seal(db,w)
 block=int(w['up']['block_size']);total=int(w['up']['block_num']);assert 0<(total-1)*block<size<=total*block
 assert total<700 and block>=2097152
 print('按原位置续传',name,len(w['done']),'/',total,flush=True)
 start=time.monotonic();amt=0
 with src.open('rb')as s,tempfile.TemporaryDirectory(dir=ledger)as folder:
  temp=Path(folder)/'slice.bin'
  for j in range(total):
   part=s.read(block)
   assert len(part)==min(block,size-j*block)
   sig=hashlib.sha256(part).hexdigest()
   if str(j) in w['done']:
    assert sig==w['done'][str(j)];continue
   temp.write_bytes(part)
   query={'upload_id':w['up']['upload_id'],'seq':str(j),'size':str(len(part))}
   api('POST',media+'part',query,file=temp.relative_to(D),attempts=8,timeout=171)
   amt+=len(part);w['done'][str(j)]=sig;seal(db,w)
   print('分片',j+1,'/',total,round((j+1)*100/total,2),'%',round(amt/max(1.,time.monotonic()-start)/1e6,3),'MB/s',time.strftime('%H:%M:%S'),flush=True)
   if 'LIMITPARTS' in os.environ and j+1>=int(os.environ['LIMITPARTS']):
    print('前几片已安全写入，可继续',flush=True)
    return
  assert not s.read(1) and len(w['done'])==total
 assert w['sha']==digest(src)
 d=api('POST',media+'finish',dict(upload_id=w['up']['upload_id'],block_num=total),attempts=3,timeout=180)
 assert d.get('file_token')
 w['bound_token']=d['file_token'];seal(db,w)
 print('已合片',name,flush=True)
def createid(w,db,heading):
 rev,front=fresh('放置-'+db.stem+'-'+time.strftime('%H%M%S'))
 bid=anchor(heading,front)
 root=take(DOC);kids=root['children'];idx=kids.index(bid)+1
 assert idx<len(kids)
 if w.get('where'):
  assert w['where']['before']==bid
  if kids[idx]!=w['where']['after']:raise Stalled('该位置已经有新的块，先核对归属')
 where=dict(before=bid,after=kids[idx],rev=rev,idx=idx,request=str(uuid.uuid4()))
 w['where']=where;seal(db,w)
 params={'document_revision_id':rev,'client_token':where['request']}
 body={'children':[{'block_type':23,'file':{'view_type':1}}],'index':idx}
 api('POST',base+DOC+'/children',body,params,dry=True)
 data=api('POST',base+DOC+'/children',body,params)
 seal(ledger/(db.stem+'-位置.json'),data)
 assert len(data['children'])==1
 v=data['children'][0];assert v['block_type']in [23,33]
 if v['block_type']==23:
  inner=v['block_id'];wrap=v['parent_id']
 else:
  wrap=v['block_id'];inner=fileid(wrap)
 w.update(inner=inner,wrap=wrap,prev=None);seal(db,w)
 assert take(DOC)['children'][idx-1:idx+2]==[bid,wrap,kids[idx]]
 assert fileid(wrap)==inner and not take(inner).get('file',{}).get('token')
def attach(src,name,w,db):
 assert 'bound_token'in w
 parent=fileid(w['wrap']);assert parent==w['inner']
 item=take(parent);assert item['block_type']==23 and item['parent_id']==w['wrap']
 prior=item.get('file',{}).get('token')
 if prior==w['bound_token']:return
 assert (fingerprint(prior) if prior else None)==w['prev'],'目标附件有其他改动'
 rev,x=fresh('接回-'+db.stem+'-'+time.strftime('%H%M%S'))
 if prior:assert ftag(name,x)and prior in ftag(name,x)[0],'旧附件位置已变化'
 assert 'id="'+parent+'"'in x
 if 'replace_id'not in w:
  w['replace_id']=str(uuid.uuid4());seal(db,w)
 params={'document_revision_id':rev,'client_token':w['replace_id']}
 body={'requests':[{'block_id':parent,'replace_file':{'token':w['bound_token']}}]}
 api('PATCH',base+'batch_update',body,params,dry=True)
 api('PATCH',base+'batch_update',body,params,timeout=130)
 after,y=fresh('接回后-'+db.stem+'-'+time.strftime('%H%M%S'))
 assert set(re.findall(r' id="([^"]+)"',x))<=set(re.findall(r' id="([^"]+)"',y))
 assert tokens(x)-{prior}<=tokens(y)
 assert ftag(name,y)and w['bound_token']in ftag(name,y)[0]
 assert 'size="'+str(src.stat().st_size)+'"'in ftag(name,y)[0] and y.count('name="'+html.escape(name,quote=True)+'"')==1
 print('绑定完成，保留其他内容',after,name,flush=True)
def textappend(part,title,anchorpoint):
 # 仅插入本次工程的说明，不在这里重复传送整包。
 rev,x=fresh('附文-'+part+'-'+time.strftime('%H%M%S'))
 article=Path(part+'.xml').read_text()
 if anchorpoint and not title in x:
  expected=anchor(anchorpoint,x)
  text=re.sub(r'<figure[^>]*>.*?</figure>','',article,flags=re.S)
  assert text.count('<h2')==1 and '<source 'not in text
  block=Path(part+'-text.xml');block.write_text(text)
  insert(block,expected,rev)
  r,y=fresh('附文验-'+part+'-'+time.strftime('%H%M%S'))
  assert tokens(x)<=tokens(y) and title in y and y.count('<img ')>=x.count('<img ')+text.count('<img ')
  assert set(re.findall(r' id="([^"]+)"',x))<=set(re.findall(r' id="([^"]+)"',y))
  return anchor(title,y)
 return anchor(title,x)
def insert(path,anchorid,rev):
 cmd=['lark-cli','docs','+update','--as','user','--doc',url,'--command','block_insert_after','--doc-format','xml','--block-id',anchorid,'--revision-id',str(rev),'--content','@./'+str(path)]
 for sfx in (['--dry-run'],[]):
  t=sp.run(cmd+sfx,capture_output=True,text=True)
  if not sfx:Path(path.stem+'-'+time.strftime('%H%M%S')+'.result').write_text(t.stdout+'\n'+t.stderr)
  if sfx and t.returncode:raise Stalled(clean(t.stderr+t.stdout))
def slot(part,commit=True):
 k=part[-1] if part.startswith('kit') else '合辑' if part=='bundle'else '幕后'
 state=rd(T/('已验'+k+'.json'))
 if k=='幕后':assert state['offline']
 source=P/'交付'/state.get('name',('一声千里-幕后.zip'if k=='幕后' else'三作大屏与手机完整工程.zip'))
 sha=state['sha256'];assert digest(source)==sha and source.stat().st_size==state['bytes']
 if k in ('1','2'):
  sp.run(['python3','deliver.py',k,'--dry'],check=True)
 title={'1':'01　看片、漫游和发布','2':'02　重剪视频和声音','幕后':'用自己的声音讲这一段'}.get(k)
 insertion='四个压缩包可以单独解压' if k in ('1','2') else None
 plate=Path(part+'.xml')
 original=plate.read_text()
 tags=re.findall('<source path="@(.*?)" name="(.*?)"',original)
 [(current,fn)]=[(path,n)for path,n in tags if n.endswith('.zip')]
 fname=html.unescape(fn)
 basename='新包-'+part+'-'+sha[:15]+'.zip'
 obj=Path(basename)
 if not obj.exists():sp.run(['cp','-c',source,obj],check=True)
 assert digest(obj)==sha
 db=ledger/(obj.stem+'.json')
 label=part+'-'+time.strftime('%H%M%S')
 rev,x=fresh('查位置-'+label)
 tag=ftag(fname,x)
 receipt=rd(report).get(fname)
 if tag and receipt and receipt['sha256']==sha and receipt['id_digest']==fingerprint(re.search('token="([^"]+)"',tag[0])[1]):
  print('已收到，无须重复',fname);return
 if db.is_file():w=rd(db)
 else:w=dict(sha=sha,name=fname,block_label=title,bytes=state['bytes'])
 assert w['sha']==sha and w['name']==fname
 if not w.get('inner'):
  if k in ('3','4','合辑'):
   assert tag and receipt and x.count('name="'+fn+'"')==1
   mark=re.search(r'<figure\b[^>]*>\s*<source\b[^>]*name="'+re.escape(fn)+r'"[^>]*/>\s*</figure>',x)[0]
   outer,inner=re.findall(r' id="([^"]+)"',mark)
   assert fileid(outer)==inner
   v=take(inner);old=v['file']['token']
   assert old in tag[0] and receipt['id_digest']==fingerprint(old)
   w.update(inner=inner,wrap=outer,prev=receipt['id_digest'])
   if commit:seal(db,w)
  else:
   assert title and not tag
   if not commit:print('可追加',fname,title,source.stat().st_size,flush=True);return
   with doclock():
    textappend(part,title,insertion)
    createid(w,db,title)
 if not commit:
  print('原块可用',part,fname,source.stat().st_size,flush=True)
  return
 if 'bound_token'not in w:
  v=take(w['inner'])
  assert v['block_type']==23 and v['parent_id']==w['wrap']
  prev=v.get('file',{}).get('token')
  assert (fingerprint(prev)if prev else None)==w['prev']
 upload(source,fname,w,db)
 if 'bound_token' not in w and ('LIMITPARTS'in os.environ):return
 with doclock():attach(source,fname,w,db)
 if current!='./'+basename:
  plate.with_name('保留-'+label+'.xml').write_text(original)
  plate.write_text(original.replace('path="@'+current+'"','path="@./'+basename+'"',1))
 for turn in range(4):
  probe([part])
  if rd(report).get(fname,{}).get('sha256')==sha:break
 assert rd(report)[fname]['sha256']==sha
 w['done_at']=time.strftime('%Y-%m-%d %H:%M:%S');seal(db,w)
 print('整包回读通过',part,fname,state['bytes'],flush=True)
if __name__=='__main__':
 for tag in sys.argv[1:]:
  if tag.startswith('-'):continue
  assert tag in ('kit1','kit2','kit3','kit4','making','bundle')
  slot(tag,'--test' not in sys.argv)
