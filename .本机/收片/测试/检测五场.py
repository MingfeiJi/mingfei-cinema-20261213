import sys,csv
from pathlib import Path
from io import StringIO
P=Path(__file__).resolve().parents[1];D=P/'测试/口形检查/重算'
src=P/'制作/check_scenes.py'
original=P/'核验/场景检查.csv'
code=src.read_text().replace("with (store/'场景检查.csv')", "checks=[z for z in checks if z[0].name.startswith(('05-','24-','25-','26-','花娘-金线开妆'))]\nwith (D5/'五场.csv')")
exec(compile(code,str(src),'exec'),dict(__file__=str(src),D5=D))
def read(a):
 with a.open(encoding='utf-8-sig',newline='')as f:return list(csv.reader(f))
table=read(original);parts=read(D/'五场.csv')
assert table[0]==parts[0] and len(table)==31 and len(parts)==6
for row in parts[1:]:
 idx=next(k for k in range(1,31) if table[k][0]==row[0])
 old=table[idx]
 print('变动',row[0],[(a,b,c)for a,b,c in zip(table[0],old,row) if b!=c],flush=True)
 assert row[-1]=='通过' and row[-2]=='0' and old[:12]==row[:12]
 table[idx]=row
with (D/'场景检查.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(table)
