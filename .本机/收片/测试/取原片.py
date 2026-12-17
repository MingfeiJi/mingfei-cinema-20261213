"""把本次项目的未改动相机画格和新画格合并，避免云盘在编码中收回读盘权限。"""
from pathlib import Path
import os,sys,subprocess as sp,struct,json,shutil,itertools,time
from 复用 import H,P,clone
sys.path.insert(0,str(P/'制作'))
from score import cuts
def expected(scene):
 hi=scene=='大屏/帧'
 jobs=json.loads((P/'大屏/测试/全片.json').read_text()) if hi else list(cuts.values())
 for job in jobs:
  if job['key'] in (5,24,25,26):continue
  frames=job['frames'] if hi else range(1,job['frames']+1)
  for f in frames:yield Path(scene)/cuts[job['key']]['slug']/('%05d.png'%f)
def check(p):
 with p.open('rb') as f:
  h=f.read(24)
  assert h[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',h[16:24]) in ((1920,1080),(1080,1920),(3840,2160)),p
  f.seek(-12,2);assert f.read()[4:8]==b'IEND'
def mount(name):
 rows=list(expected(name))
 rest=[];fail=[]
 for k in rows:
  try:
   p,q=H/k,P/k
   if not q.exists():
    if p.stat().st_flags&0x40000000:rest.append(k);continue
    clone(p,q)
   assert not q.is_symlink()
   check(q)
  except Exception as e:
   print('读取待复核',k,str(e)[:90],flush=True);rest.append(k)
 print(time.ctime(),name,'应取',len(rows),'待取',len(rest),flush=True)
 for i in range(0,len(rest),90):
  if shutil.disk_usage(P).free<6*1024**3:raise RuntimeError('剩余空间低于六 GB')
  group=rest[i:i+90]
  for k in group:
   if (H/k).stat().st_flags&0x40000000:
    try:sp.run(['brctl','download',str(H/k)],timeout=15,stdout=sp.DEVNULL,stderr=sp.DEVNULL)
    except Exception:pass
  for k in group:
   try:
    p,q=H/k,P/k
    if p.stat().st_flags&0x40000000:
     r=sp.run(['head','-c','24',str(p)],capture_output=True,timeout=145)
     if r.returncode:raise RuntimeError('读入失败')
    clone(p,q);check(q)
   except Exception as e:print('画格被移除',str(e)[:110],flush=True);fail.append(str(k))
  print(name,'完成',min(i+90,len(rest)),'/',len(rest),'未完成',len(fail),flush=True)
 print(time.ctime(),name,'已比对',len(rows)-len(fail),flush=True)
 return fail
if __name__=='__main__':
 fail=[]
 for z in sys.argv[1:]:fail.extend(mount(z))
 assert not fail,fail[:8]
