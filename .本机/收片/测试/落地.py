"""把校验过的新包按目录映射到只读验看台。确认原包每个需要动的文件未变，才在原路径完成原子替换。
如果后续需要回到补拍前，变更的老文件和 ZIP 原件仍保留在本机工作底稿中。
"""
from pathlib import Path
import hashlib,sys,os,re,zipfile,time,subprocess as sp,shutil,json
from 打包 import H,names,filehash,take
P=H;O=P.parent.parent;T=P/'测试';Q=T/'虚拟交付';old=T/'替换前'
N={**names,0:'三作大屏与手机完整工程'}
def clone(a,b):
 assert a.is_file() and not (a.is_symlink() or b.exists() or b.is_symlink())
 b.parent.mkdir(parents=True,exist_ok=True);sp.run(['cp','-c',str(a),str(b)],check=True)
def sha(p):
 assert p.is_file() and not p.is_symlink(),p
 with p.open('rb')as f:return filehash(f)
def read(b):
 lines=b.decode('utf-8').strip().splitlines()
 result={path:h for h,path in [k.split('  ',1)for k in lines]}
 assert len(lines)==len(result) and all('..' not in Path(p).parts and not p.startswith('/') for p in result)
 return result
def precheck(i):
 target=N[i];rel=Path('压缩包')/(target+'.zip');sig='SHA256SUMS.txt'
 book=T/('初始包-'+str(i)+'.json')
 if not book.is_file():
  zipin=O/rel
  with zipfile.ZipFile(zipin)as z:
   code=z.read(target+'/'+sig)
   assert code==(O/target/sig).read_bytes(),target
  meta=read(code)
  book.write_text(json.dumps(dict(package=sha(zipin),files=meta,ledger=hashlib.sha256(code).hexdigest()),ensure_ascii=False,indent=1))
 else:meta=json.loads(book.read_text())['files']
 return json.loads(book.read_text())
def prep(i,action):
 target=N[i];rel=Path('压缩包')/(target+'.zip');sig='SHA256SUMS.txt'
 was=precheck(i);oldmap=was['files']
 if action=='初录':return print(target,len(oldmap),'建立原件摘要',flush=True)
 src=P/'交付'/rel.name
 data=json.loads((T/('已验'+(str(i) if i else '合辑')+'.json')).read_text())
 assert data['bytes']==src.stat().st_size and data['sha256']==sha(src)
 assert data['name']==rel.name
 entries={k:P/'待装'/k for k in oldmap} if i==0 else take(i)
 with zipfile.ZipFile(src)as z:
  newledger=z.read(target+'/'+sig)
  newmap=read(newledger)
  assert len(newmap)==len(z.namelist())-1==data['files']
  assert set(newmap)==set(entries) and set(oldmap)==set(entries),(set(entries)-set(oldmap),set(oldmap)-set(entries))
  assert target+'/'+sig in z.namelist()
  for k in newmap:
   if oldmap[k]!=newmap[k]:
    with z.open(target+'/'+k)as f:assert filehash(f)==newmap[k],k
 diff=sorted([k for k in newmap if newmap[k]!=oldmap[k]])
 assert diff
 print('更新',target,len(diff),'/',len(newmap),diff[:10],flush=True)
 (T/('改动-'+str(i)+'.json')).write_text(json.dumps(diff,ensure_ascii=False,indent=1))
 if i==3:
  basefiles={'制作/countenance.py','制作/rouge.py','制作/render.py','核验/场景检查.csv','Blender/花娘-金线开妆.blend','成片/花娘-金线开妆.mp4'}
  addition={'制作/lens.py','制作/turn.py','制作/dual.py','镜头/定妆渲染.json','成片/花娘-转身赠花.mp4','Blender/汴河人物-四人转台.blend','Blender/花娘-转身赠花.blend','合辑/花娘侧听.mp4'}
  assert set(diff)==basefiles|addition,(set(diff)-(basefiles|addition),(basefiles|addition)-set(diff))
  stamp=json.loads((T/'明眸/逐格入场-角色.json').read_text())
  assert all(newmap[k]==v['after'] for k,v in stamp.items())
 if i==4:
  stamp=json.loads((T/'明眸/逐格入场-场景.json').read_text())
  saved={str(Path(k).relative_to('片场')):v['after'] for k,v in stamp.items()}
  assert len(saved)==19 and set(k for k in diff if k.endswith('.blend'))==set(saved)
  assert all(newmap[k]==v for k,v in saved.items())
  assert all(k.startswith(('镜头/','样张/','核验/','制作/')) for k in diff),diff
 if action=='对账':return
 # 每次验看在独立路径以 APFS 写时拷贝装好，禁止用缓存越过校验。
 (Q/'.本机').mkdir(exist_ok=True,parents=True)
 for f,h in newmap.items():
  dest=Q/target/f
  if not dest.exists():clone(entries[f],dest)
  assert sha(dest)==h,(i,f)
 ledger=Path(target)/sig
 if not (Q/ledger).is_file():(Q/ledger).write_bytes(newledger)
 assert (Q/ledger).read_bytes()==newledger
 if not (Q/rel).is_file():clone(src,Q/rel)
 assert sha(Q/rel)==data['sha256']
 if action=='试装':
  print('试装通过',len(newmap),flush=True);return
 assert action=='同步'
 plan=[(Path(target)/f,oldmap[f],newmap[f]) for f in diff]+[(ledger,was['ledger'],sha(Q/ledger)),(rel,was['package'],data['sha256'])]
 assert all(sha(O/f)in (a,b) for f,a,b in plan),'本地有未识别的编辑'
 for f,a,b in plan:
  if sha(O/f)==b:continue
  if not (old/f).exists():clone(O/f,old/f)
  assert sha(old/f)==a
  tmp=O/f.parent/('.本批-'+f.name)
  if not tmp.exists():clone(Q/f,tmp)
  assert sha(tmp)==b and sha(O/f)==a
  tmp.replace(O/f)
 assert sha(O/rel)==data['sha256']
 for f,h in newmap.items():assert sha(O/target/f)==h,f
 print('本机实际交付路径通过',target,len(newmap),data['bytes'],flush=True)
if __name__=='__main__':
 for arg in sys.argv[2:]:prep(int(arg),sys.argv[1])
