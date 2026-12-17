// Deterministic performance of the interface. Cues are computed from the same detections as the player.
async function prepare(fps){
 frozen=true;stop();
 const s=sceneState;s.film=true;unseal(s,await loadKey());
 const cues=[];
 let end=0;
 function cue(mode,length,at=0,focus=-1){
  const frames=Math.round(length*fps);cues.push({start:end,frames,mode,at,focus});end+=frames
 }
 cue('blind',15.15);
 cue('overview',3.53);
 s.errors.forEach((e,i)=>{
  const [a,b]=excerpt(e);
  cue('original',b-a+.11,a,i);cue('take',b-a+.17,a,i);
 });
 const lastPhrase=originalTrack.notes.find(q=>q.b===6).t-.065;cue('coda',originalTrack.duration-lastPhrase,lastPhrase);
 cue('final',1.46);
 window.stage={fps,cues,end,total:end/fps,echo:s.echo};return stage
}
function display(frame,encode=true){
 const {fps,cues}=stage;
 const idx=cues.findIndex(q=>q.start+q.frames>frame),cue=cues[idx],{mode,at,focus,frames,start}=cue;
 const s=sceneState;
 function paint(q,elapsed){
  let {mode,at,focus}=q;s.clock=frame/fps;
  s.coda=mode==='coda';s.show=mode!=='blind';s.original=mode==='original'||mode==='coda';s.track=s.original?originalTrack:blind;
  s.overview=mode==='overview'||mode==='final';s.focus=focus;s.compare=focus>=0;
  s.tapeTime=mode==='overview'?elapsed:null;
  s.reveal=s.overview?cl(elapsed/2.58):1;
  s.t=s.overview?0:Math.min(s.track.duration,at+Math.min(elapsed,q.frames/fps-(mode==='original'?.11:mode==='take'?.17:0)));
  s.playing=!s.overview;
  draw(s,false)
 }
 let u=(frame-start)/fps;
 let fade=idx===0?0:mode==='overview'?.46:mode==='final'?.4:mode==='original'?.205:mode==='coda'?.245:.1;
 if(u<fade){
  let p=cues[idx-1],d=sm(u/fade);
  paint(p,(p.frames-1)/fps);
  const a=offscreen(()=>c.drawImage(canvas,0,0));
  paint(cue,u);if(mode==="take")alpha(1-d,()=>c.drawImage(a,0,0));else brushWipe(a,u/fade)
 }else paint(cue,u);
 if(encode)return canvas.toDataURL('image/jpeg',.961).split(',')[1]
}

