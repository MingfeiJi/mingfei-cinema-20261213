from pathlib import Path
import hashlib,csv,subprocess as sp
p=Path('/Users/temptrip/Movies/鸣飞放映室-20261213/.本机/收片')
M=Path(__file__).resolve().parents[3];T=Path(__file__).resolve().parent
s=M.parent/'04-花过虹桥-27个双机位场景'
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
for f in (s/'镜头').glob('2[12]-*.blend'):
 assert sha(f)==sha(p/'大屏/镜头'/f.name)
with (p/'大屏/测试/原生画格-360.csv').open(encoding='utf-8-sig')as r:files=list(csv.reader(r))[1:]
assert len(files)==360
n=0
for scena,idx,w,h,b,sig in files:
 if scena not in ('21-千盏','22-汴京月'):continue
 assert (w,h)==('3840','2160')
 f=p/'大屏/帧'/scena/('%05d.png'%int(idx));assert f.stat().st_size==int(b) and sha(f)==sig
 out=T/'街景'/scena/f.name;out.parent.mkdir(exist_ok=True,parents=True)
 if not out.exists():sp.run(['cp','-c',f,out],check=True)
 assert sha(out)==sig;n+=1
assert n==141
print(n,'同机位已验')
