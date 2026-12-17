"""Optional external check. Read CC BY audio and JAMS from GuitarSet 1.1.0 without downloading entire archives.
Twelve unseen solos follow the three development recordings, in the original archive order. No network access in app.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,struct,zlib,os,subprocess as sp,time,math,base64,sys
os.chdir(Path(__file__).parent.parent)
dest=Path('work/holdout');dest.mkdir(exist_ok=True,parents=True)
base='https://zenodo.org/records/3371780/files/'
def fetch(name,offset,size):
 key=dest/(name+'.%d.%d.bin'%(offset,size))
 if key.exists() and key.stat().st_size==size:return key.read_bytes()
 for j in range(4):
  uri=base+name+'?download=1'
  p=sp.run(['curl','-fsSL','--connect-timeout','14','--max-time','540','--max-filesize',str(size),'--range','%d-%d'%(offset,offset+size-1),'-D',str(dest/(key.name+'.header')),uri],stdout=sp.PIPE)
  if p.returncode==0 and len(p.stdout)==size and ('bytes %d-%d/'%(offset,offset+size-1)) in (dest/(key.name+'.header')).read_text().lower():
   key.write_bytes(p.stdout)
   return p.stdout
  time.sleep(1+2*j)
 raise ValueError((name,offset,size,'range unavailable'))
def directory(name,n):
 a=fetch(name,n-65536,65536)
 e=a.rindex(b'PK\x05\x06')
 size,offset=struct.unpack_from('<II',a,e+12)
 z=fetch(name,offset,size) if size>65536-22 else a[offset-n:offset+size-n]
 p=0;s={}
 while p<len(z):
  assert z[p:p+4]==b'PK\x01\x02'
  crc,cs,us,nn,extra,comm=struct.unpack_from('<IIIHHH',z,p+16)
  offset=struct.unpack_from('<I',z,p+42)[0]
  filename=z[p+46:p+46+nn].decode()
  if not filename.startswith(('.', '__MACOSX/')):s[filename]=(offset,cs,us,crc)
  p+=46+nn+extra+comm
 return s
def extract(name,table,key):
 offset,cs,us,crc=table[key]
 a=fetch(name,offset,cs+420)
 assert a[:4]==b'PK\x03\x04'
 h=30+sum(struct.unpack_from('<HH',a,26))
 b=a[h:h+cs]
 if a[8]==8:b=zlib.decompress(b,-15)
 assert len(b)==us and zlib.crc32(b)==crc
 return b
mic='audio_mono-mic.zip';ann='annotation.zip'
audio=directory(mic,656927981);annotations=directory(ann,39132574)
keys=[k for k in audio if k.endswith('_solo_mic.wav')][:15]
print(keys,flush=True)
assert [Path(k).name for k in keys[:3]]==['05_BN3-119-G_solo_mic.wav','04_Jazz1-200-B_solo_mic.wav','03_Funk1-97-C_solo_mic.wav']
def build(i):
 k=keys[i]
 j=Path(k).name.replace('_mic.wav','.jams')
 ja=next(f for f in annotations if Path(f).name==j)
 a=json.loads(extract(ann,annotations,ja))
 refs=sorted([[d['time'],int(math.floor(float(d['value'])+.5)),d['duration']] for x in a['annotations'] if x['namespace']=='note_midi' for d in x['data']])
 if i<=2:
  (dest/f'calibration{i}.json').write_text(json.dumps(refs))
  if 'calibration' not in sys.argv:return None
 elif 'calibration' in sys.argv:return None
 wav=extract(mic,audio,k)
 print(i,k,len(refs),len(wav),flush=True)
 return {'key':Path(k).name,'name':'GuitarSet %02d'%(i+1),'src':'data:audio/wav;base64,'+base64.b64encode(wav).decode(),'refs':refs}
with ThreadPoolExecutor(max_workers=3) as pool:
 score=list(pool.map(build,reversed(range(len(keys)))))
score=[s for s in reversed(score) if s]
trio=json.loads(Path('tests/guitarset-trio.json').read_text())
assert all(json.loads((dest/f'calibration{i}.json').read_text())==x['refs'] for i,x in enumerate(trio))
name='trio.json' if 'calibration' in sys.argv else 'holdout.json'
(dest/name).write_text(json.dumps(score))


