from pathlib import Path
import os,sys,json,hashlib
T=Path(__file__).resolve().parent;P=T.parent;D=T/'明眸'
sys.path.insert(0,str(P/'制作'))
import turn
actors={'花娘':[9],'茶娘':list(range(9,29)),'罗娘':[27]+list(range(68,91)),'船工':list(range(68,72))}
(D/'转台补片.json').write_text(json.dumps(actors,ensure_ascii=False))
orig=turn.choose
def model(n):
 turn.H=P
 try:return orig(n)
 finally:turn.H=D/'转灯'
turn.H=D/'转灯';turn.choose=model
for name,nums in actors.items():
 os.environ['ANGLE']=','.join(map(str,nums))
 turn.circle(name)
 check=[turn.H/'群像/角度'/name/('%03d.jpg'%v)for v in nums]
 assert all(p.is_file() and p.stat().st_size>75000 for p in check)
 print('已拍',name,len(check),flush=True)
