from pathlib import Path
from 接回表演 import clone,sha
import time,sys,csv,json,subprocess as sp
T=Path(__file__).resolve().parent
P=T.parent;D=T/'明眸'
def record(p):
 return json.loads(p.read_text())
def camera():
 doc=Path('核验')/'摄影机检查.csv'
 new=P/'片场'/doc
 table=list(csv.reader(new.open(encoding='utf-8-sig')))[1:]
 assert len(table)==27 and sum(int(row[2]) for row in table)==2160
 for row in table:assert int(row[-1])==(P/'片场/镜头'/(row[1]+'.blend')).stat().st_size
 old=P/doc
 save=D/'修改前'/doc
 if not save.exists():clone(old,save)
 oldtable=list(csv.reader(save.open(encoding='utf-8-sig')))[1:]
 assert [r[:-1]for r in oldtable]==[r[:-1]for r in table]
 assert sum(a[-1]!=b[-1]for a,b in zip(oldtable,table))==19
 if sha(old)!=sha(new):
  assert sha(old)==sha(save)
  tmp=D/'摄影机检查.csv';clone(new,tmp);tmp.replace(old)
 print('机位 27 组，文件尺寸全部相符',flush=True)
def validate_eyes(finish=False):
 a={};total=0;paths=sorted(D.glob('签收-*.csv'))
 assert len(paths)==9
 for path in paths:
  tag=path.stem.split('-')[1]
  folder=next((P/('竖帧' if '竖' in tag else '帧')).glob(tag[-2:]+'-*'))
  with path.open(encoding='utf-8-sig',newline='')as f:data=list(csv.reader(f))[1:]
  for row in data:
   x=int(row[0])
   assert float(row[2])<.09
   assert int(row[7])==0 and float(row[6])<3.25 and float(row[8])<.008
   rel=folder.relative_to(P)/('%05d.png'%x)
   assert sha(D/'原底'/rel)==row[9],rel
   assert sha(P/rel)==row[10],rel
  a[tag]=[int(data[0][0]),int(data[-1][0]),len(data),max(float(d[1])for d in data),max(float(d[2])for d in data)];total+=len(data)
 assert total==256
 print('签收检查',len(a),total,flush=True)
 r=record(D/'转台替换核对.json')
 assert len(r)==49 and len(list((P/'群像/角度').rglob('*.jpg')))==480
 for rel,before,after in r:
  assert sha(D/'修改前'/rel)==before and sha(P/rel)==after
 actors={}
 for actor in ('花娘','茶娘','船工','罗娘','素胎','赠花'):
  if actor=='赠花' and not finish: continue
  def peak(data):
   valid=[v for v in data if actor=='赠花'or v[0]<=21 or v[0]>=75]
   return max(float(j[1][0]) for j in valid)
  file='转台眼验-'+actor+'.json'
  orig=record(D/'修改前'/file);current=record(D/file)
  assert len(orig)==len(current)==(168 if actor=='赠花' else 96)
  actors[actor]=[peak(orig),peak(current)]
  assert peak(current)<.09,(actor,peak(current))
 print('逐角度及赠花',actors,flush=True)
 if finish:
  assert '完成 赠花' in (D/'续拍.log').read_text()
  mp4=P/'成片/花娘-转身赠花.mp4'
  assert sha(mp4)!=sha(D/'修改前'/mp4.relative_to(P))
  (D/'合成通过.json').write_text(json.dumps({'眼睛校正':a,'转台和试镜':actors,'签收帧':total,'转台补片':len(r),'试镜摘要':sha(mp4)},ensure_ascii=False,indent=1))
 return total
if __name__=='__main__':
 camera();validate_eyes('齐片' in sys.argv)
