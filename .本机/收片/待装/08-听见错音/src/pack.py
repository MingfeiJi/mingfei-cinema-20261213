"""Build a completely movable offline copy. All asset paths are project relative."""
import base64,os
from pathlib import Path
os.chdir(Path(__file__).parent.parent)
template=Path('src/page.html').read_text()
css=Path('fonts/score.css').read_text()
template=template.replace('<link rel="stylesheet" href="fonts/score.css">','<style>'+css+'</style>')
for name in ('media/audio.js','media/mic.js','src/ear.js','src/reference.js','src/draw.js','src/resonance.js','src/engrave.js','src/reveal.js','src/app.js'):
 code=Path(name).read_text()
 if name=='src/app.js':
  data=base64.b64encode(Path('src/key.js').read_bytes()).decode()
  code=code.replace("tag.src='src/key.js'","tag.src='data:text/javascript;base64,"+data+"'")
 template=template.replace('<script src="'+name+'"></script>','<script>\n'+code+'\n</script>')
notice="Salamander Grand Piano v3 by Alexander Holm. Edited and mixed. https://archive.org/details/SalamanderGrandPianoV3 https://creativecommons.org/licenses/by/3.0/"
notice+='\nGuitarSet v1.1.0 (Qingyang Xi, Rachel M. Bittner, Johan Pauwels, Xuzhou Ye, Juan P. Bello). 02_BN1-147-Gb_solo_mic.wav, original recording. https://zenodo.org/records/3371780 https://creativecommons.org/licenses/by/4.0/'
license_text=Path("fonts/Bravura.LICENSE").read_text()
template=template.replace("</body>",'<script type="text/plain" id="credits">'+notice+'\n'+license_text+'</script>\n</body>')
Path('.index.part').write_text(template)
os.replace('.index.part','index.html')

