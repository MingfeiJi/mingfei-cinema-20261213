"""把解说和歌唱分开。供换声与时间线重建用。"""
from pathlib import Path
D=Path(__file__).resolve().parents[1]
def parse(t):
 h,m,s,i=map(int,t.replace(',',':').split(':'))
 return h*3600.+m*60.+s+i/1000.
for title in ['这一枝不卖','第三声从哪儿来']:
 story=title=='这一枝不卖'
 pieces=(D/(title+'.srt')).read_text(encoding='utf-8-sig').strip().split('\n\n')
 out=[]
 for item in pieces:
  _,t,txt=item.splitlines()
  a=parse(t.split(' --> ')[0])
  if story and a>=31.:continue
  if not story and (33<=a<39.58 or a>=61):continue
  out.append('%d\n%s\n%s\n'%(len(out)+1,t,txt))
 assert len(out)==(14 if story else 20)
 (D/(title+'-解说.srt')).write_text('\n'.join(out)+'\n')
 print(title,len(out))
