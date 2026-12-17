// One timeline is shared by the offline web player and by the video renderer.
// Each reply comes from a short cut of the recording, positioned by the detector.
function redPencil(errors){
 return errors.map((e,i)=>{
  const at=Math.max(0,e.played.t-.018);
  const time=.488+i*.71;
  const length=Math.min(.578,Math.max(.104,(e.played.sounding??e.played.d)-.022));
  return {time,at,length,rise:.011,release:Math.min(.263,length*.49),level:.89};
 })
}
function cueProgress(s,n){
 if(!s.overview||!s.echo||s.tapeTime==null)return 1;
 return cl((s.tapeTime-s.echo[n].time)/.286);
}
function redSound(s){
 if(!s.overview||s.tapeTime==null||!s.echo)return null;
 for(const [index,cut] of s.echo.entries()){
  const age=s.tapeTime-cut.time;
  if(age<0||age>=cut.length)continue;
  const err=s.errors[index],n=err.played;
  const vol=Math.sqrt(volumeAt(blind,cut.at+age));
  const strength=cl(.65+vol*.52+.39*Math.exp(-age*11))*sm((age+.012)/.044)*sm((cut.length-age)/cut.release);
  return {err,n,age,index,strength}
 }
 return null;
}
// A deterministic, short stereo room return. The preview uses the same impulse.
// No external recordings or effects are loaded.
function shortRoom(sr=44100){
 let seed=20261213;
 return [0,1].map(ch=>{
  const a=new Float32Array(Math.floor(sr*.64));
  let prev=0,energy=0;
  for(let i=0;i<a.length;i++){
   seed=(Math.imul(seed,1664525)+1013904223)>>>0;
   prev=.76*prev+seed/4294967296-.5;
   if(i<sr*.022)continue;
   a[i]=prev*Math.exp(-i*6.5/sr);
   energy+=a[i]*a[i]
  }
  for(let i=0;i<a.length;i++)a[i]=a[i]*.132/Math.sqrt(energy);
  return a
 })
}
function startRedSound(s){
 const ir=shortRoom(ctx.sampleRate);
 const impulse=ctx.createBuffer(2,ir[0].length,ctx.sampleRate);
 ir.forEach((a,i)=>impulse.copyToChannel(a,i));
 const reverb=ctx.createConvolver();
 reverb.normalize=false;reverb.buffer=impulse;
 const wet=ctx.createGain();reverb.connect(wet);wet.connect(ctx.destination);
 const zero=ctx.currentTime+.055;
 for(let {time,at,length,rise,release,level} of s.echo){
  const start=zero+time;
  const voice=ctx.createBufferSource(),amp=ctx.createGain();
  voice.buffer=blind.buffer;
  voice.connect(amp);amp.connect(ctx.destination);amp.connect(reverb);
  amp.gain.setValueAtTime(0,start);
  amp.gain.linearRampToValueAtTime(level,start+rise);
  amp.gain.setValueAtTime(level,start+length-release);
  amp.gain.linearRampToValueAtTime(0,start+length);
  voice.start(start,at,length);
  redVoices.add({voice,amp,wet});
 }
 return zero
}
const redVoices=new Set();
function stopRedSound(){
 for(let {voice,amp,wet} of redVoices){
  try{
   if(amp.gain.cancelAndHoldAtTime)amp.gain.cancelAndHoldAtTime(ctx.currentTime);
   else amp.gain.cancelScheduledValues(ctx.currentTime);
   amp.gain.setTargetAtTime(0,ctx.currentTime,.006);
   wet.gain.setTargetAtTime(0,ctx.currentTime,.018);
   voice.stop(ctx.currentTime+.027)
  }catch{}
 }
 redVoices.clear();
 if(sceneState&&sceneState.overview){sceneState.tapeTime=null;sceneState.reveal=1}
}
function annotation(x,y,e,s,g){
 const a=cueProgress(s,e.order),first=pitchName(e.expected.m),last=pitchName(e.played.m);
 if(!a)return;
 const gap=small?21:30,sz=small?31:42;
 const ty=y-g*1.95-(1-sm(a))*9;
 const hot=s.tapeTime!=null&&s.tapeTime-s.echo[e.order].time<.55;
 alpha(sm(a*1.75),()=>{
  if(hot)glow(x,ty-11,120,'#fffcccca',.47);
  printPitch(e.expected.m,x-gap,ty,sz,'#825515','right');
  printPitch(e.played.m,x+gap,ty,sz,red);
  const d=gap-6,v=ty-sz*.31;
  line(x-d,v,x+d,v,'#ab704a',2);
  line(x+d,v,x+d-7,v-6,'#ab704a',2);line(x+d,v,x+d-7,v+6,'#ab704a',2);
  line(x,y-g*1.5,x,y-g*.77,red,1.6)
 });
}
function redOverview(s,layout){
 const g=small?16.5:19,l=small?40:104,r=W-l,rows=small?4:2,barW=(r-l-6.5*g)/(8/rows);
 const response=redSound(s);
 let headY=small?244:204;
 let stat=s.grade;
 const end=s.echo?.at(-1)?.time||0;
 const settled=s.tapeTime==null?1:sm((s.tapeTime-end-.26)/.286);
 const found=s.errors.filter(e=>cueProgress(s,e.order)>0).length;
 if(settled<.5)alpha(1-sm(settled*2),()=>{
  const word=found?'第 '+found+' 处错音':'听这几个音';
  txt(word,l,headY,small?32:43,red,song,800);
  if(found&&response){
   let phrase=deltaText(response.err.delta);
   alpha(sm(response.age*8),()=>txt(phrase,l+(small?192:261),headY-1,small?27:33,ink,song,600))
  }
  txt('原谱',r-(small?123:182),headY,small?26:32,'#845119',song,700,'right');
  txt('→',r-(small?90:134),headY-2,small?26:37,gray,roman,500,'center');
  txt('实弹',r,headY,small?26:32,red,song,700,'right')
 });
 if(settled>.5)alpha(sm(settled*2-1),()=>{
  txt(s.errors.length+' 处错音',l,headY,small?32:43,red,song,800);
  if(s.marks.size&&!small)txt('猜中 '+s.hits+' 处，另标 '+(s.marks.size-s.hits)+' 处',l+198,headY-3,23,gray,sans);
  if(stat){
   const line1=(small?'':'识别自测　　')+'音高 '+stat.pitch+'/'+stat.n+'      起音 '+stat.onset+'/'+stat.n+'      错音定位 '+stat.hit+'/'+stat.errors;
   txt(line1,r,headY,small?25:27,ink,sans,500,'right')
  }
 });
 const lines=[];
 for(let row=0;row<rows;row++){
  let y=(small?328:310)+(small?148:212)*row;
  let list=[],dividers=[];
  for(let v=0;v<8/rows;v++){
   const k=v+row*8/rows;
   const x=l+6.5*g+barW*v;
   if(v)dividers.push(x);
   for(const n of blind.notes.filter(n=>n.b===k)){
    const acc=names[n.m%12].length>1;
    const dx=x+(.93+n.p*.87+(acc?.39:0))/6*barW,err=s.errors.find(e=>e.j===n.idx);
    const hot=response&&err===response.err;
    list.push({...n,x:dx,err,now:!!hot,age:hot?response.age:0});
    if(hot){
     const centerY=y+.5*g*(degree(77)-degree(n.m));
     resonance(dx,centerY+4,layout.keyx(n.m),KEYTOP-7,s.clock,response.strength,true,response.age,n.idx*.138,stringAt(n,response.age).p)
    }
   }
  }
  lines.push({list,y,row,dividers})
 }
 for(let {list,y,row,dividers} of lines){
  barLines([],l,r,y,g,row===0,false);
  for(let x of dividers)line(x,y,x,y+4*g,ink,1.7);
  for(const a of list)if(a.err){
   const {x:dx,err}=a;
   const title=note(err.expected.m)+' → '+note(err.played.m);
   annotation(dx,y,err,s,g);
   if(cueProgress(s,err.order)>.15)button('anno'+err.order,'对听'+title,dx-81,y-g*4.1,162,g*3.8,()=>actions.compare(err.order))
  }
  notesOnStaff(list,y,g,s,true,false);
  line(r,y,r,y+4*g,ink,row===rows-1?7:2);if(row===rows-1)line(r-9,y,r-9,y+4*g,ink,1.8);
 }
 piano(layout,response?.n.m||0,response?.strength||0,true,response?.err.expected.m||0,new Map());
 if(response)lightKey(layout.keyx(response.n.m),true,response.age,response.n.idx,response.strength)
}

