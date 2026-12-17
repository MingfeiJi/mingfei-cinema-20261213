"""回到已验证的空位。要先核对是本次操作的同一文档、同一修订。"""
from 分片 import *
import os,signal
HIST=Path('/Users/temptrip/Documents/鸣飞放映室-首版-20261213/film')
source=P/'交付/三作大屏与手机完整工程.zip'
record=next(D.glob('record-bundle-f*.json'));rec=rd(record);assert rec['bytes']==source.stat().st_size and rec['sha']==digest(source)
name='一声千里 · 三作大屏与手机完整工程.zip'
def span(z):
 r=re.search(r'<figure\b[^>]*>\s*<source\b[^>]*name="'+re.escape(name)+r'"[^>]*/>\s*</figure>',z)
 assert r and z.count(name)==1
 return z[:r.start()],r[0],z[r.end():]
ori=HIST/('see-'+rec['tag']+'.json')
previous=rd(ori)['data']['document']
a,old,c=span(previous['content'])
assert previous['revision_id']==rec['rev']and fingerprint(re.search(r'token="([^"]+)"',old)[1])==rec['prev']
r,doc=fresh('改用分片-'+time.strftime('%H%M%S'))
left,b,right=span(doc)
assert rec['rev']+1==r and 'token=' not in b and 'size="1"'in b and a==left and c==right,(r,left==a,right==c)
wrap,inner=re.findall(r' id="([^"]+)"',b)
assert fileid(wrap)==inner and take(inner)['parent_id']==wrap
print('已确定原占位，其他内容相同',r,flush=True)
tag='新包-bundle-'+rec['sha'][:15]
db=ledger/(tag+'.json')
w=dict(sha=rec['sha'],name=name,block_label='下载合辑与两项独立工程',bytes=rec['bytes'],inner=inner,wrap=wrap,prev=None,before_previous=rec['prev'],prior_rev=rec['rev'])
if db.is_file():
 assert all(rd(db)[k]==v for k,v in w.items())
else:seal(db,w)
if '改续'in sys.argv:
 out=sp.check_output(['ps','-ax','-o','pid=,ppid=,pgid=,command=']).decode()
 mine=[x.split(None,3)for x in out.splitlines() if x.strip() and len(x.split(None,3))==4 and x.split(None,3)[2]=='48587']
 assert set(int(m[0])for m in mine)=={48587,48590,48760,48780}
 assert any('retouch.py bundle' in m[3] and m[0]=='48590'for m in mine)
 assert any('lark-cli' in m[3] and 'docs +update' in m[3] and rec['tag']in m[3]for m in mine if m[0]=='48780')
 raw=sp.check_output(['/usr/sbin/lsof','-o','-p','48780','-F','on']).decode()
 m=re.search(r'o(0[xt][a-fA-F0-9]+)\nn'+re.escape(str(HIST/'revised-bundle-fa4a8c865b4b802.zip')),raw)
 assert m
 pos=int(m[1].replace('0t',''),0)
 assert pos<rec['bytes']//4,pos
 print('上次大包已从头开始，切换到分片',pos,flush=True)
 os.killpg(48587,signal.SIGTERM)
