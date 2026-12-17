// Both songs, the pitch estimator and the piano performance are unchanged.
// The film selects one contrast from two bars with the test labels kept out of the page.
'use strict';
const RATE=44100,FPS=30;
let tracks,music,program;
function transcribe(audio){
 const pcm=new Float32Array(audio.length);
 for(let i=0;i<audio.numberOfChannels;i++){
  const a=audio.getChannelData(i);for(let j=0;j<a.length;j++)pcm[j]+=a[j]/audio.numberOfChannels
 }
 const r=Ear.detect(pcm,audio.sampleRate);
 if(!r.notes.length)throw Error('没识别到清晰音符，换一段单音旋律试试。');
 stringProfiles(r.notes,pcm,audio.sampleRate);
 const refs=new Map();
 for(let [i,j] of Ear.align(SCORE,r.notes))refs.set(j,SCORE[i]);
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
 r.buffer=audio;return r;
}
function binary(key){const raw=atob(AUDIO[key]),a=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)a[i]=raw.charCodeAt(i);return a.buffer}
function shortRoom(sr=44100){
 let seed=20261213;
 return [0,1].map(ch=>{
  const a=new Float32Array(Math.floor(sr*.875));
  let prev=0,energy=0;
  for(let i=0;i<a.length;i++){
   seed=(Math.imul(seed,1664525)+1013904223)>>>0;
   prev=.76*prev+seed/4294967296-.5;
   if(i<sr*.022)continue;
   a[i]=prev*Math.exp(-i*5.35/sr);
   energy+=a[i]*a[i]
  }
  for(let i=0;i<a.length;i++)a[i]=a[i]*.142/Math.sqrt(energy);
  return a
 })
}

function planScore(){
 const a=tracks.original.notes,b=tracks.take.notes;
 const edited=Ear.differences(b,SCORE).filter(x=>x.j<10);
 if(a.length!==36||b.length!==36||edited.length!==1)throw Error('Source check failed');
 const error=edited[0],focus=error.j;
 if(a[focus].m!==error.expected.m)throw Error('Reference pitch disagrees with the measured audio');
 const cuts=[];
 function cut(name,frame,bank,first,last,start,end,fadeIn,fadeOut,level){
  const qs=tracks[bank].notes;
  const events=qs.slice(first,last+1).map(n=>({
   index:n.idx,at:frame/FPS+n.t-start,source:n.t,pitch:n.m,hz:n.hz,
   hidden:name==='mask',wrong:bank==='take'&&n.idx===focus&&name!=='mask'
  }));
  cuts.push({name,frame,bank,first,last,start,end,fadeIn,fadeOut,level,events})
 }
 const head=.106,stop=Math.min(a[10].t,b[10].t)-.028;
 cut('listen',0,'original',0,9,head,stop,.022,.124,1);
 cut('mask',128,'take',0,9,head,stop,.022,.124,1);
 cut('singleGood',282,'original',focus,focus,a[focus].t-.032,a[focus].t+.562,.017,.223,.88);
 cut('singleBad',314,'take',focus,focus,b[focus].t-.032,b[focus].t+.562,.017,.223,.88);
 const local=Math.min(a[3].t,b[3].t)-.097;
 cut('compareGood',350,'original',3,9,local,stop,.057,.124,1);
 cut('compareBad',448,'take',3,9,local,stop,.057,.124,1);
 cut('finale',550,'original',35,35,a[35].t-.078,tracks.original.duration,.047,.176,.85);
 return {width:W,height:H,FPS,sampleRate:RATE,frames:641,cuts,focus,original:a[focus].m,changed:b[focus].m,delta:error.delta};
}
async function mixMusic(){
 const out=new OfflineAudioContext(2,program.frames*RATE/FPS,RATE);
 const ir=shortRoom(RATE),sustain=out.createConvolver();
 const impulse=out.createBuffer(2,ir[0].length,RATE);
 ir.forEach((a,i)=>impulse.copyToChannel(a,i));
 sustain.normalize=false;sustain.buffer=impulse;
 sustain.connect(out.destination);
 for(let q of program.cuts){
  const start=q.frame/FPS,span=q.end-q.start,voice=out.createBufferSource(),env=out.createGain();
  voice.buffer=tracks[q.bank].buffer;
  const taper=Float32Array.from({length:97},(_,i)=>q.level*sm(i/96));
  env.gain.setValueCurveAtTime(taper,start,q.fadeIn);
  env.gain.setValueCurveAtTime(taper.slice().reverse(),start+span-q.fadeOut,q.fadeOut);
  voice.connect(env);env.connect(out.destination);
  // Reconstruct a short room return when cutting immediately before a new bar.
  if(q.name!=='finale'){
   const roomSend=out.createGain();env.connect(roomSend);roomSend.connect(sustain);
   roomSend.gain.setValueAtTime(1,start+span-.245);
   roomSend.gain.linearRampToValueAtTime(1.54,start+span-.082)
  }
  voice.start(start,q.start,span)
 }
 music=await out.startRendering();
 const left=music.getChannelData(0),right=music.getChannelData(1);
 let peak=0;
 for(let i=0;i<music.length;i++)peak=Math.max(peak,Math.abs(left[i]),Math.abs(right[i]));
 const gain=Math.min(1.29,.845/peak);
 for(let i=0;i<music.length;i++){left[i]*=gain;right[i]*=gain}
}
function exportPCM(){
 const left=music.getChannelData(0),right=music.getChannelData(1);
 const out=new Int16Array(music.length*2);
 for(let i=0;i<music.length;i++){
  out[2*i]=Math.round(left[i]*32767);out[2*i+1]=Math.round(right[i]*32767)
 }
 let raw='',u=new Uint8Array(out.buffer);
 for(let i=0;i<u.length;i+=16384)raw+=String.fromCharCode(...u.subarray(i,i+16384));
 return btoa(raw)
}
function nowAt(t){
 const cut=program.cuts.findLast(v=>v.frame/FPS<=t)||program.cuts[0];
 const elapsed=t-cut.frame/FPS,track=tracks[cut.bank];
 const at=cl(cut.start+elapsed,cut.start,cut.end);
 const notes=track.notes;
 let idx=cut.first;
 while(idx<cut.last&&notes[idx+1].t<=at)idx++;
 const n=notes[idx],age=at-n.t;
 const gain=sm(elapsed/cut.fadeIn)*sm((cut.end-at)/cut.fadeOut);
 const power=noteEnergy({t:at,track,playing:true},n)*Math.sqrt(gain);
 const touch=power>.015?cl(power*1.15):0;
 return {t,elapsed,cut,track,at,n,age,idx,power:touch,
  wrong:cut.bank==='take'&&idx===program.focus&&cut.name!=='mask',
  partials:stringAt(n,Math.max(0,age)).p,energy:volumeAt(track,at)*gain}
}
async function analyze(){
 const reader=new OfflineAudioContext(2,1,RATE);
 tracks={};
 for(const key of ['original','take'])tracks[key]=transcribe(await reader.decodeAudioData(binary(key)));
 program=planScore();await mixMusic();
}

