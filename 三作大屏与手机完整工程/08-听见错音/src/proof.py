from pathlib import Path
import sys
sys.path.insert(0,'src')
from view import *
with sync_playwright() as p:
 b,v=open_page(p)
 v.add_script_tag(path='src/performance.js')
 plan=v.evaluate('prepare(30)')
 out=Path('work/proof');out.mkdir(parents=True,exist_ok=True)
 ids=[22,55,84,286,416,455,458,460,462,465,470,473,477,481,494,500,516,519,524,525,526,527,532,564,588,665,667,803,945,1043]
 for i,f in enumerate(ids):
  a=v.evaluate('(f)=>display(f)',f)
  (out/f'chk{i:02d}.jpg').write_bytes(base64.b64decode(a))
 v.set_viewport_size({'width':440,'height':700})
 v.wait_for_function('small')
 for i,f in enumerate([9,42,79,475,530,592,665,803,945]):
  a=v.evaluate('(f)=>display(f)',f)
  (out/f'phone{i}.jpg').write_bytes(base64.b64decode(a))
 v.set_viewport_size({'width':1920,'height':1080})
 v.wait_for_function('!small')
 print('lengths',v.evaluate("""()=>sceneState.errors.map(e=>[e.played.d,e.played.sounding])"""),flush=True)
 v.evaluate("actions.recorded()")
 v.wait_for_function('sceneState.custom&&sceneState.track.microphone')
 for j,f in enumerate([1.88,6.26,11.42]):
  a=v.evaluate("""t=>{stop();actions.seek(t);return canvas.toDataURL('image/jpeg',.96).split(',')[1]}""",f)
  (out/f'mic{j}.jpg').write_bytes(base64.b64decode(a))
 v.evaluate("actions.demo()")
 data=json.loads(Path('tests/guitarset-trio.json').read_text())
 for i,x in enumerate(data):
  v.set_input_files('#file',{'name':x['key'],'mimeType':'audio/wav','buffer':base64.b64decode(x['src'].split(',')[1])})
  v.wait_for_function('filename=>sceneState.custom&&sceneState.track.filename===filename',arg=x['key'],timeout=60000)
  for j in range(3):
   a=v.evaluate("""(j)=>{
    let ns=sceneState.track.notes;
    let n=ns[Math.floor(ns.length*(.16+.31*j))];
    actions.seek(n.t+.055);
    return canvas.toDataURL('image/jpeg',.94).split(',')[1]
   }""",j)
   (out/f'guitar{i*3+j}.jpg').write_bytes(base64.b64decode(a))
 b.close()
print('OK')

