from pathlib import Path
import os,subprocess as sp,shutil,json,hashlib
T=Path(__file__).resolve().parent;P=T.parent;D=T/'柔颊'
reserve=D/'恢复';reserve.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def clone(a,b):
 assert a.is_file() and not a.is_symlink() and not b.exists()
 b.parent.mkdir(exist_ok=True,parents=True)
 sp.run(['cp','-c',a,b],check=True)
def prior(a):
 b=reserve/a.relative_to(P)
 if not b.exists():clone(a,b)
 return b
assert not [j for j in (P/'竖帧').glob('25-*/*.png') if j.stem.isdigit()],'25号镜头已经开机，应重新安排补拍'
records={}
for k in [25,5,26,24]:
 for z,loc in [('双',P/'片场/镜头'),('单',P/'镜头')]:
  a=next((D/z).glob('%02d-*.blend'%k));dst=loc/a.name
  assert not dst.is_symlink() and a.stat().st_size>25000000
  info=json.loads(a.with_suffix('.json').read_text())
  assert len(info)>=1
  saved=prior(dst)
  assert sha(saved)==sha(dst) or sha(dst)==sha(a)
  records[str(dst.relative_to(P))]=dict(source=str(a.relative_to(P)),before=sha(saved),after=sha(a),stats=info)
for name,v in records.items():
 dst=P/name;src=P/v['source']
 if sha(dst)==v['after']:continue
 assert sha(dst)==v['before']
 u=dst.with_suffix('.准备')
 clone(src,u)
 assert sha(u)==v['after']
 u.replace(dst)
 print('表演修正',name,dst.stat().st_size,flush=True)
for name in ('制作/countenance.py','片场/制作/countenance.py','大屏/制作/countenance.py'):
 f=P/name
 bak=prior(f)
 old=bak.read_text()
 k="     raise1=sm(407,441,y)*(1.-down)"
 rep="""     # 嘴角以外，上唇、下唇两边的运动连续过渡到颊部。中央唇口仍可分开。
     mid=448.-4.3*min(1.13,z/48.)**2
     down=mix(down,sm(-12.,12.,y-mid),sm(34.5,44.,z))
"""+k
 assert old.count(k)==1
 newer=old.replace(k,rep)
 compile(newer,name,'exec')
 assert f.read_text() in (old,newer)
 if f.read_text()==old:
  temp=f.with_suffix('.改');temp.write_text(newer);temp.replace(f)
 print('对应曲线',name,sha(f)[:12])
(D/'生效.json').write_text(json.dumps(records,ensure_ascii=False,indent=1))
