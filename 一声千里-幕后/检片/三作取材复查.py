"""只核对实用的 398 帧，按剪辑表直接读取帧号，逐帧解码比对。"""
import csv,subprocess as sp,json,os
from pathlib import Path
M=Path(__file__).resolve().parents[1];P=M.parent/'.本机/收片'
cuts=list(csv.reader((M/'第三声从哪儿来-剪辑点.csv').open(encoding='utf-8-sig')))[1:]
take=Path('成片/花过虹桥-竖屏-无歌词.mp4')
def frames(src,st,n):
 ff=['ffmpeg','-nostdin','-v','error','-threads','2','-filter_threads','1','-ss',str(st/24.),'-i',src,'-an','-frames:v',str(n),'-fps_mode','passthrough','-threads','1','-f','framemd5','pipe:1']
 v=[s.split()[-1]for s in sp.check_output(ff,text=True).splitlines() if s and not s.startswith('#')]
 assert len(v)==n
 return v
checks={}
for e in cuts:
 if e[3]!=take.name:continue
 n=int(e[1])-int(e[0]);q=int(e[4])
 older=frames(P/'测试/明眸/接光前'/take,q,n);now=frames(P/take,q,n)
 changed=[q+i for i in range(n) if older[i]!=now[i]]
 print('引用帧',q,n,'改变',len(changed),flush=True)
 checks[e[-1]]=[q,n,changed]
assert sum(v[1]for v in checks.values())==398
(M/'检片/三作素材核对.json').write_text(json.dumps(checks,ensure_ascii=False,indent=1))
