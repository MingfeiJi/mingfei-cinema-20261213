"""Verify the portable release and package only the offline product, sources, and tests."""
from pathlib import Path
import os, hashlib, json, base64, zipfile, re
os.chdir(Path(__file__).parent.parent)
def sha(s):return hashlib.sha256(Path(s).read_bytes()).hexdigest()
def get(name):return json.loads(Path('tests/'+name+'.json').read_text())
for name in ['guitarset','holdout-after']:
 assert get(name)['detectorSHA256']==sha('src/ear.js')
for name in ['guitarset-baseline','holdout-before']:
 assert get(name)['detectorSHA256']==sha('tests/baseline.js')
assert get('portable')['indexSHA256']==sha('index.html')
assert get('movie')['sha256']==sha('preview.mp4')
assert get('movie')['posterSHA256']==sha('poster.jpg')
assert Path('poster.jpg').read_bytes().startswith(b'\xff\xd8')
for url in re.findall(r'\]\(([^)]+)\)',Path('验收.md').read_text()):
 if url.startswith('https://') or url.endswith('.zip'):continue
 assert not url.startswith(('/', '..')) and Path(url).exists(),url
assert Path('src/ear.js').read_text() in Path('index.html').read_text()
assert sha('src/ear.js')!=sha('tests/baseline.js')
assert not any(t in Path('src/ear.js').read_text() for t in ['GuitarSet','SCORE','KEY','document','localStorage','fetch(','window.'])
entries=[Path(f) for f in ['index.html','preview.mp4','poster.jpg','验收.md']]
for folder in ('src','fonts','media','tests'):
 entries.extend(sorted(p for p in Path(folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and not p.name.startswith('.')))
assert all(p.is_file() and not p.is_symlink() for p in entries)
assert [p.name for p in entries if p.suffix=='.md']==['验收.md']
part=Path('work/package.part');part.parent.mkdir(exist_ok=True)
part.unlink(missing_ok=True)
with zipfile.ZipFile(part,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as out:
 for file in entries:
  out.write(file,file.as_posix(),compress_type=zipfile.ZIP_STORED if file.suffix in ('.mp4','.jpg','.zip','.gz') else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(part) as z:
 assert len(entries)==len(z.namelist()) and z.testzip() is None
 for path in ['preview.mp4','index.html','poster.jpg','验收.md']:
  assert hashlib.sha256(z.read(path)).hexdigest()==sha(path)
os.replace(part,'听见错音-离线.zip')
print(len(entries),'files',Path('听见错音-离线.zip').stat().st_size,'bytes')

