// The score and keys share a single time axis, in seconds of decoded audio.
'use strict';
const canvas=document.querySelector('canvas'), layer=document.querySelector('#tools');
const notationLayer=document.createElement('canvas');
let c=canvas.getContext('2d',{alpha:false}),W=1920,H=1080,small=false,back=null,KEYTOP=674,BASE=944,sp=25,Y=302;
const ink='#211f19',gray='#696354',gold='#ad6914',red='#c2331d',paper='#faf5e6',black='#151511';
const song='"Songti SC","STSong","Noto Serif CJK SC","SimSun",serif',roman='Baskerville, "Times New Roman", serif',sans='"PingFang SC","Microsoft YaHei",sans-serif',mono='Menlo, Consolas, monospace';
const PI=Math.PI,TAU=PI*2,cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,u)=>a+(b-a)*u,sm=u=>(u=cl(u),u*u*(3-2*u)),rand=n=>{let x=Math.sin(n*27.3127+318)*9918;return x-Math.floor(x)};
function path(color,width=1,fill=false){if(fill){c.fillStyle=color;c.fill()}else{c.lineWidth=width;c.strokeStyle=color;c.stroke()}}
function line(x1,y1,x2,y2,color=ink,w=1){c.beginPath();c.moveTo(x1,y1);c.lineTo(x2,y2);path(color,w)}
function rect(x,y,w,h,color,r=0){c.fillStyle=color;if(r){c.beginPath();c.roundRect(x,y,w,h,r);c.fill()}else c.fillRect(x,y,w,h)}
function dot(x,y,r,color){c.beginPath();c.arc(x,y,Math.max(r,0),0,TAU);path(color,0,true)}
function txt(str,x,y,size,color=ink,font=sans,weight=400,align='left',spacing=0){
 c.font=weight+' '+size+'px '+font;c.textAlign=align;c.fillStyle=color;
 if(spacing)c.letterSpacing=spacing+'px';
 c.fillText(str,x,y);const w=c.measureText(str).width;
 if(spacing)c.letterSpacing='0px';return w;
}
function mus(code,x,y,size=sp*4,col=ink,align='left'){return txt(String.fromCodePoint(code),x,y,size,col,'Bravura',400,align)}
function grad(x,y,X,F,stops){let g=c.createLinearGradient(x,y,X,F);for(const [k,v] of stops)g.addColorStop(k,v);return g}
function glow(x,y,r,color,flat=1){c.save();c.translate(x,y);c.scale(1,flat);let g=c.createRadialGradient(0,0,0,0,0,r);g.addColorStop(0,color);g.addColorStop(1,color.slice(0,7)+'00');rect(-r,-r,r*2,r*2,g);c.restore()}
function alpha(f,fn){c.save();c.globalAlpha*=cl(f);fn();c.restore()}
function offscreen(f){let a=document.createElement('canvas');a.width=W;a.height=H;let ctx=c;c=a.getContext('2d');f();c=ctx;return a}
function fbm(x,seed){let s=0;for(let i=0;i<9;i++){let z=x*(2**i),k=Math.floor(z);s+=(mix(rand(k+seed),rand(k+1+seed),sm(z-k))-.5)*1.7**(-i);seed+=918}return s}
function landscape(){
 const im=c.createImageData(W,H),a=im.data;
 let z=7696,noise=()=>((z=Math.imul(1664525,z)+1013904223|0)>>>0)/4294967296;
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){
  let i=(y*W+x)*4,u=(x/W-.475)*2,v=y/H*1.65-.48;
  let grit=(noise()+noise()+noise()-1.5)*8,shade=(u*u+v*v)*5;
  a[i]=251+grit-shade;a[i+1]=248+grit-shade*1.28;a[i+2]=237+grit-shade*1.57;a[i+3]=255;
 }
 c.putImageData(im,0,0);
 for(let i=0;i<22000;i++){
  const x=noise()*W,y=noise()*H,sz=noise()**5*3+.3;
  line(x,y,x+sz,y+3*noise()-1.5,noise()<.3?'#fefdf7aa':'#75552314',noise()*.7+.25);
 }
 // Wet ink, dry edges, ragged silhouettes and successive washes of mist.
 for(let l=0;l<6;l++){
  const peaks=[];
  for(let x=0;x<=W;x++){
   const u=x/W;
   let p=Math.pow(Math.abs(2*u-1),1.22),a=.5+.5*Math.cos(u*14+l*1.2);
   const baseline=KEYTOP-108+23*l-(88+36*a)*p;
   peaks.push(Math.round(baseline+fbm(x/175+3.41,l*38+921)*66*(.56+.8*p)+fbm(x/21+9,l*125+1)*5));
  }
  let col=['#a9967933','#87847834','#57635a4b','#39463960','#202e2885','#1c2422ac'][l];
  for(let n=0;n<3;n++){
   c.beginPath();c.moveTo(0,KEYTOP+7);
   for(let x=0;x<=W;x++)c.lineTo(x,peaks[x]+noise()*2+n*2);
   c.lineTo(W,KEYTOP+6);c.closePath();
   alpha(.48,()=>path(grad(0,Math.min(...peaks),0,KEYTOP+20,[[0,col],[.66,col.slice(0,7)+'20'],[1,col.slice(0,7)+'14']]),0,true));
  }
  for(let n=0;n<13400;n++){
   const x=Math.floor(noise()*W),u=noise()**2,y=peaks[x]+u*83;
   if(y>=KEYTOP)continue;
   alpha(.045*(l+1)*(1-u),()=>line(x,y,x-3*noise(),y+noise()*4+1,col,.4+noise()*1.6));
  }
  if(l>=3)for(let k=0;k<380;k++){
   let x=Math.floor(noise()*W),y=peaks[x]+noise()*48,s=(8+17*noise()**3)*(l-2)*.4;
   if(y>KEYTOP||Math.abs(x/W-.5)<.27)continue;
   alpha(.42,()=>{line(x,y,x,y-s,col,1);for(let j=0;j<9;j++){let a=s*(j+2)/12;line(x-a*.29*noise(),y-s+a,x+a*.26*noise(),y-s+a-noise()*2,col,1.5)}});
  }
 }
 for(let i=0;i<4;i++)glow(W*(i/3),KEYTOP-54+12*Math.sin(i),W*.34,'#fffbed91',.07);
}
function resize(){
 small=matchMedia('(max-aspect-ratio:1/1)').matches;W=canvas.width=small?880:1920;H=canvas.height=small?1400:1080;
 KEYTOP=small?875:674;BASE=small?1140:944;sp=small?24:25;Y=small?395:292;
 notationLayer.width=W;notationLayer.height=H;
 back=offscreen(landscape);
}
let hit=[],used=new Map();
function button(key,title,x,y,w,h,action){hit.push({key,title,x,y,w,h,action})}
function buttons(state){
 const old=used;used=new Map();
 for(const b of hit){
  let el=old.get(b.key);if(!el){
   el=document.createElement(b.key==='seek'?'input':'button');
   if(b.key==='seek'){el.type='range';el.min=0;el.step=.005;el.oninput=()=>actions.seek(+el.value)}
   else el.onclick=()=>el.cmd();
   layer.appendChild(el);
  }
  el.cmd=b.action;el.setAttribute('aria-label',b.title);el.title=b.title;
  if(b.key==='seek'){el.max=state.track.duration;el.value=state.t}
  el.style.cssText='left:'+b.x*100/W+'%;top:'+b.y*100/H+'%;width:'+b.w*100/W+'%;height:'+b.h*100/H+'%';
  used.set(b.key,el);old.delete(b.key);
 }
 for(const el of old.values())el.remove();
}
const names=['C','C♯','D','E♭','E','F','F♯','G','G♯','A','B♭','B'];
const note=m=>names[m%12]+(Math.floor(m/12)-1),pitchName=m=>names[m%12]+'₀₁₂₃₄₅₆₇₈₉'[Math.floor(m/12)-1];
const degree=m=>Math.floor(m/12)*7+[0,0,1,2,2,3,3,4,4,5,6,6][m%12];
function nameplate(){
 // A cut seal, cast around a pair of eighth notes.
 c.save();c.translate(small?37:85,small?44:41);c.rotate(-.042);
 rect(0,0,58,62,red,5);c.beginPath();c.roundRect(4,4,50,54,3);path('#fff8df',1.8);
 c.beginPath();c.moveTo(19,42);c.lineTo(19,19);c.lineTo(44,13);c.lineTo(44,37);path(paper,3);
 line(19,22,43,16,paper,3);
 for(let i=0;i<2;i++){
  c.beginPath();c.ellipse(15+i*24,43-i*5,6.8,4.8,-.37,0,TAU);path(paper,1,true)
 }
 for(let i=0;i<360;i++)rect(rand(i)*56,rand(i+11)*61,rand(i+43)*1.7,.9,'#ffe8bc77');
 c.restore();
 txt('听见错音',small?116:164,95,57,ink,song,800,'left',4);
}
function iconArrow(x,y,up){
 line(x,y+9*up,x,y-12*up,ink,2.4);line(x,y-12*up,x-8,y-4*up,ink,2.4);line(x,y-12*up,x+8,y-4*up,ink,2.4);
 c.beginPath();c.moveTo(x-13,y+7);c.lineTo(x-13,y+15);c.lineTo(x+13,y+15);c.lineTo(x+13,y+7);path(ink,2.1)
}
function header(s){
 nameplate();
 phraseName(s);
 let ix=W-(small?376:510),iy=71;
 const xx=small?392:1221;
 const buttonText=s.custom?small?'钢琴':'回钢琴':small?'吉他':'听吉他';
 c.save();c.translate(xx,iy-2);
 if(s.custom){
  c.beginPath();c.moveTo(9,-10);c.lineTo(-3,-10);c.bezierCurveTo(-17,-10,-17,8,-4,8);c.lineTo(8,8);path(ink,2.5);
  line(7,8,1,2,ink,2.3);line(7,8,1,14,ink,2.3)
 }else{
  c.rotate(.69);
  c.beginPath();c.moveTo(0,-6);c.bezierCurveTo(-7,-6,-8,-3,-7,1);c.bezierCurveTo(-7,5,-11,5,-11,11);c.bezierCurveTo(-11,21,11,21,11,11);c.bezierCurveTo(11,5,7,5,7,1);c.bezierCurveTo(8,-3,7,-6,0,-6);path(ink,2);
  dot(0,4,3,ink);line(0,2,0,-17,ink,2.7);line(-2,-15,2,-20,ink,4);line(-4,12,4,12,ink,1.9)
 }
 c.restore();
 txt(buttonText,xx+(small?22:26),iy+7,small?28:24,ink,sans,500);
 button('recorded',s.custom?'回钢琴':'听吉他',xx-18,iy-35,small?106:140,70,actions.recorded);
 if(!small)line(ix-92,iy-15,ix-92,iy+13,'#ad9e82',1);
 function item(key,label,dir,fn){
  iconArrow(ix,iy-3,dir);
  let d=txt(label,ix+25,iy+7,small?29:24,ink,sans,500);button(key,label,ix-22,iy-35,d+60,70,fn);ix+=d+(small?72:98)
 }
 item('open',small?'导入':'导入录音',1,actions.open);
 item('save',small?'MIDI':'导出 MIDI',-1,actions.midi);
 let hx=W-(small?59:105);c.beginPath();c.arc(hx,iy-1,16,0,TAU);path(ink,1.8);txt('i',hx,iy+9,28,ink,roman,'italic 600','center');
 button('info','操作与识别详情',hx-33,iy-33,66,66,actions.info);
 let ly=small?135:139;line(small?37:85,ly,W-(small?37:85),ly,'#6c604977',1.3);
}
function deltaText(d){return (d>0?'高':'低')+'了'+(Math.abs(d)===1?'半音':Math.abs(d)===2?'一个全音':Math.abs(d)+' 个半音')}
function ring(x,y,rx,ry,color=red,f=1){
 c.save();c.translate(x,y);c.rotate(-.35);
 for(let i=0;i<3;i++){
  c.beginPath();c.ellipse(1.3*i,-1*i,rx+i*1.8,ry-i*1.3,i*.024,-2.55,-2.55+TAU*cl(f)*(i===0?1.06:i===1?.92:.35));path(color,[3.3,1.5,1.7][i]);
 }
 c.restore();
}
function timeText(t){let v=Math.max(0,Math.floor(t+.001));return String(Math.floor(v/60)).padStart(2,'0')+':'+String(v%60).padStart(2,'0')}
function currentNote(notes,t){
 let l=0,r=notes.length;while(l<r){let m=(l+r)>>1;if(notes[m].t<=t)l=m+1;else r=m}return Math.max(0,l-1)
}
function barLines(ns,x0,x1,y,g,showTime,bass){
 for(let i=0;i<5;i++)line(x0,y+i*g,x1,y+i*g,'#39362f',g*.051);
 line(x0,y,x0,y+4*g,ink,g*.073);
 mus(bass?0xe062:0xe050,x0+g*.55,y+g*(bass?1:3),g*4.05);
 if(showTime){mus(0xe086,x0+g*4.3,y+g,4*g);mus(0xe088,x0+g*4.3,y+3*g,4*g)}
}
function notesOnStaff(list,base,g,s,mini,bass){
 const toneY=m=>base+g*.5*((bass?degree(57):degree(77))-degree(m));
 const heavy=mini?1.12:1;
 let groups=[],run=null;
 for(const n of list){
  n.y=toneY(n.m);
  let key=n.beam;
  if(key!=null&&run&&run.k===key&&n.u===1){run.push(n)}else{run=[n];groups.push(run);run.k=n.u===1?key:null}
 }
 for(const group of groups){
  const f=group[0],l=group.at(-1);
  let up=group.reduce((a,n)=>a+n.y,0)/group.length>base+g*2;
  let dir=up?-1:1,dx=-dir*g*.53;
  let sl=group.length>1?cl((l.y-f.y)*.33,-g*.7,g*.7):0,ex=(up?Math.min:Math.max)(...group.map(n=>n.y))+dir*g*3.12-sl*.5;
  if(group.length>1){
   c.beginPath();let x=f.x+dx,X=l.x+dx;
   c.moveTo(x-g*.04,ex);c.lineTo(X+g*.04,ex+sl);c.lineTo(X+g*.04,ex+sl-dir*.51*g);c.lineTo(x-g*.04,ex-dir*.51*g);c.closePath();path(ink,0,true)
  }
  for(const n of group){
   let {x,y,m,u,idx,err}=n;
   const col=err&&!s.original&&(!mini||cueProgress(s,err.order)>0)?red:n.now?gold:ink;
   for(let v=base-g;v>=y-.3;v-=g)line(x-.9*g,v,x+.9*g,v,ink,g*.075);
   for(let v=base+5*g;v<=y+.3;v+=g)line(x-.9*g,v,x+.9*g,v,ink,g*.075);
   if(names[m%12].length>1)mus(names[m%12].endsWith('♭')?0xe260:0xe262,x-g*1.94,y,4*g,col);
   if(n.natural)mus(0xe261,x-g*1.85,y,4*g,col);
   if(n.now){
    for(let i=0;i<(err?0:2);i++){
     const life=cl(n.age*2.15-i*.18);
     alpha((1-life)*.69,()=>{c.beginPath();c.arc(x,y,g*(1+life*1.77),0,TAU);path(col,1.3*(1-life)+.4)})
    }
    glow(x,y,g*2.6,col===red?'#e84a214e':'#f6a61b78');dot(x,y,g*.93,col===red?'#cd422c27':'#eda32a42');
    c.beginPath();c.arc(x,y,g*(1+Math.min(.6,n.age)*.55),0,TAU);path(col,err?.55:1.7)
   }
   mus(u>=4?0xe0a3:0xe0a4,x,y,4*g,col,'center');
   if(u===3||u===6)dot(x+g,y+(Math.abs(y-base)%g===0?-g*.5:0),g*.17,col);
   let h=ex+sl*(x-f.x)/(l.x-f.x||1);
   line(x+dx,y+.12*g*dir,x+dx,h,col,.093*g*heavy);
   if(group.length===1&&u===1)mus(up?0xe240:0xe241,x+dx-g*.047,h,4*g,col);
   if(err&&!s.original){
    ring(x-(names[m%12].length>1?g*.67:0),y,g*(names[m%12].length>1?1.87:1.24),g*1.18,red,mini?cueProgress(s,err.order):1);
   }
   if(!s.show&&s.marks.has(idx)){ring(x,y,g*1.23,g*1.05,'#946319')}
   if(!s.compare&&x>(mini?20:0)&&x<W&&(!s.show||err||!mini)&&(!mini||cueProgress(s,err.order)>.15)){
    const w=g*(mini?3.95:3.2),height=g*4.5;
    button((mini?'m':'n')+idx,err?'对听第 '+(err.order+1)+' 处':s.show?'从 '+note(m)+' 回放':(s.marks.has(idx)?'取消标记':'标记此音'),x-w/2,y-height/2,w,height,()=>err?actions.compare(err.order):s.show?actions.listen(n.t):actions.mark(idx))
   }
  }
 }
}
function slur(a,b,y,depth,col=ink){
 let w=b-a;c.beginPath();c.moveTo(a,y);c.bezierCurveTo(a+w*.31,y+depth,b-w*.31,y+depth,b,y);c.bezierCurveTo(b-w*.28,y+depth*.83,a+w*.28,y+depth*.83,a,y);path(col,0,true)
}
function birds(x,y,size,theta){
 c.save();c.translate(x,y);c.rotate(theta);c.scale(size,size);
 c.beginPath();c.moveTo(-16,-3);c.bezierCurveTo(-11,-5,-4,-4,0,1);c.bezierCurveTo(4,-4,11,-7,17,-6);c.bezierCurveTo(10,-5,4,-1,.2,4);c.bezierCurveTo(-4,0,-10,-3,-16,-3);path('#333832cd',1,true);c.restore()
}

