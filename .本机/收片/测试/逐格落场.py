import csv,os,subprocess as sp,json,hashlib,sys,time
from pathlib import Path
from 接回表演 import clone,sha
T=Path(__file__).resolve().parent;P=T.parent;D=T/'明眸'
for root in sys.argv[1:]:
 a='Blender' if root=='角色' else '片场/镜头'
 report=D/('逐格入场-'+root+'.json');data={}
 if root=='角色':assert len(list((D/'场景'/a).glob('*.json')))==2
 else:
  f=D/'双机位逐格.log'
  assert 'Blender quit' in f.read_text() and not 'Error:' in f.read_text()
  source=P/'片场/核验/摄影机检查.csv';base=D/'修改前/片场/核验/摄影机检查.csv'
  if not base.exists():clone(source,base)
  table=list(csv.reader(base.open(encoding='utf-8-sig',newline='')))
  assert len(table)==28
 for item in sorted((D/'场景'/a).glob('*.json')):
  e=json.loads(item.read_text());src=P/e['src'];latest=item.with_suffix('.blend');prior=D/'修改前'/e['src']
  assert item.stem==src.stem and sha(src)in(e['before'],e['after']) and sha(latest)==e['after']
  if not prior.exists():clone(src,prior)
  assert sha(prior)==e['before']
  if sha(src)!=e['after']:
   assert sha(src)==e['before'];t=src.with_suffix('.压片')
   clone(latest,t);assert sha(t)==e['after'];t.replace(src)
  assert sha(src)==e['after']
  data[e['src']]=e
  if a!='Blender':
   idx=int(src.stem[:2]);row=table[idx]
   assert row[1]==src.stem and prior.stat().st_size==int(row[-1]),(idx,row[-1],prior.stat().st_size)
   row[-1]=str(src.stat().st_size)
 if a!='Blender':
  temp=source.with_suffix('.备用')
  with temp.open('w',encoding='utf-8-sig',newline='')as handle:csv.writer(handle).writerows(table)
  assert sha(source)in(sha(base),sha(temp));temp.replace(source)
 assert len(data)>0
 report.write_text(json.dumps(data,ensure_ascii=False,indent=1))
 print(a,'已逐一确认',len(data),[Path(k).stem[:2] for k in data],flush=True)
