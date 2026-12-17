from packs import *
from tempfile import TemporaryDirectory
import traceback
def smoke(n):
 with TemporaryDirectory(dir=out,prefix=n+'复测')as td:
  folder=Path(td)/stems[n]
  with ZipFile(arfile(n))as z:
   assert all(p.startswith(stems[n]+'/') and '..' not in Path(p).parts for p in z.namelist())
   z.extractall(td)
  digests={i[66:]:i[:64] for i in (folder/'SHA256SUMS.txt').read_text().splitlines()}
  for k,h in digests.items():assert sha(folder/k)==h
  summary=dict(n=n,files=len(digests),sha256=sha(arfile(n)))
  for md in folder.rglob('验收.md'):
   for dest in re.findall(r'\]\(([^)]+)\)',md.read_text()):
    if dest.startswith(('http:','https:','#')):continue
    target=(md.parent/urllib.parse.unquote(dest.split('#')[0])).resolve()
    assert target.is_relative_to(folder.resolve()) and target.exists(),dest
  def run(project,args,timeout=160):
   p=sp.run(args,cwd=folder/project,capture_output=True,text=True,timeout=timeout)
   if p.returncode:print(n,clean(p.stderr[-550:]),flush=True)
   p.check_returncode()
   return p.stdout
  if n=='04':
   root=folder/'汴河一日'
   srcs=re.findall(r'(?:src|href|poster)="([^"]*)"',(root/'index.html').read_text())
   for link in srcs:
    if link.startswith('data:'):continue
    f=root/link.split('?')[0]
    assert f.exists(),link
    if f.suffix=='.js':run('汴河一日',['node','--check',str(f.relative_to(root))])
   summary.update(references=len(srcs),blends=len(list(folder.rglob('*.blend'))))
   assert summary['blends']==3
   for model in (folder/'Blender').glob('*.blend'):assert sha(model) in Path('/tmp/mf_blends_ok.txt').read_text()
   print(n,'引用项、JS 语法、Blender 副本校验通过',len(srcs),flush=True)
  if n=='08':
   for fname,num,ns in [('tests/guitarset-trio.json',197,232),('tests/guitarset-12.json.gz',742,1023)]:
    res=json.loads(run('08-听见错音',['node','src/guitar.cjs',fname]))['total']
    assert res['match']==num and res['n']==ns
    print(n,'吉他实录',res['match'],res['n'],flush=True);summary[str(ns)]=res
   ck=run('08-琴谱大屏',['python3','核对.py'])
   sync=json.loads((folder/'08-琴谱大屏/琴键核对.json').read_text())
   assert len(sync['逐音'])==75; summary['keys']=len(sync['逐音'])
   print(n,'4K钢琴复核',summary['keys'],flush=True)
  if n=='09':
   test=run('09-日蚀线',['python3','test.py','--master'])
   ck=run('09-冰环大屏',['python3','核对.py','日蚀线-4K.mp4'])
   summary['master']=test[:450]
   summary['4K']=ck[:550]
   print(n,'宽银幕、4K母片通过',clean(ck[:235]),flush=True)
  save('补交/解压复测'+n,summary)
with cf.ThreadPoolExecutor(2)as pool:
 fs=[pool.submit(smoke,n) for n in sys.argv[1:] or names]
 for f in fs:
  try:f.result()
  except:traceback.print_exc()
