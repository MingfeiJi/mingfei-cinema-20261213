import json,os,subprocess as sp,re,html,time,pathlib,hashlib,sys
import concurrent.futures as cf
from pathlib import Path
os.umask(0o077)
os.environ.update(LARKSUITE_CLI_NO_UPDATE_NOTIFIER='1',LARKSUITE_CLI_NO_SKILLS_NOTIFIER='1')
base='https://vvgz196r3dd.feishu.cn/docx/MQLhdtOgdoIi5ZxnALLcbfwqnGb'
room='https://my.feishu.cn/docx/HE4Xd6T39o7Vdrx8l0zcV7Vlnbh'
def save(name,obj):
 Path(name+'.json').write_text(json.dumps(obj,ensure_ascii=False,indent=1))
def rd(name):return json.loads(Path(name+'.json').read_text())
def clean(x):return re.sub(r'[a-zA-Z0-9_-]{17,}','…',str(x))
def cli(args,label=None,stdin=None,timeout=300):
 p=sp.run(['lark-cli']+args,capture_output=True,input=stdin,text=True,timeout=timeout)
 if p.returncode:
  print('错误',p.returncode,clean(p.stderr+p.stdout)[:550],flush=True);raise RuntimeError(label)
 j=json.loads(p.stdout)
 if label:save(label,j)
 return j.get('data',j)
def fetch(target=base,tag='check'):
 d=cli(['docs','+fetch','--as','user','--doc',target,'--detail','full'],tag)['document']
 print(tag,d['revision_id'],len(d['content']),d['content'].count('<source '),flush=True)
 return d
def settings(t,name):
 a=cli(['drive','+permission-get-setting','--as','user','--token',t],'权限'+name)
 print(name,clean(a)[:550])
names={'04':'汴河一日 · 39 秒游览重制版.mp4','08':'听见错音 · 4K 钢琴对听.mp4','09':'日蚀线 · 56 秒满幅 4K.mp4'}
def getsrc(x,n):
 items=[a for a in re.findall('<source [^>]*>',x) if 'name="'+names[n]+'"' in a];assert len(items)==1
 return dict(re.findall('([a-z-]+)="([^"]*)"',items[0]))
def fingerprint(txt):return hashlib.sha256(txt.encode()).hexdigest()
def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''): h.update(b)
 return h.hexdigest()
def orig():
 a=fetch(room,'放映室')
 for n,name in names.items():
  src=getsrc(a['content'],n)
  receipt=rd('../roundtrip')[name]
  print(n,name,src['size'],receipt['size']==int(src['size']),receipt['id_digest']==fingerprint(src['token']))
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4)as pool:
  fs=[pool.submit(fetch,base,'原表'),pool.submit(orig),pool.submit(settings,room,'放映室'),pool.submit(settings,base,'总表')]
  for f in fs:f.result()
 print('原文相同',rd('原表')['data']['document']==rd('../提交核对-总表')['data']['document'])
