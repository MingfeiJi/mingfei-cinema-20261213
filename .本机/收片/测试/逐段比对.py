"""比对原始解码的每一帧哈希，确保供剪辑的 54 段没有少帧、错一帧或二次压缩。"""
from pathlib import Path
import subprocess as sp,hashlib,tempfile,json,sys,csv
from 打包 import H
sys.path.insert(0,str(H/'制作'))
from score import cuts
def check(p):
 rows=sp.check_output(['ffmpeg','-nostdin','-xerror','-v','error','-threads','3','-i',str(p),'-an','-map','0:v:0','-vsync','0','-f','framehash','-hash','sha256','-'],text=True).splitlines()
 series=[q.rsplit(',',1)[-1].strip() for q in rows if q and q[0]!='#']
 assert all(len(q)==64 for q in series)
 return series
def match(up):
 name='竖屏' if up else '横屏'
 f=H/'成片'/('花过虹桥'+('-竖屏' if up else '')+'-无歌词.mp4')
 source=check(f)
 assert len(source)==2160
 records=[]
 for j,x in cuts.items():
  sl=x['slug'];m=x['start'];n=x['frames'];p=H/'剪辑'/(name+'镜头')/(sl+'.mp4')
  seg=check(p)
  assert len(seg)==n,(sl,len(seg),n)
  bad=sum(a!=b for a,b in zip(seg,source[m:m+n]))
  assert not bad,(sl,bad)
  records.append([sl,m,n,m+n,bad,hashlib.sha256(''.join(seg).encode('ascii')).hexdigest()])
 with (H/'核验'/('分镜逐帧一致性-'+name+'.csv')).open('w',encoding='utf-8-sig',newline='') as stream:
  w=csv.writer(stream);w.writerow(['镜头','首帧','帧数','下一镜起点','与无歌词版不一致的画格数','逐帧 SHA-256 序列摘要']);w.writerows(records)
 print(name,'与无歌词版逐帧相同',len(records),sum(r[2] for r in records),flush=True)
if __name__=='__main__':match('--vertical' in sys.argv)

