from pathlib import Path
import json,subprocess as sp,sys,struct
from 接回表演 import sha,clone
T=Path(__file__).resolve().parent;P=T.parent;D=T/'明眸'
def original(kit=1):
 return json.loads((T/('初始包-%d.json'%kit)).read_text())['files']
def keep(rel,old):
 path=P/rel;a=D/'修改前'/rel
 if not a.exists():
  assert path.is_file() and not path.is_symlink() and sha(path)==old[rel.as_posix()], str(rel)
  clone(path,a)
 assert sha(a)==old[rel.as_posix()]
 return a
def backup():
 for src in D.glob('转台眼验-*.json'):
  a=D/'修改前'/src.name
  if not a.exists():clone(src,a)
def turn():
 chosen=json.loads((D/'转台补片.json').read_text())
 changes=[Path('群像/角度')/role/('%03d.jpg'%n)for role,ns in chosen.items()for n in ns]
 assert len(changes)==49 and set(changes)==set(p.relative_to(D/'转灯') for p in (D/'转灯').rglob('*.jpg'))
 old=original(1); rows=[]
 backup()
 for rel in changes:
  new=D/'转灯'/rel
  assert not new.is_symlink()
  out=sp.run(['ffmpeg','-nostdin','-loglevel','error','-xerror','-threads','1','-filter_threads','1','-i',new,'-pix_fmt','rgb24','-threads','1','-f','rawvideo','pipe:1'],capture_output=True,check=True)
  assert len(out.stdout)==1080*1350*3, (len(out.stdout),rel)
  a=keep(rel,old); h0=sha(a);h1=sha(new)
  assert h0!=h1 and sha(P/rel) in (h0,h1)
  rows.append([rel.as_posix(),h0,h1])
 for path,h0,h1 in rows:
  src=D/'转灯'/path;dst=P/path
  if sha(dst)==h1:continue
  tmp=dst.with_name('.下个角度.jpg')
  clone(src,tmp)
  assert sha(dst)==h0 and sha(tmp)==h1
  tmp.replace(dst);assert sha(dst)==h1
 (D/'转台替换核对.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1))
 print('已备份并接回',len(rows),'张，解码完整')
def seven():
 rel=Path('成片/花娘-转身赠花.mp4')
 assert '完成 赠花' in (D/'续拍.log').read_text()
 assert sha(keep(rel,original(3)))==original(1)[str(rel)]
 for n in range(1,169):
  path=P/('帧/花娘/%05d.png'%n)
  with path.open('rb')as f:
   head=f.read(24);f.seek(-12,2);tail=f.read()
   assert head[:4]==b'\x89PNG' and struct.unpack('>II',head[16:24])==(1920,1080) and tail[4:8]==b'IEND'
 assert sha(P/rel)==original(3)[str(rel)]
 sp.run(['bash',P/'制作/收片.sh'],check=True)
 x=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',P/rel]))['streams']
 v,a=x
 assert int(v['nb_frames'])==168 and v['r_frame_rate']=='24/1' and (v['width'],v['height'])==(1920,1080)
 assert int(a['channels'])==2 and int(a['sample_rate'])==48000
 sp.run(['ffmpeg','-v','error','-nostdin','-xerror','-threads','3','-i',P/rel,'-f','null','-'],check=True)
 print('递花',sha(P/rel),v['nb_frames'],a['channels'],a['duration'])
if __name__=='__main__':{'转台':turn,'赠花':seven}[sys.argv[1]]()
