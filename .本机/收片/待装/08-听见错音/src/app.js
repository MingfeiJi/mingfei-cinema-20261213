'use strict';
const $=selector=>document.querySelector(selector);
const input=$('#file'),statusLine=$('aside'),dialog=$('dialog');
const decoder=new OfflineAudioContext(2,1,44100);
let ctx,src,gain,zero,from,to,after,clockId=0,toastId=0;
let blind,originalTrack,sceneState,storedDemo,realTrack,loading=false,frozen=false;
const actions={};
function say(s,ttl=2300){
 statusLine.textContent=s;clearTimeout(toastId);
 if(ttl)toastId=setTimeout(()=>{statusLine.textContent=''},ttl)
}
async function decode(b){return decoder.decodeAudioData(b)}
function transcribe(audio,custom=false){
 const pcm=new Float32Array(audio.length);
 for(let i=0;i<audio.numberOfChannels;i++){
  const a=audio.getChannelData(i);for(let j=0;j<a.length;j++)pcm[j]+=a[j]/audio.numberOfChannels
 }
 const r=Ear.detect(pcm,audio.sampleRate);
 if(!r.notes.length)throw Error('没识别到清晰音符，换一段单音旋律试试。');
 stringProfiles(r.notes,pcm,audio.sampleRate);
 const refs=new Map();
 if(!custom)for(let [i,j] of Ear.align(SCORE,r.notes))refs.set(j,SCORE[i]);
 let altered=new Set(),prevBar=-1;
 r.notes.forEach((n,j)=>{
  let q=refs.get(j);n.idx=j;
  const duration=n.sounding??n.d;
  n.u=q?q.u:duration<.38?1:duration<.85?2:duration<1.5?4:6;
  n.b=q?.b;n.p=q?.p;n.beam=q?q.b*2+Math.floor(q.p/3):null;
  if(n.b!==prevBar){altered.clear();prevBar=n.b}
  if(names[n.m%12].length>1)altered.add(degree(n.m));
  else if(altered.has(degree(n.m))){n.natural=true;altered.delete(degree(n.m))}
 });
 if(custom)spaceSolo(r);
 r.buffer=audio;return r;
}
function binary(key){const raw=atob(AUDIO[key]),a=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)a[i]=raw.charCodeAt(i);return a.buffer}
function reset(track=blind){
 stop();
 const custom=track!==blind;
 if(custom&&sceneState&&!sceneState.custom)storedDemo=sceneState;
 if(!custom)storedDemo=null;
 sceneState={track,t:0,clock:0,show:custom,custom,errors:[],playing:false,marks:new Set(),original:false,overview:false,compare:false,focus:-1,center:custom?track.notes.map(n=>n.m).sort((a,b)=>a-b)[track.notes.length>>1]:72};
 say('',0);draw(sceneState)
}
function live(){
 if(!ctx)ctx=new AudioContext({latencyHint:'interactive',sampleRate:44100});
 if(ctx.state!=='running')ctx.resume().catch(()=>say('请再按一次播放'));
}
function position(){return cl(from+ctx.currentTime-zero,from,to)}
function stop(){
 stopRedSound();
 cancelAnimationFrame(clockId);clockId=0;
 if(src){
  const prev=src;src=null;
  if(sceneState?.playing)sceneState.t=position();
  try{gain.gain.cancelScheduledValues(ctx.currentTime);gain.gain.setTargetAtTime(0,ctx.currentTime,.006);prev.stop(ctx.currentTime+.024)}catch{}
 }
 if(sceneState)sceneState.playing=false
}
function play(start=0,end,done,fade=false){
 stop();live();
 const s=sceneState;
 from=cl(start,0,s.track.duration);to=end||s.track.duration;after=done;
 zero=ctx.currentTime+.027;src=ctx.createBufferSource();src.buffer=s.track.buffer;
 gain=ctx.createGain();src.connect(gain);gain.connect(ctx.destination);
 const level=s.track.microphone?1.65:1;
 gain.gain.setValueAtTime(0,zero);gain.gain.linearRampToValueAtTime(level,zero+Math.min((to-from)/3,fade?.062:.008));
 if(to-from>.24){gain.gain.setValueAtTime(level,zero+to-from-(fade?.13:.042));gain.gain.linearRampToValueAtTime(0,zero+to-from)}
 src.start(zero,from,to-from);
 s.playing=true;s.overview=false;s.t=from;
 function loop(){
  if(frozen)return;
  s.t=position();s.clock=s.t;
  if(s.t>=to-.001){
   stop();s.t=to;s.clock=to;
   if(after){const g=after;after=null;g();return}
   draw(s);return
  }
  draw(s);clockId=requestAnimationFrame(loop)
 }
 loop()
}
function resumeFull(){
 const s=sceneState;
 if(s.compare&&s.ab){const {a,b,solo,done}=s.ab;if(done)actions.compare(s.focus,solo);else playSide(s,cl(s.t,a,b-.001),s.original);return}
 let a=s.overview||s.t>=s.track.duration-.02?0:s.t;
 if(s.original||s.compare){s.track=blind;s.original=false;s.compare=false;s.focus=-1}
 play(a)
}
actions.reset=()=>{stop();const s=sceneState;s.t=0;s.clock=0;s.compare=false;s.original=false;s.overview=false;s.reveal=1;s.focus=-1;if(!s.custom)s.track=blind;draw(s)};
actions.play=()=>{let s=sceneState;if(s.playing){stop();draw(s)}else resumeFull()};
actions.seek=t=>{
 const s=sceneState,playing=s.playing;stop();
 s.original=false;s.compare=false;s.overview=false;s.reveal=1;s.focus=-1;if(!s.custom)s.track=blind;
 s.t=cl(t,0,s.track.duration);s.clock=s.t;
 if(playing&&s.t<s.track.duration-.01)play(s.t);else draw(s)
};
actions.mark=j=>{
 const s=sceneState;if(s.show)return;
 if(j===undefined)j=currentNote(s.track.notes,Math.max(0,s.t-.08));
 if(s.marks.has(j))s.marks.delete(j);else s.marks.add(j);draw(s)
};
let keyLoad;
function loadKey(){
 if(!keyLoad)keyLoad=new Promise((resolve,reject)=>{
  const tag=document.createElement('script');tag.src='src/key.js';tag.onload=()=>resolve(window.KEY);tag.onerror=()=>reject(Error('未能读取校验文件'));document.head.appendChild(tag)
 });return keyLoad
}
function unseal(s,key){
 s.errors=Ear.differences(blind.notes,SCORE);
 s.errors.forEach((d,order)=>d.order=order);
 s.grade=Ear.grade(blind.notes,SCORE,key);
 s.echo=redPencil(s.errors);s.tapeTime=null;s.ab=null;
 s.hits=s.errors.filter(e=>s.marks.has(e.j)).length;
 s.show=true;s.track=blind;s.overview=true;s.compare=false;s.original=false;s.focus=-1;s.playing=false;
}
actions.overview=async()=>{
 const s=sceneState;if(s.custom||loading)return;
 const first=!s.show;
 stop();live();
 try{
  const previous=offscreen(()=>c.drawImage(canvas,0,0));
  const key=await loadKey();if(s!==sceneState)return;
  stop();unseal(s,key);
  s.t=0;s.clock=0;s.reveal=1;
  const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
  if(!first){draw(s);return}
  if(reduce){startRedSound(s);draw(s);return}
  const zero=startRedSound(s),last=s.echo.at(-1),duration=last?last.time+last.length+.062:.56;
  function tick(){
   const at=Math.max(0,ctx.currentTime-zero);
   s.clock=at;s.tapeTime=at;
   s.reveal=cl(at/duration);
   if(s.reveal>=1){s.tapeTime=null;redVoices.clear()}
   draw(s);
   if(at<.46)brushWipe(previous,at/.46);
   if(s.reveal<1)clockId=requestAnimationFrame(tick)
  }
  tick();
  if(s.marks.size&&small)say('你标了 '+s.marks.size+' 个音，猜中 '+s.hits+' 处。',2700)
 }catch(e){say(e.message)}
};
function excerpt(d){return [Math.max(0,blind.notes[Math.max(0,d.j-2)].t-.047),Math.min(blind.duration,(blind.notes[d.j+3]?.t||blind.duration)-.023)]}
function playSide(s,start,original){
 const ab=s.ab;
 s.original=original;s.track=original?originalTrack:blind;
 play(start,ab.b,()=>{
  if(s!==sceneState||s.ab!==ab)return;
  if(original&&ab.solo<0){playSide(s,ab.a,false);return}
  ab.done=true;
  s.t=s.track.notes[s.errors[s.focus].j].t+.12;
  s.clock=s.t;draw(s)
 },true);
}
actions.compare=(i,solo=-1)=>{
 stop();const s=sceneState;if(!s.errors[i])return;
 live();s.focus=i;s.compare=true;s.overview=false;s.reveal=1;
 const [a,b]=excerpt(s.errors[i]);
 s.ab={a,b,solo,done:false};playSide(s,a,solo!==1)
};
actions.listen=t=>{const s=sceneState;stop();s.t=t;play(Math.max(0,t-.015))};
actions.demo=()=>{
 if(sceneState.custom&&storedDemo){
  stop();sceneState=storedDemo;storedDemo=null;
  say('',0);draw(sceneState);return
 }
 reset()
};
actions.recorded=async()=>{
 if(loading)return;
 if(sceneState.custom){actions.demo();return}
 stop();live();loading=true;
 try{
  if(!realTrack){
   say('正在本机听取吉他实录…',0);
   const data=Uint8Array.from(atob(GUITAR_MIC),x=>x.charCodeAt(0));
   realTrack=transcribe(await decode(data.buffer),true);
   realTrack.microphone=true;realTrack.filename='GuitarSet-02_BN1-147-Gb_solo_mic.wav'
  }
  reset(realTrack);play()
 }catch(e){say(e.message,3900)}finally{loading=false}
};
actions.open=()=>input.click();
async function local(file){
 if(!file||loading)return;stop();loading=true;
 try{
  if(file.size>96*1024*1024)throw Error('文件超过 96 MB，请截取短一些的录音。');
  say('正在本机分析录音…',0);const audio=await decode(await file.arrayBuffer());
  if(audio.duration>180)throw Error('请截取 3 分钟以内的录音。');
  const r=transcribe(audio,true);r.filename=file.name;reset(r);
 }catch(e){say(e.name==='EncodingError'?'无法读取录音，请用 WAV 或 MP3。':e.message,4500);draw(sceneState)}finally{loading=false;input.value=''}
}
input.onchange=()=>local(input.files[0]);
document.ondragover=e=>{e.preventDefault();document.body.classList.add('drop')};
document.ondragleave=()=>document.body.classList.remove('drop');
document.ondrop=e=>{e.preventDefault();document.body.classList.remove('drop');local(e.dataTransfer.files[0])};
function midiBytes(track){
 // One 480 PPQ track. At 120 BPM there are exactly 960 ticks in a second.
 const vlq=x=>{let a=[x&127];while(x>>=7)a.unshift((x&127)|128);return a};
 let out=[0,255,81,3,7,161,32,0,192,track.microphone?24:0],last=0;
 if(track.microphone){
  const text=new TextEncoder().encode('Automatic monophonic transcription of 02_BN1-147-Gb_solo_mic.wav from GuitarSet 1.1.0 by Q. Xi, R. M. Bittner, J. Pauwels, X. Ye, J. P. Bello. CC BY 4.0. https://zenodo.org/records/3371780 https://creativecommons.org/licenses/by/4.0/');
  out.push(0,255,2,...vlq(text.length),...text)
 }
 for(const n of track.notes){
  let t=Math.max(last,Math.round(960*n.t)),d=Math.max(1,Math.round(960*(n.sounding??n.d))-1);
  out.push(...vlq(t-last),144,n.m,Math.round(40+85*cl(n.amp)),...vlq(d),128,n.m,0);last=t+d
 }
 out.push(0,255,47,0);const b=out.length;
 return new Uint8Array([77,84,104,100,0,0,0,6,0,0,0,1,1,224,77,84,114,107,b>>24,b>>16&255,b>>8&255,b&255,...out])
}
actions.midi=()=>{
 let r=sceneState.custom?sceneState.track:blind;
 const a=document.createElement('a');a.download=(r.filename?.replace(/\.[^.]+$/,'')||'听见错音')+'-识别旋律.mid';
 a.href=URL.createObjectURL(new Blob([midiBytes(r)],{type:'audio/midi'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
};
actions.info=()=>{
 const s=sceneState;stop();draw(s);
 let body='<h2>听见错音</h2>';
 if(!s.custom){
  body+='<p>先听一遍。点谱上的音符，或在听到错音时按 <strong>M</strong> 做记号。再点一次可以取消。点「揭晓错音」查看总谱，点红圈先听原谱，再听实弹。对听时可点上方的「原谱」或「实弹」单听其中一版。</p><p>示例由钢琴单音采样编排，「实弹」为故意改音的模拟演奏。盲听时显示从实弹音频识别出的旋律，节拍分组沿用原谱。金线随录音中基频和前三个泛音的强弱变化，赫兹数是音头后短窗估计的基频，音分按 A4 为 440 Hz 的十二平均律计算。揭晓时按顺序重听改过的音。</p>';
  if(s.show&&s.grade){
   let g=s.grade;
   body+='<p><strong>你的标记</strong>　命中 '+s.hits+' 处，另标 '+(s.marks.size-s.hits)+' 处。</p><p><strong>本机分析</strong>　音高 '+g.pitch+'/'+g.n+'，起音误差不超过 50 毫秒的有 '+g.onset+' 个，平均绝对误差 '+g.mae.toFixed(1)+' 毫秒。找到 '+g.hit+'/'+g.errors+' 处错音，误报 '+g.falseAlarms+'，多检 '+g.extra+'，漏检 '+g.missing+'。</p>'
  }
 }
 if(s.track.microphone)body+='<p><strong>真实吉他录音</strong>　GuitarSet 1.1.0 的独奏片段 02_BN1-147-Gb。原始单麦克风 WAV，播放时稍作音量补偿。这里只有音频，音名和起音由本机识别，未向网页提供音符标注。</p>';
 else if(!s.custom)body+='<p>点「听吉他」可直接试一段真实麦克风录音，点「回钢琴」会回到你的谱面。</p>';
 body+='<p>空格播放或暂停，拖动波形定位。导入或拖入一段清晰的单音旋律，建议用 3 分钟内的 WAV、MP3。点谱上的音符可从该音开始听，录音只在本机处理。导出的 MIDI 保留实测时间和单声部旋律。</p>';
 body+='<p>导入曲目按自由节奏估算音符时值，短音会自动连符杠，长空白会缩短显示。没有原谱时不判断对错。强伴奏、和弦、连奏与环境噪声会影响结果。建议音域 C2 至 G6。</p>';
 body+='<small>钢琴采样 Salamander Grand Piano v3 © Alexander Holm，CC BY 3.0，经移调、剪裁及混音。乐谱字体 Bravura © Steinberg，SIL OFL 1.1。吉他实录出自 GuitarSet 1.1.0，Q. Xi、R. M. Bittner、J. Pauwels、X. Ye 与 J. P. Bello，CC BY 4.0。详见本地验收说明。</small>';
 if(s.show){
  let r=s.custom?s.track:blind;
  body+='<h3>识别明细</h3><table><thead><tr><th>起音 / 秒</th><th>音名</th><th>赫兹</th><th>偏差 / 音分</th></tr></thead><tbody>'+r.notes.map(n=>'<tr><td>'+n.t.toFixed(3)+'</td><td>'+note(n.m)+'</td><td>'+n.hz.toFixed(1)+'</td><td>'+(n.cents>0?'+':'')+n.cents+'</td></tr>').join('')+'</tbody></table>'
 }
 $('article').innerHTML=body;dialog.showModal();dialog.scrollTop=0
};
$('.close').onclick=()=>dialog.close();
dialog.onclick=e=>{if(e.target===dialog&&e.offsetX<0)dialog.close()};
document.onkeydown=e=>{
 if(dialog.open||!sceneState||e.repeat)return;
 if(e.code==='Space'){e.preventDefault();actions.play()}
 else if(e.code==='KeyM'){actions.mark()}
 else if(e.code==='ArrowRight'||e.code==='ArrowLeft'){if(e.target.tagName!=='INPUT'){e.preventDefault();actions.seek(sceneState.t+(e.code==='ArrowRight'?1:-1))}}
};
window.onresize=()=>{if(sceneState){resize();draw(sceneState)}};
window.ready=(async()=>{
 try{
  const [take,ref]=await Promise.all([decode(binary('take')),decode(binary('original')),document.fonts.load('100px Bravura')]);
  blind=transcribe(take);originalTrack=transcribe(ref);resize();reset();return true
 }catch(e){say('加载失败，请保留附件目录后重新打开。',0);console.error(e);return false}
})();

