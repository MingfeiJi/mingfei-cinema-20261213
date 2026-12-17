"""重印后更新三作包，核对 4K、解说、手机与 15 秒底片的对应关系。"""
from pathlib import Path
import os,subprocess as sp,json,hashlib,sys,shutil,time,re
from 落地 import sha
T=Path(__file__).resolve().parent;P=T.parent;S=P/'待装';D=S/'.检查'
def job(*args):
 print(time.ctime(),*args,flush=True)
 sp.run(['python3',*args],cwd=D,check=True)
def refresh():
 a=[]
 for mode in ('大屏','横屏先导','竖屏先导','联映','手机','解说'):
  proof=T/('已印-'+mode+'.json')
  assert proof.is_file()
  if mode in ('联映','手机','解说'):a.append(proof.stat().st_mtime)
  for path,h in json.loads(proof.read_text()).items():
   p=P/path;assert sha(p)==h
   match=S/'04-行舟'/p.name
   if match.is_file():assert sha(match)==h
 assert len(a)==3
 (D/'星河').mkdir(exist_ok=True)
 for label in ['母片','解说','竖屏']:
  proof=json.loads((S/'一声千里'/(label+'核对.json')).read_text());assert proof['画格']==936
 p=S/'一声千里/验收.md';old=p.read_text()
 if '| 6 | 角色补拍' not in old:
  total=round((max(a)-(T/'唇内几何.json').stat().st_mtime)/60)
  used='约 %d 小时 %d 分钟'%(total//60,total%60)
  old=old.rstrip()+'\n| 6 | 角色补拍 | '+used+' | 无额外付费 | 更新问价、赠花的表演，重印全部三版。保留钢琴、冰环、四条分轨和片头。 |\n'
  p.write_text(old)
 job('对照.py')
 job('海报.py','--replace')
 job('整包.py','清单','打包','--list')
def execute():
 if '复核' not in sys.argv:refresh();job('整包.py','打包')
 job('整包.py','核对')
 info=json.loads((D/'整包核对.json').read_text())
 assert info['verified'] and info['files']==160 and info['原件']==11
 final=P/'交付'/info['name']
 if not final.exists():sp.run(['cp','-c',S/info['name'],final],check=True)
 assert sha(final)==info['sha256']
 shutil.copyfile(D/'整包核对.json',T/'已验合辑.json')
 sp.run(['python3','落地.py','试装','0'],cwd=T,check=True)
if __name__=='__main__':execute()
