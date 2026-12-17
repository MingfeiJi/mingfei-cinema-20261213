"""Smoke-test a fresh copy of only index.html with network disabled."""
from view import *
import shutil,hashlib
from read_midi import unpack
p=Path('work/standalone')
p.mkdir(parents=True,exist_ok=True)
file=p/'离线播放 单文件.html'
shutil.copyfile('index.html',file)
with sync_playwright() as pp:
 shells=sorted(Path.home().glob('Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))
 b=pp.chromium.launch(executable_path=str(shells[-1]) if shells else None,args=['--disable-gpu','--renderer-process-limit=1'])
 context=b.new_context(viewport={'width':1440,'height':810},offline=True,accept_downloads=True)
 v=context.new_page()
 errors=[];calls=[]
 v.on('pageerror',lambda e:errors.append(str(e)))
 v.on('request',lambda req:calls.append(req.url[:100]) if req.url.startswith(('https:','http:')) else None)
 v.set_default_timeout(60000)
 v.goto(file.absolute().as_uri());assert v.evaluate("ready")
 def click(name):v.get_by_role('button',name=name,exact=True).first.click()
 # A marker survives the detour to a recording, with no key loaded.
 v.keyboard.press('m')
 click('听吉他');v.wait_for_function("sceneState.custom&&sceneState.playing&&sceneState.t>.2")
 click('暂停')
 state=v.evaluate('''()=>({keys:sceneState.track.notes.map(x=>x.m),times:sceneState.track.notes.map(x=>x.t),hidden:typeof KEY==='undefined',hasScore:!!sceneState.grade})''')
 assert state['hidden'] and not state['hasScore']
 with v.expect_download() as dl:click("导出 MIDI")
 midi=dl.value.path().read_bytes()
 assert midi[:4]==b'MThd' and midi[14:18]==b'MTrk' and b'CC BY 4.0' in midi
 notes=unpack(midi)
 assert [x[0] for x in notes]==state['keys']
 drift=max(abs(x[1]-t)*1000 for t,x in zip(state['times'],notes))
 assert drift<1
 click('回钢琴')
 assert v.evaluate('sceneState.marks.size===1&&!sceneState.show')
 click('揭晓错音')
 v.wait_for_function('sceneState.overview&&sceneState.reveal>=1')
 click('对听第 2 处')
 v.wait_for_function('!sceneState.original&&sceneState.playing')
 click('暂停')
 out={'offline':True,'indexSHA256':hashlib.sha256(file.read_bytes()).hexdigest(),'externalRequests':calls,'errors':errors,
      'microphoneDetected':len(state['keys']),'midiBytes':len(midi),'beforeRevealHidden':state['hidden'],'markRestored':True,'abFocus':v.evaluate('sceneState.focus+1')}
 v.set_viewport_size({'width':390,'height':844})
 v.wait_for_function('small')
 click('查看总谱')
 click('重新盲听')
 click('听吉他')
 v.wait_for_function('sceneState.custom&&sceneState.playing')
 click('回钢琴')
 assert v.evaluate('!sceneState.custom&&!sceneState.show')
 out.update(mobileMicReturn=True,readBackMicMIDI=len(notes),maxMidiDriftMs=round(drift,3),credited=True)
 assert not errors and not calls
 Path('tests/portable.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(out)
 b.close()
file.unlink()
p.rmdir()

