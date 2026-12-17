from addpacks import *
for i in range(120):
 if any(out.glob('工程包04*.xml')) or any(out.glob('工程包09*.xml')):break
 time.sleep(2)
time.sleep(6)
d=fetch(base,'补交/传输状态'+clockid())
for n in ['09','04']:
 if not any(out.glob('工程包'+n+'*.xml')) and not ftag(parts(n,d),arfile(n).name):
  stage(n)
  break
