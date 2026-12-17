// 1080 × 1920 native composition. All coordinates are in portrait pixels.
// Text remains between x 70–940, y 165–1550. The outside rails carry scenery only.
'use strict';
const CENTER=506,LEFT=76,RIGHT=936;
const KEYBOARD=layoutKeys(),GOLD='#95560a',DARKRED='#b52716';
const ALLNUM=[308,449,590,731,872],SEVEN=[216,308,450,570,674,779,884];
let base,wood,initialized=false;
function smooth(t,t0,t1){return sm((t-t0)/(t1-t0))}
function rollIn(f,y,paint){
 if(f<=.001)return;
 c.save();c.translate(0,(1-f)*y);c.globalAlpha*=cl(f);paint();c.restore();
}
function ellipse(x,y,rx,ry,color,weight=2){
 c.beginPath();c.ellipse(x,y,rx,ry,0,0,TAU);path(color,weight)
}
function rule(cx,y,w,col='#9b7a46'){
 line(cx-w/2,y,cx+w/2,y,col,1.7);rosette(cx,y,4.5,col)
}
function glaze(){
 const y=BASE-1;
 rect(0,y,W,H-y,grad(0,y,0,H,[[0,'#16110d'],[.045,'#2a241e'],[.09,'#211c17'],[.54,'#161410'],[1,'#0a0908']]));
 for(let i=0;i<1750;i++){
  let v=y+(H-y)*rand(i*4),x=W*rand(i*3+925);
  line(x,v,x-40+rand(7*i+92)*330,v+.5*rand(i),'#f8d1a10b',.6)
 }
 line(0,y+5,W,y+5,'#dec29d69',1.8);
 line(0,y+12,W,y+12,'#ad906d44',1.4);
 for(const {m,x,dark} of KEYBOARD.keys){
  if(dark)continue;
  let h=(rand(m)*.28+.69)*126;
  rect(x-40,y+12,79,h,grad(0,y+12,0,y+12+h,[[0,'#fff1cb16'],[1,'#fff1cb00']]),3)
 }
}
function prepareArt(){
 base=offscreen(()=>{
  landscape();
  nameplate(78,164);
  let nameWidth=txt('可达鸭 × 鸣飞',RIGHT,209,36,ink,song,700,'right',1);
  txt('共同选题',RIGHT-nameWidth-22,207,29,gray,sans,500,'right',1);
  line(LEFT,251,RIGHT,251,'#957f5f99',1.55);
  line(LEFT,257,RIGHT,257,'#957f5f42',1.05);
  // Fine dry-brush edges and slow distant light keep the paper alive.
  for(let i=0;i<490;i++){
   let x=rand(i+993)*W,y=KEYTOP-45-rand(i+117)*135;
   if(x>330&&x<750)continue;
   dot(x,y,.3+1.1*rand(i+12),'#806b4821')
  }
 });
 wood=offscreen(glaze);
}
function handCircle(x,y,rx,ry,progress,sw=1){
 // Taper and pressure vary where the nib comes round.
 if(progress<=0)return;
 c.save();c.translate(x,y);c.rotate(-.22);
 for(let strand=0;strand<5;strand++){
  const a0=-2.15+strand*.064;
  const part=cl(progress)*(strand<2?1.071:strand===2?.84:strand===3?.54:.282);
  const length=Math.max(1,Math.ceil(154*part));
  let last;
  for(let j=0;j<=length;j++){
   const k=part*j/length,a=a0+TAU*k;
   const w=sw*(strand===0?3.7:1.05)*(.13+Math.sin(Math.PI*j/length)**.54)*(.88+.2*Math.sin(3*a)+.09*rand(j));
   const jitter=(rand(709+strand*31+j)-.5)*.81;
   const pt=[(rx+Math.sin(a*2)*3+strand*1.83+jitter)*Math.cos(a),(ry+Math.cos(a*3)*2-strand*1.45+jitter)*Math.sin(a)];
   if(last)line(last[0],last[1],pt[0],pt[1],strand<2?red:'#ad2618a4',w);
   last=pt;
  }
 }
 c.restore()
}
function headingQuestion(t){
 const chars=Array.from('第几个音变了？');
 const centers=[149,277,409,525,641,757,873];
 for(let i=0;i<chars.length;i++){
  const x=centers[i],inked=i===1;
  txt(chars[i],x,381,inked?110:104,inked?DARKRED:ink,song,850,'center');
  if(inked)handCircle(x,343,62,62,.19+.81*smooth(t,.02,.47),1.12)
 }
}
function subtitle(str,y,col=gray,sz=43){
 let w=txt(str,CENTER,y,sz,col,song,700,'center',3.5);
 for(let j of [-1,1]){
  let x=CENTER+j*(w*.5+31);
  line(x,y-15,x+j*95,y-15,'#ad8d57',1.7);
  rosette(x+j*6,y-15,4.3,'#96713c')
 }
}
function headingAnswer(t){
 const n=String(program.focus+1),y=376,dt=t-9.229;
 txt('第',CENTER-157,y,100,ink,song,800,'center');
 txt(n,CENTER-26,y+4,140,DARKRED,roman,700,'center');
 txt('个音',CENTER+154,y,100,ink,song,800,'center',5);
 handCircle(CENTER-28,y-48,61,60,smooth(dt,.006,.364),1.27);
 if(t<10.42)rollIn(1-smooth(t,10.22,10.42),-8,()=>subtitle('单独听一遍',442,GOLD,42));
 if(t>=10.47&&t<11.51)rollIn(smooth(t,10.47,10.66)*(1-smooth(t,11.35,11.51)),-7,()=>subtitle(deltaText(program.delta),442,DARKRED,48));
 if(t>=11.51&&t<14.73)rollIn(smooth(t,11.51,11.70)*(1-smooth(t,14.55,14.73)),8,()=>subtitle('连起来听原谱',442,GOLD,45));
 if(t>=14.73)rollIn(smooth(t,14.73,14.92),8,()=>subtitle('再听弹错的',442,DARKRED,45));
}
function numbered(x,y,n,on,power,wrong=false,emphasis=false,size=46){
 const col=wrong?DARKRED:emphasis?GOLD:'#433b30';
 // A thin wash masks the filaments where they cross a printed numeral.
 glow(x,y-size*.34,size*(on?1.37:1.1),'#faf5e6fe',.96);
 if(on)dot(x,y-size*.34,size*.6+6*power,'#fff8eab6');
 if(on){
  const radius=size*.61+8*power;
  glow(x,y-size*.34,radius*1.6,wrong?'#f4533026':'#fdb73a36');
  ellipse(x,y-size*.34,radius,radius,(wrong?'#c13825':'#b3741d'),1.75+power*1.4)
 }
 txt(String(n),x,y,Math.round(size*(on?1.09:1)),on&&!wrong?GOLD:col,roman,emphasis||on||wrong?700:500,'center')
}
function scoreLine(y,g,notes,time,opacity=1){
 alpha(opacity,()=>{
  barLines(notes,LEFT,RIGHT,y,g,time,false);
  line(RIGHT,y,RIGHT,y+4*g,ink,2.1);
  if(time)txt('dolce',LEFT+2,y-65,37,gray,roman,'italic 600');
 });
}
function musicThread(x,y,q,wrong=false,strength=1){
 const {t,n,age,power,partials}=q;
 if(power<.012)return;
 const target=KEYBOARD.keyx(n.m);
 resonance(x,y,target,KEYTOP-7,t,strength*power,wrong,Math.max(0,age),n.idx*.157+.12,partials)
}
function keyboard(q,mask){
 const {t,n,age,power,idx}=q;
 const wrong=q.wrong;
 const lit=mask?0:power;
 piano(KEYBOARD,lit?n.m:0,lit,wrong,wrong?program.original:0,new Map());
 c.drawImage(wood,0,BASE,W,H-BASE,0,BASE,W,H-BASE);
 if(!mask&&power>0){
  const x=KEYBOARD.keyx(n.m);
  lightKey(x,wrong,Math.max(0,age),idx,power);
  alpha(power,()=>glow(x,BASE+6,120,wrong?'#f440191e':'#ffb54621',.36))
 }
 // Keep the blind pass pitch-free. Only a broad shimmer responds to volume.
 if(mask&&power>0){
  alpha(power,()=>{
   glow(CENTER,KEYTOP-6,W*.61,'#ffd468aa',.046);
   glow(CENTER,KEYTOP-6,W*.48,'#ffeb9589',.022);
   line(59,KEYTOP-7,W-59,KEYTOP-7,'#ffd88a66',2.2)
  })
 }
}

