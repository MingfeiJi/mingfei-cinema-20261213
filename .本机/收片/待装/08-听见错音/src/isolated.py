"""Decode the complete original FLAC bank once in MIDI-key order."""
import json,os,subprocess
from pathlib import Path
from zipfile import ZipFile
os.chdir(Path(__file__).parent.parent)
root=Path('work')
root.mkdir(exist_ok=True)
idx=[]
manifest=[]
with ZipFile('src/samples.zip') as z:
 for f in sorted(z.namelist()):
  if not f.startswith('guitar/'):continue
  b=z.read(f);meta=int.from_bytes(b[18:26],'big')
  assert (meta>>44)==44100 and ((meta>>41)&7)==0
  idx.append((int(Path(f).stem),meta%(1<<36)))
  name=Path(f).stem+'.sample'
  (root/name).write_bytes(b)
  manifest.append("file '"+name+"'")
(root/'keys.json').write_text(json.dumps(idx))
(root/'flac.lst').write_text('\n'.join(manifest)+'\n')
subprocess.check_call(['ffmpeg','-loglevel','error','-threads','1','-f','concat','-i','work/flac.lst','-ac','1','-ar','44100','-f','f32le','-y','work/solo.pcm'])
assert (root/'solo.pcm').stat().st_size==4*sum(i[1] for i in idx)
