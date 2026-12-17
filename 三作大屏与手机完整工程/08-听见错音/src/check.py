"""File-URL and actual button tests, including the analyzer on independent audio files."""
from view import *
import time, struct,wave
from array import array
Path('work').mkdir(exist_ok=True)
from read_midi import unpack
out={}
with sync_playwright() as p:
 b,v=open_page(p);v.set_default_timeout(40000)
 v.on("pageerror",lambda e:out.update(error=str(e)))
 def click(label):
  v.get_by_role('button',name=label,exact=True).first.click()
 assert not v.evaluate("typeof KEY!=='undefined'")
 click('听吉他')
 v.wait_for_function("sceneState.custom && sceneState.playing && !loading")
 v.wait_for_function('sceneState.t>.35')
 out['realMic']=v.evaluate("""({count:sceneState.track.notes.length,length:sceneState.track.duration,graded:!!sceneState.grade,keyLoaded:typeof KEY!=='undefined',errors:sceneState.errors.length})""")
 assert not out['realMic']['keyLoaded'] and not out['realMic']['graded']
 click('回钢琴');assert not v.evaluate('sceneState.custom')
 assert v.evaluate("Array.from(document.fonts).some(f=>f.family==='Bravura'&&f.status==='loaded')")
 click("播放");v.wait_for_function("sceneState.t>.36");click('暂停')
 print('clock',v.evaluate("sceneState.t"),flush=True)
 v.keyboard.press('m');assert v.evaluate('sceneState.marks.size')==1
 click('揭晓错音');v.wait_for_function('sceneState.overview && sceneState.reveal>=1')
 out['piano']=v.evaluate('sceneState.grade')
 out['replayCuts']=v.evaluate('sceneState.echo')
 assert len(out['replayCuts'])==out['piano']['errors']
 out['differences']=v.evaluate("sceneState.errors.map(e=>[e.played.t,e.expected.m,e.played.m,e.played.hz])")
 print('show',out,flush=True)
 click("对听第 1 处")
 assert v.evaluate('sceneState.original')
 v.wait_for_function('sceneState.t>sceneState.ab.a+.12')
 v.evaluate('actions.play()')
 paused=v.evaluate('[sceneState.t,sceneState.original,sceneState.compare,!sceneState.playing]')
 assert paused[1:]==[True,True,True]
 v.wait_for_timeout(110)
 assert v.evaluate('sceneState.t')==paused[0]
 v.keyboard.press('Space')
 v.wait_for_function('sceneState.playing&&sceneState.original&&sceneState.t>sceneState.ab.a+.17')
 out['abPausedResumed']=True
 v.wait_for_function('!sceneState.original&&sceneState.playing')
 v.wait_for_function('!sceneState.playing');assert v.evaluate("sceneState.focus===0")
 click('听这一段实弹')
 assert v.evaluate('sceneState.playing&&sceneState.ab.solo===1&&!sceneState.original')
 click('听这一段原谱')
 assert v.evaluate('sceneState.playing&&sceneState.ab.solo===0&&sceneState.original')
 v.wait_for_function('!sceneState.playing&&sceneState.original')
 out['soloAB']=True
 click('查看总谱');v.wait_for_function('sceneState.overview')
 click('重新盲听')
 assert not v.evaluate('sceneState.show')
 print('ab ok',flush=True)
 for x in ['synth','guitar']:
  v.set_input_files('#file',{'name':x+'.wav','mimeType':'audio/wav','buffer':Path('tests/'+x+'.wav').read_bytes()})
  v.wait_for_function("sceneState.custom && !loading")
  out[x]=v.evaluate("Ear.grade(sceneState.track.notes,SCORE,KEY)")
  print(x,out[x],flush=True)
  click('播放');v.wait_for_function('sceneState.t>.15');click('暂停')
  click('回钢琴')
 # Deliberately independent of the reference. Reordered pitches and unequal gaps.
 import math
 pcm=array('h',[0]*11025)
 pattern=[60,67,65,74,69,72,62,60]
 for i,m in enumerate(pattern):
  f=440*2**((m-69)/12)
  for j in range(round(44100*(.22+i*.032))):
   t=j/44100
   pcm.append(round(21000*math.sin(t*2*math.pi*f)*math.exp(-t*3)*min(1,t/.007)))
  pcm.extend([0]*4096)
 with wave.open('work/probe.wave','wb') as w:w.setparams((1,2,44100,0,'NONE','NONE'));w.writeframes(pcm.tobytes())
 v.set_input_files('#file',{'name':'probe.wav','mimeType':'audio/wav','buffer':Path('work/probe.wave').read_bytes()})
 v.wait_for_function('sceneState.custom && !loading')
 out['imported']=v.evaluate("sceneState.track.notes.map(n=>n.m)")
 print('probe',out['imported'],flush=True)
 with v.expect_download() as download:click('导出 MIDI')
 data=download.value.path().read_bytes()
 out['midi']=unpack(data);print('midi',out['midi'],flush=True)
 assert [a[0] for a in out['midi']]==out['imported']
 times=v.evaluate('sceneState.track.notes.map(n=>n.t)')
 out['midiMaxStartDriftMs']=max(abs(a[1]-t)*1000 for a,t in zip(out['midi'],times))
 assert out['midiMaxStartDriftMs']<1
 v.set_input_files('#file',{'name':'bad.wav','mimeType':'audio/wav','buffer':b'not music'})
 v.wait_for_function("!loading && document.querySelector('aside').textContent.length>0")
 out['badFile']=v.locator('aside').text_content();assert v.evaluate('sceneState.custom')
 click('回钢琴');v.set_viewport_size({'width':390,'height':844});v.wait_for_function('small')
 click('揭晓错音');v.wait_for_function('sceneState.overview&&sceneState.reveal>=1')
 Path('work/touch.frame').write_bytes(v.screenshot(type='jpeg',quality=94))
 click('对听第 3 处');v.wait_for_function('sceneState.focus==2')
 click('暂停');out['touch']=v.evaluate('sceneState.compare&&sceneState.focus===2&&!sceneState.playing')
 click('操作与识别详情');assert v.locator('dialog').is_visible()
 click('关闭')
 b.close()
out['probeOK']=out['imported']==pattern
Path('work/check.json').write_text(json.dumps(out,indent=2,ensure_ascii=False));assert 'error' not in out
assert out['probeOK'] and all(out[x]['hit']==3 for x in ['synth','guitar','piano'])
print("ok",out['probeOK'])