// During the second pass only timing, amplitude and the count survive.
// A folded bank of strings replaces the pitched stave, with no key-specific light.
function soundStaff(y,g,row,q,mask){
 const {t,idx,n,age,power}=q;
 const current=idx>=row*5&&idx<(row+1)*5&&q.cut.name==='mask'&&power>.008;
 const pos=ALLNUM[idx%5],amp=current?power:0;
 const x0=LEFT,x1=RIGHT;
 const center=y+2*g;
 const bend=sm(mask);
 const drift=1.07*t;
 const spread=(x1-x0);
 function string(u,s){
  const x=x0+spread*u,v=x-pos,env=Math.exp(-v*v/28542);
  const ph=PI*u*4-drift;
  let a=(.84+.16*s)*Math.sin(PI*u);
  const base=Math.sin(ph+1.55*s)*23+Math.sin(ph*1.5+.58*t)*11;
  const wave=env*amp*(Math.sin(v*.025+age*7.5+s*2.72)*72+Math.sin(v*.04-age*5.1+s)*23);
  const yy=center+g*2*s*(1-.42*bend)+bend*a*(base+wave);
  return [x,yy]
 }
 alpha(mask,()=>{
 
  for(let k=-16;k<=16;k++){
   const s=k/16;
   const major=k%8===0;
   c.beginPath();
   for(let p=0;p<=96;p++){
    const [x,v]=string(p/96,s);p?c.lineTo(x,v):c.moveTo(x,v)
   }
   path(major?(current?'#7a4b1dd8':'#4f483dc5'):(current?'#b27a2f94':'#58534150'),major?2.25:1.12)
  }
  if(current&&power>.02){
   const width=132+78*power;
   glow(pos,center,width,'#f6b13870',.71);
   let age=Math.max(0,q.age);
   alpha(amp,()=>{
    for(let i=0;i<168;i++){
     const sd=rand(i+381),sx=rand(i+523);
     let px=pos+width*(sd-.5)*2.35;
     if(px<x0||px>x1)continue;
     const [x,Y]=string((px-x0)/spread,(sx-.5)*2);
     const yy=Y+(rand(i+61)-.5)*(24+age*61);
     const z=rand(i+33);
     dot(x,yy,1+z**4*3.8,z>.91?'#fff6af':'#b77a2497');
     if(z>.932)glow(x,yy,13,'#ffd85fce')
    }
   })
  }
  for(let j=0;j<5;j++){
   const x=ALLNUM[j],u=(x-x0)/spread,[,yy]=string(u,0),on=current&&j===idx%5&&amp>.02;
   dot(x,yy,on?10+7*amp:6.2,on?GOLD:'#433931');
   if(on){glow(x,yy,57,'#ffb32fb7');dot(x,yy,6.9,'#fffad0')}
  }
 })
}
function challengeTitle(q){
 const {t}=q;
 const asking=smooth(t,8.18,8.36);
 headingQuestion(t);
 if(t<4.04)rollIn(1-smooth(t,3.826,4.04),-7,()=>subtitle('第一遍　听原谱',462,GOLD));
 if(t>4.03&&t<8.19)rollIn(smooth(t,4.03,4.238)*(1-smooth(t,7.99,8.19)),8,()=>subtitle('第二遍　只听声音',462,ink));
 if(asking)rollIn(asking,10,()=>subtitle('记住你的答案',462,DARKRED));
}
function challenge(q){
 const {t,idx,power,age,cut}=q,masking=smooth(t,3.872,4.254);
 let g=30.2;
 const Y=[548,850];
 if(cut.name==='listen'&&power>.01){
  const x=ALLNUM[idx%5],y=Y[Math.floor(idx/5)]+g*.5*(degree(77)-degree(q.n.m));
  musicThread(x,y+6,q,false,1-masking)
 }
 for(let row=0;row<2;row++){
  const y=Y[row];
  const list=tracks.original.notes.slice(row*5,row*5+5).map((a,i)=>({...a,x:ALLNUM[i],now:idx===a.idx&&power>.012,age:Math.max(0,age)}));
  if(masking<1)alpha(1-masking,()=>{
   if(row&&idx<5&&power>.05){
    // Leave a little paper under the second bar, even when the sounding string crosses it.
    list.forEach(a=>glow(a.x,y+g*.5*(degree(77)-degree(a.m)),g*1.6,'#f9f6ecdf'))
   }
   scoreLine(y,g,list,!row);
   if(row===1){
    line(RIGHT-9,y,RIGHT-9,y+4*g,ink,1.8);
    line(RIGHT,y,RIGHT,y+4*g,ink,7);
    mus(0xe52c,LEFT+102,y-55,78,gray)
   }
   if(row===0)slur(ALLNUM[0]+6,ALLNUM[3]-9,y-50,-23);
   notesOnStaff(list,y,g)
  });
  if(masking>0)soundStaff(y,g,row,q,masking);
  list.forEach((n,i)=>{
   const on=idx===n.idx&&power>.02;
   numbered(ALLNUM[i],y+246,n.idx+1,on,power,false,false,51)
  });
 }
}
function measureSpread(row,q){
 const k=row?'take':'original',track=tracks[k],{t,idx,power,cut,age}=q;
 const isCurrent=cut.name==='mask'?!row:k===cut.bank;
 const g=25.8,y=row?894:550;
 const keyColor=row?DARKRED:GOLD;
 const alphaIn=row?smooth(t,10.425,10.595):1;
 const answered=row?smooth(t,10.466,10.723):1;
 const target=track.notes[program.focus];
 let list=track.notes.slice(3,10).map((n,i)=>({
  ...n,x:SEVEN[i],now:isCurrent&&idx===n.idx&&power>.012,age:Math.max(0,age),
  err:row&&n.idx===program.focus&&t>=10.466,circle:answered
 }));
 return {row,track,isCurrent,alphaIn,answered,target,g,y,keyColor,list}
}
function pitchLabels(row,q){
 const {isCurrent,alphaIn,answered,target,g,y,keyColor,list}=row;
 const isMistake=!!row.row,time=q.t;
 const labelY=y-59,opacity=isCurrent?1:.59;
 alpha(alphaIn,()=>{
  const x0=LEFT;
  const label=isMistake?'弹错':'原谱';
  if(!isCurrent){
   glow(205,labelY-17,188,'#fff9eae8',.276);
   glow(841,labelY-17,135,'#fff9eaf6',.33);
   list.forEach(a=>glow(a.x-(a.err?16:0),y+g*.5*(degree(77)-degree(a.m)),g*(a.err?3.78:2),'#faf5e6fb',a.err?.64:1));
  }
  alpha(opacity,()=>{
   txt(label,x0,labelY,47,ink,song,800);
   const qx=x0+120;
   const w=printPitch(target.m,qx,labelY,60,keyColor);
   const amp=isCurrent?q.power:0;
   if(isCurrent&&amp>.03){
    // Tiny performance mark echoes the transient. It has no idle control state.
    const x=qx+w+29;
    for(let i=0;i<18;i++){
     const u=i/17;
     let h=(4+16*Math.pow(Math.sin(PI*u),.83))*amp;
     h*=.52+.48*Math.pow(Math.cos(i*.7+q.age*10),2);
     line(x+5*i,labelY-16-h,x+5*i,labelY-16+h,keyColor,2.4)
    }
   }
   txt(target.hz.toFixed(1)+' Hz',RIGHT-3,labelY,37,'#5c4b35',roman,500,'right');
  });
  alpha(isCurrent?1:.63,()=>{
   scoreLine(y,g,list,false);
   const bx=SEVEN[1]+42;
   line(bx,y,bx,y+g*4,ink,2.1);
   line(RIGHT-9,y,RIGHT-9,y+g*4,ink,1.8);
   line(RIGHT,y,RIGHT,y+4*g,ink,6.8);
   notesOnStaff(list,y,g)
  });
  const tx=SEVEN[program.focus-3];
  if(!isMistake){
   const k=y-20;
   line(tx-18,k-12,tx,k,keyColor,3.1);
   line(tx,k,tx+18,k-12,keyColor,3.1)
  }
  for(let i=0;i<7;i++){
   const on=isCurrent&&list[i].idx===q.idx&&q.power>.03;
   const emph=list[i].idx===program.focus;
   numbered(SEVEN[i],y+208,list[i].idx+1,on,q.power,emph&&isMistake,emph,emph?48:40)
  }
 })
}
function comparison(q){
 const {t,idx,power,n}=q;
 const rows=[measureSpread(0,q),measureSpread(1,q)];
 const row=rows[q.cut.bank==='original'?0:1];
 if(q.cut.name!=='mask'&&idx>=3&&idx<=9&&power>.018){
  const xx=SEVEN[idx-3],y=row.y+row.g*.5*(degree(77)-degree(n.m));
  musicThread(xx,y+7,q,q.wrong,1)
 }
 if(t<10.48){
  const fade=1-smooth(t,10.278,10.48);
  alpha(.67*fade,()=>{
   txt('第二遍',LEFT,832,41,gray,song,700);
   // Keep the still-unheard response as a fold of silk, not another pitched staff.
   const opaque={...q,power:0,idx:5,age:0};
   soundStaff(894,26,1,opaque,1)
  })
 }
 rows.forEach(line=>pitchLabels(line,q));
}
function finalTitle(){
 txt('你猜对了吗？',CENTER+14,402,107,ink,song,850,'center');
}
function ending(q){
 if(q.cut.name==='finale'&&q.power>.02)musicThread(CENTER,1082,q,false,.86);
  subtitle('第 '+(program.focus+1)+' 个音，'+deltaText(program.delta),514,DARKRED,49);
  const x1=CENTER-172,x2=CENTER+172;
  txt('原谱',x1,631,40,gray,song,700,'center');
  txt('弹错',x2,631,40,gray,song,700,'center');
  printPitch(program.original,x1,760,135,GOLD,'center');
  printPitch(program.changed,x2,760,135,DARKRED,'center');
  let arrowY=714;
  line(CENTER-47,arrowY,CENTER+47,arrowY,'#9d7249',3);
  line(CENTER+47,arrowY,CENTER+26,arrowY-13,'#9d7249',3);
  line(CENTER+47,arrowY,CENTER+26,arrowY+13,'#9d7249',3);
  rule(CENTER,836,434);
  txt('《山雨初歇》',CENTER,929,56,ink,song,750,'center',2);
  txt('钢琴采样模拟',CENTER,987,34,'#463c30',sans,500,'center',3);
  txt('Alexander Holm  /  CC BY 3.0',CENTER,1049,41,ink,roman,500,'center',1);
  rule(CENTER,1082,246,'#897044a0');
}
// A diagonal page edge turns the challenge over without blinking out the score.
function turnLeaf(t,begin,end,oldLayer,newLayer){
 if(t<=begin){oldLayer();return}
 if(t>=end){newLayer();return}
 let u=smooth(t,begin,end);
 let x=mix(-210,W+210,u);
 const top=440,bot=1228,dx=90;
 function layer(dir,draw){
  c.save();c.beginPath();
  c.moveTo(dir,top);c.lineTo(x+dx,top);c.lineTo(x-dx,bot);c.lineTo(dir,bot);
  c.closePath();c.clip();draw();c.restore()
 }
 layer(W+300,oldLayer);layer(-300,newLayer);
 c.save();c.translate(x+dx,top);c.transform(1,0,-2*dx/(bot-top),1,0,0);
 const shadow=grad(-64,0,105,0,[[0,'#fffbec00'],[.3,'#fffcf1ef'],[.375,'#fffdf4'],[.38,'#53412f43'],[.62,'#543e231d'],[1,'#543e2300']]);
 for(let y=0;y<bot-top;y+=3){
  alpha(Math.min(sm(y/101),sm((bot-top-y)/126))*.92,()=>rect(-65,y,171,3,shadow))
 }
 c.restore()
}
function drawAt(t){
 const q=nowAt(t);
 c.drawImage(base,0,0);
 horizon(t);
 // Keep every heading intact as a line, independent of the leaf below it.
 if(t<9.19)rollIn(1-smooth(t,9.015,9.19),-13,()=>challengeTitle(q));
 else if(t<18.095)rollIn(smooth(t,9.19,9.37)*(1-smooth(t,17.92,18.095)),t<14?13:-12,()=>headingAnswer(t));
 else rollIn(smooth(t,18.095,18.29),14,finalTitle);
 if(t<13)turnLeaf(t,9.00,9.478,()=>challenge(q),()=>comparison(q));
 else turnLeaf(t,17.886,18.39,()=>comparison(q),()=>ending(q));
 keyboard(q,q.cut.name==='mask')
}
function still(frame,quality=.963){
 // Sample the middle of the video frame's exposure. Live playback uses the audio clock.
 drawAt((frame+.5)/FPS);
 return canvas.toDataURL('image/jpeg',quality).split(',')[1]
}
// Zero-control replay. Image and audio use the same sample clock, including pause and resume.
let engine,voice,zero=0,cursor=0,frameId=0;
function play(){
 if(!initialized)return;
 if(voice){
  cursor=cl(engine.currentTime-zero,0,music.duration);
  const v=voice;voice=null;v.stop();cancelAnimationFrame(frameId);drawAt(cursor);return
 }
 if(!engine)engine=new AudioContext({sampleRate:RATE});
 if(engine.state!=='running')engine.resume();
 if(cursor>=music.duration-.04)cursor=0;
 const v=engine.createBufferSource();v.buffer=music;v.connect(engine.destination);voice=v;
 const from=engine.currentTime+.055;zero=from-cursor;
 v.onended=()=>{if(voice===v){cursor=music.duration;voice=null;cancelAnimationFrame(frameId);drawAt(cursor)}};
 v.start(from,cursor);
 function step(){
  if(voice!==v)return;drawAt(cl(engine.currentTime-zero,0,music.duration));frameId=requestAnimationFrame(step)
 }
 step()
}
canvas.onclick=play;
document.onkeydown=e=>{if(e.code==='Space'&&!e.repeat){e.preventDefault();play()}};
window.ready=(async()=>{
 await document.fonts.load('120px Bravura');
 await analyze();prepareArt();initialized=true;drawAt(0);return program;
})();