function layoutKeys(center){
 const range=small?15:25,mid=Math.floor(center/12)*7+(center%12>=6?4:0);
 const start=mid-Math.floor(range/2),unit=W/(range-.65);
 function keyx(m){
  let d=degree(m),acc=names[m%12][1];
  return (d-start+.175+(acc==='♯'?.5:acc==='♭'?-.5:0))*unit
 }
 let keys=[];for(let i=16;i<114;i++){let x=keyx(i);if(x>=-unit&&x<W+unit)keys.push({x,m:i,dark:names[i%12].length>1})}
 return {keys,unit,keyx}
}
function piano(info,m,force,wrong,guide,ghosts){
 const {keys,unit}=info,y=KEYTOP,h=BASE-y,ah=h*.62;
 // The red felt is set back in the shadow of the fallboard.
 rect(0,y-18,W,h+19,black);
 rect(0,y-18,W,17,grad(0,y-18,0,y,[[0,'#3a261d'],[.12,'#8c402a'],[.28,'#62180f'],[.74,'#ae3d2e'],[1,'#380e0b']]));
 rect(0,y-19,W,1,'#c5984f');
 for(let {x,m:k,dark} of keys){
  if(dark)continue;
  let w=unit-1.9,ax=x-w/2,pr=(k===m?force:0),depth=pr*8;
  let bot=BASE-12+depth;
  rect(ax,y,w,h-2,grad(0,BASE-16,0,BASE,[[0,'#665744'],[.3,'#a59987'],[1,'#413b32']]),4);
  rect(ax,y,w,bot-y,grad(0,y,0,bot,[[0,'#897d67'],[.066,'#b9ae9a'],[.20,'#d8d0bf'],[.61,'#f2eadb'],[.9,'#fff9ec'],[.987,'#fbf2dd'],[1,'#ad9d81']]),4);
  rect(ax,y,w,bot-y,grad(ax,0,ax+w,0,[[0,'#463c2e57'],[.03,'#564b392d'],[.11,'#21180e0a'],[.68,'#fffaee1c'],[.975,'#fffef0ab'],[1,'#8d7e6675']]),4);
  line(ax+2,bot-4,ax+w-2,bot-4,'#ffffef',2.5);
  let rt=ghosts.get(k)||0;
  if(rt)rect(ax,y,w,h-12,'#de9f3d'+Math.round(75*rt).toString(16).padStart(2,'0'),3);
  if(pr>.01)alpha(Math.min(1,pr*1.6),()=>{
   rect(ax+.5,y,w-1,bot-y,grad(0,y,0,bot,[[0,wrong?'#8a2115':'#97450d'],[.4,wrong?'#ce3526':'#ed8822'],[.84,wrong?'#f45832':'#ffbc47'],[1,wrong?'#ffc286':'#ffe69a']]),3);
   line(ax+1,y,ax+1,bot,'#ffebbf',2);line(ax+w-1,y,ax+w-1,bot,'#ffffda',2);
   glow(x,bot-40,43,wrong?'#ff9c68c2':'#fff4a9ad');
   printPitch(k,x,bot-26,Math.min(36,unit*.51),wrong?'#691206':'#532d00','center');
   line(x-14,bot-16,x+14,bot-16,wrong?'#891f0c':'#965112',1.7);
  });
  if(k===guide&&k!==m)alpha(cl(force*1.88),()=>{
   c.beginPath();c.arc(x,bot-43,Math.min(26,unit*.39),0,TAU);path('#a86f10',2.35);
   printPitch(k,x,bot-34,Math.min(27,unit*.36),'#754b10','center')
  })
  if(k%12===0&&pr<.02&&k!==guide&&x>unit*.34&&x<W-unit*.34)txt(note(k),x,bot-28,small?21:17,'#756d5b',roman,500,'center');
 }
 for(let {x,m:k,dark} of keys){
  if(!dark)continue;
  let pr=k===m?force:0,w=unit*.616,b=ah+pr*5;
  c.save();c.translate(x,y);
  c.shadowBlur=10;c.shadowColor='#33261980';c.shadowOffsetX=5;c.shadowOffsetY=8;
  rect(-w/2-1,-1,w+2,b,'#100f0e',5);
  c.shadowColor='transparent';
  rect(-w/2,-2,w,b,grad(0,b-25,0,b,[[0,'#393632'],[.25,'#141311'],[.91,'#070705'],[1,'#211f1c']]),4);
  rect(-w/2+1,-2,w-2,b-18,grad(-w/2,0,w/2,0,[[0,'#12110f'],[.046,'#53504b'],[.086,'#2b2b28'],[.17,'#191917'],[.73,'#121212'],[.92,'#242421'],[.965,'#393735'],[1,'#0c0b0a']]),3);
  rect(-w/2+3,0,w-6,b-20,grad(0,0,0,b,[[0,'#00000090'],[.38,'#11111111'],[.7,'#6b686225'],[.80,'#eeeeee21'],[.86,'#ececec04'],[.9,'#ffffff29'],[1,'#05050300']]),2);
  if(pr>.01)alpha(cl(pr*1.65),()=>{
   rect(-w/2,-2,w,b-16,grad(0,0,0,b,[[0,wrong?'#4d1006':'#633309'],[.55,wrong?'#ad2214':'#a14d0b'],[.88,wrong?'#ff512d':'#ffab2d'],[1,'#ffd790']]),4);
   printPitch(k,0,b-39,Math.min(27,w*.565),'#fff7d7','center');
   line(-9,b-30,9,b-30,'#fff4bb',1.5)
  });
  line(-w/2+3,b-20,w/2-3,b-20,'#fffffb54',1);
  if(k===guide&&k!==m)alpha(cl(force*1.88),()=>{c.beginPath();c.arc(0,b-47,w*.44,0,TAU);path('#f6c272',2.3);printPitch(k,0,b-39,Math.min(22,w*.45),'#fff7d7','center')})
  c.restore()
 }
 rect(0,y,W,h,grad(0,0,W,0,[[0,'#17140f4a'],[.19,'#18100504'],[.75,'#ffffff00'],[1,'#1b120945']]));
 rect(0,y,W,30,grad(0,y,0,y+30,[[0,'#130e0888'],[1,'#24140000']]));
}
function resonance(x,y,x2,y2,t,energy,wrong,age,seed=0,partials){
 const dx=x2-x,dy=y2-y;
 if(dy<24||energy<.02)return;
 const a=dx>0?1:-1,old=!partials;
 const spec=partials||[1,.65,.33,.14];
 const col=wrong?'#c5270e':'#a85d07';
 const glowCol=wrong?'#ee3715':'#ed9710';
 const reach=Math.min(1.23,(Math.abs(dx)+dy)/560);
 const focus=1-sm(age/.45);
 // Four vibrating components are weighted by measured partials, slowed for the eye.
 function wave(u,f=0){
  let s=Math.sin(PI*u),ph=TAU*u+1.25*t+seed;
  let life=age*5.75,warp=0;
  for(let i=0;i<4;i++){
   const harmonic=i+1;
   warp+=Math.sin(PI*harmonic*u)*Math.cos(life*(1+.5*i)+f*.48)*(spec[i]||0)/harmonic;
  }
  let spread=dy*.302*(.64+.54*Math.cos(ph+.35*t)+.28*Math.sin(2*ph+life*.35))*reach;
  let vx=a*dy*(.144*Math.sin(ph+.65*t)+.067*Math.sin(PI*3*u+seed))+.111*dy*warp;
  let r=s*f;
  return [x+dx*sm(u)+s*vx+spread*r*1.32,y+dy*u-dx*.077*r*Math.sin(ph-.6)+warp*dy*.036]
 }
 alpha(energy,()=>{
  const count=old?7:16;
  for(let j=-count;j<=count;j++){
   const f=j/count;c.beginPath();
   let steps=old?33:59;
   for(let i=0;i<=steps;i++){let [ax,ay]=wave(i/steps,f);i?c.lineTo(ax,ay):c.moveTo(ax,ay)}
   path(col+(j===0?'ba':j%5===0?'98':'64'),j===0?2.45:j%5===0?1.45:.99)
  }
  if(old)return;
  for(let i=0;i<4;i++){
   if(!(spec[i]>.085))continue;
   const phase=(Math.max(0,age)*3.5+i*.197)%1,f=[-.09,.63,-.72,.21][i];
   const [bx,by]=wave(sm(phase),f);
   alpha(spec[i]*Math.sin(PI*phase),()=>{
    glow(bx,by,i?22:39,glowCol+'b9');
    dot(bx,by,i?3.2:5.1,'#fffdce')
   });
  }
  for(let i=1;i<168;i++){
   let q=i*2+seed,drift=rand(q+58),u=1-((rand(q)+t*(.18+.46*drift))%1);
   let [px,py]=wave(u,rand(q+1)*2-1),z=Math.sin(PI*u),size=.75+3.2*rand(q+77)**5;
   px+=z*(rand(q+19)-.5)*(78+55*focus);py+=z*(drift-.5)*43;
   dot(px,py,size,wrong?(i%2?'#cd321cbd':'#b4332687'):(i%2?'#c28429c2':'#b76e1778'));
   if(size>2.5){glow(px,py,13,'#ffcd5688');dot(px,py,size*.7,'#fffbd6')}
  }
  glow(x2,y2,141+38*focus,wrong?'#fa3818ac':'#ffad24d8',.49);glow(x2,y2,75,'#ffea75c8',.7);
  glow(x2,y2,50,'#fffbce',.56);dot(x2,y2,8,'#fffed3');
  line(x2-54,y2,x2+54,y2,'#ffffec99',2.5)
 });
}
function horizon(t){
 for(let i=0;i<34;i++){
  let x=(rand(i)*W+t*7)%W,y=KEYTOP-36-rand(i+49)*137+5*Math.sin(.7*t+i);
  dot(x,y,1+rand(i+10)*2,'#b576245e')
 }
 for(let i=0;i<5;i++)birds(W*.793+23*Math.sin(t*.17)+i*42,KEYTOP-139+Math.sin(i*1.42+t*.33)*15-i*8,[.7,1,.54,.8,.44][i],Math.sin(t*1.21+i)*.23);
}
function scene(s){
 const t=s.t,arr=s.track.notes;
 const idx=currentNote(arr,t),n=arr[idx],age=t===0?.119:Math.max(0,t-n.t),g=sp;
 let k=layoutKeys(s.center);if(k.keyx(n.m)<k.unit*.4||k.keyx(n.m)>W-k.unit*.4)k=layoutKeys(n.m);let x2=k.keyx(n.m);
 const err=s.show?s.errors.find(e=>e.j===idx):null;
 const wrong=!!err&&!s.original;
 let active=s.overview?0:noteEnergy(s,n);
 let ghost=new Map();
 for(let i=idx-1;i>=0&&arr[i].t>t-1.1;i--)ghost.set(arr[i].m,cl(1-(t-arr[i].t)/1.1));
 if(s.overview){rect(0,KEYTOP-280,W,267,grad(0,KEYTOP-280,0,KEYTOP,[[0,'#f9f5e900'],[.46,'#f9f5e991'],[.85,'#f9f5e9c5'],[1,'#f9f5e901']]));redOverview(s,k);return}
 const first=small?226:362,far=W-(small?45:96);
 const v=s.custom?s.track.scroll:(small?235:326);
 const clef=small?30:82,left=small?193:273;
 const viewT=t;
 const paperT=s.custom?soloPosition(arr,t):(t-arr[0].t)*v;
 const lastX=s.custom?arr.at(-1).paperX:(arr.at(-1).t-arr[0].t)*v;
 const shift=Math.max(0,Math.min(paperT-W*.458+first,lastX-(far-first-(small?91:170))));
 const baseX=first-shift;
 const sx=q=>baseX+(s.custom?soloPosition(arr,q):(q-arr[0].t)*v),x=sx(n.t);
 const bass=s.custom&&n.bass;
 const shift8=s.custom?n.shift8:0;const mY=m=>Y+.5*g*((bass?degree(57):degree(77))-degree(m+shift8));
 let y=mY(n.m);
 const px=q=>s.custom?baseX+q.paperX:sx(q.t);
 let list=arr.filter(q=>px(q)>left-325&&px(q)<far+330).map(q=>({...q,m:q.m+shift8,x:px(q),now:q.idx===idx&&!!active,age,err:s.show?s.errors.find(d=>d.j===q.idx):null}));
 horizon(s.clock);
 // The moving leader and its fading afterimages terminate at the sounding key.
 c.save();c.beginPath();c.rect(0,Y-64,W,KEYTOP-Y+66);c.clip();
 if(active){
  for(let i=idx-2;i<idx;i++)if(arr[i]&&t-arr[i].t<.8){
   const a=arr[i];resonance(sx(a.t),mY(a.m)+7,k.keyx(a.m),KEYTOP-7,s.clock,cl(1-(t-a.t)/.85)*.35,false,t-a.t,i*.093)
  }
  resonance(x,y+8,x2,KEYTOP-7,s.clock,active,wrong,age,idx*.093,stringAt(n,age).p)
 }
 c.restore();
 barLines(list,clef,far,Y,g,!s.custom,bass);if(shift8)txt(shift8<0?'8va':'8vb',clef+117,Y+g*2.45,28,ink,roman,'italic 600');
 const capY=Y-70;
 if(!small){
  if(!s.custom){
   txt('Dolce',clef+7,capY+6,35,ink,roman,'italic 600');
   mus(0xe1d5,clef+116,capY+4,g*2.28);dot(clef+138,capY-2,2.6,ink);txt('= 64',clef+149,capY+4,29,ink,roman);
   mus([0xe52c,0xe52c,0xe52d,0xe520,0xe52d,0xe52c,0xe522,0xe52b][n.b]||0xe52c,clef+17,Y+g*7.13,77);
  }else txt('Rubato',clef+7,capY+3,36,ink,roman,'italic 600');
  txt(s.custom?(active?(n.cents>0?'+':'')+n.cents+' 音分':'独奏声部'):'第 '+(n.b+1)+' 小节',far,capY,21,gray,sans,500,'right',2)
 }
 const baseContext=c,top=small?225:156,bottom=KEYTOP-20;
 c=notationLayer.getContext('2d');c.clearRect(left,top,far-left,bottom-top);
 c.save();c.beginPath();c.rect(left,top,far-left,bottom-top);c.clip();
 if(!s.custom){
  for(let i=0;i<8;i++){
   const bar=arr.filter(a=>a.b===i);if(!bar.length)continue;
   let a=sx(bar[0].t),b=sx(bar.at(-1).t);
   if(i){let leftDistance=(a-sx(arr[bar[0].idx-1].t));let bx=a-leftDistance*(names[bar[0].m%12].length>1?.71:.45);line(bx,Y,bx,Y+g*4,ink,2.1)}
   if(i===7){line(a+108,Y,a+108,Y+4*g,ink,2.3);line(a+117,Y,a+117,Y+4*g,ink,7)}
   if(i!==7&&i%2===0)slur(a+8,b-9,Y-g*1.44,-23);
   if(i===1||i===5){let q=a+108,o=b-16;line(q,Y+6.9*g,o,Y+6.9*g-8,ink,1.65);line(q,Y+6.9*g,o,Y+6.9*g+8,ink,1.65)}
   if(i===3||i===6)mus(i===3?0xe520:0xe522,a+20,Y+7.3*g,72)
  }
 }
 let before=hit.length;
 notesOnStaff(list,Y,g,s,false,bass);
 // The engraved strip alone fades into the margins. Stationary tempo, staff,
 // measure number and the painted landscape stay on the separate sheet below.
 const f=(small?30:50)/(far-left);
 c.globalCompositeOperation='destination-in';
 rect(left,top,far-left,bottom-top,grad(left,0,far,0,[[0,'#00000000'],[f,'#000'],[1-f,'#000'],[1,'#00000000']]));
 c.restore();
 c=baseContext;
 c.drawImage(notationLayer,left,top,far-left,bottom-top,left,top,far-left,bottom-top);
 hit=hit.filter((b,i)=>i<before||b.x+b.w/2>left+6&&b.x+b.w/2<far-6);
 if(active){
  let cx=cl(sx(cl(viewT,arr[0].t,arr.at(-1).t)),small?175:440,far-(small?130:262)),cy=Y-(small?99:84),col=wrong?red:ink;
  let width=printPitch(n.m,cx-8,cy,small?62:66,col,'right');
  txt(n.hz.toFixed(1)+' Hz',cx+10,cy-4,small?25:27,wrong?red:gray,roman,500);
  line(cx-width-10,cy+13,cx+111,cy+13,wrong?red:'#b8843d',1.5)
 }
 piano(k,n.m,active,wrong,wrong?err.expected.m:0,ghost);
 if(active)lightKey(x2,wrong,age,idx,active);
}
function footer(s){
 rect(0,BASE,W,H-BASE,grad(0,BASE,0,H,[[0,'#0d0d0b'],[.058,'#1a1916'],[.53,'#22201b'],[1,'#191815']]));
 const y=BASE+(small?65:66),x=small?75:118;
 let next=s.show&&!s.custom;
 dot(x,y,small?42:37,paper);
 if(!s.playing){c.beginPath();c.moveTo(x-8,y-15);c.lineTo(x+16,y);c.lineTo(x-8,y+15);path(black,0,true)}
 else{rect(x-10,y-13,6,26,black);rect(x+4,y-13,6,26,black)}
 button('play',s.playing?'暂停':'播放',x-46,y-46,92,92,actions.play);
 let rx=x+(small?94:90);
 c.beginPath();c.arc(rx,y,14,-PI*.77,PI*.95);path(paper,2.8);
 c.beginPath();c.moveTo(rx-11,y-19);c.lineTo(rx-11,y-8);c.lineTo(rx+1,y-8);path(paper,2.7);
 button('reset','回到开头',rx-31,y-34,62,68,actions.reset);
 const x0=rx+(small?62:66),x1=small?608:s.custom?1430:1195;
 const wave=s.track.wave,prog=s.t/s.track.duration;
 for(let i=0;i<x1-x0;i+=5){
  const u=i/(x1-x0),a=Math.floor(u*wave.length),b=Math.ceil((i+5)/(x1-x0)*wave.length);
  const h=1.5+Math.max(...wave.slice(a,b),0)**.77*24;
  rect(x0+i,y-h,2.7,h*2,u<prog?'#e9c286':'#898577',2)
 }
 if(!s.custom){
  let pins=next?s.errors.filter(e=>cueProgress(s,e.order)>.1).map(e=>e.played):[...s.marks].map(j=>s.track.notes[j]);
  for(let p of pins){
   let xx=mix(x0,x1,p.t/s.track.duration);
   line(xx,y-24,xx,y+24,next?'#fc6d50':'#ffcd7b',3);
   dot(xx,y-30,5.3,next?'#ff6a4a':'#ffcd7b');
  }
 }
 line(mix(x0,x1,prog),y-31,mix(x0,x1,prog),y+31,paper,2.3);
 button('seek','拖动定位',x0,y-28,x1-x0,56);
 txt(timeText(s.t),x1+37,y+8,small?27:23,paper,mono);
 txt(' / '+timeText(s.track.duration),x1+(small?117:107),y+8,small?27:23,'#c2bdb1',mono);
 let py=small?BASE+183:y;
 if(small)line(43,BASE+126,W-43,BASE+126,'#666250');
 if(s.custom){
  txt('再导入',small?W/2:W-155,py+12,small?36:27,paper,sans,500,'center');
  button('another','再导入一段录音',small?W/2-126:W-258,py-44,240,88,actions.open);return
 }
 if(next){
  let val=small?58:1461;
  txt('对听',val,py+9,small?33:23,'#f3ead6',sans,500);
  const gap=small?108:61;
  for(let j=0;j<s.errors.length;j++){
   if(cueProgress(s,j)<=.1)continue;
   let xx=val+(small?147:85)+gap*j,color=(s.focus===j&&!s.overview||redSound(s)?.index===j)?'#ff7658':'#ebd0ae';
   txt(String(j+1).padStart(2,'0'),xx,py+10,small?37:29,color,roman,600,'center');
   if(s.focus===j&&!s.overview||redSound(s)?.index===j)line(xx-18,py+20,xx+18,py+20,color,2);
   button('cmp'+j,'对听第 '+(j+1)+' 处',xx-gap*.49,py-38,gap*.98,76,()=>actions.compare(j));
  }
  let endX=W-(small?149:151);
  txt(s.overview?'重新盲听':'查看总谱',endX,py+10,small?35:25,paper,sans,550,'center');
  button('overview',s.overview?'重新盲听':'查看总谱',endX-98,py-39,202,78,s.overview?actions.demo:actions.overview)
 }else{
  let mx=small?207:1524;
  txt('标记'+(s.marks.size?' · '+s.marks.size:''),mx,py+10,small?35:25,paper,sans,500,'center');
  if(!small){rect(mx+65,py-15,38,34,'#46433d',4);txt('M',mx+84,py+9,21,paper,mono,500,'center')}
  button('mark','标记或取消当前音 M',mx-77,py-39,190,78,()=>actions.mark());
  const bx=W-(small?239:181);
  rect(bx-(small?180:99),py-(small?45:35),small?360:202,small?90:70,s.t>=s.track.duration-.01?'#d5442a':'#bb351f',5);
  txt('揭晓错音',bx-12,py+10,small?35:25,'#fff9ee',sans,550,'center');
  let ax=bx+(small?116:73);line(ax-17,py+1,ax+3,py+1,paper,2.2);line(ax-6,py-7,ax+3,py+1,paper,2.2);line(ax-6,py+9,ax+3,py+1,paper,2.2);
  button('reveal','揭晓错音',bx-(small?180:99),py-45,small?360:202,90,actions.overview)
 }
}
function draw(s,interactive=true){
 if(!back)resize();
 hit=[];c.drawImage(back,0,0);
 header(s);if(s.compare)comparison(s);else scene(s);footer(s);
 if(interactive)buttons(s)
}

