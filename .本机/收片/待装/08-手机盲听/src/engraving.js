// Re-engraved from the piano player. Only drawing primitives remain.
'use strict';
const canvas=document.getElementById('paper');
const W=1080,H=1920,KEYTOP=1258,BASE=1660,sp=34;
let c=canvas.getContext('2d',{alpha:false});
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
const names=['C','C♯','D','E♭','E','F','F♯','G','G♯','A','B♭','B'];
const note=m=>names[m%12]+(Math.floor(m/12)-1),pitchName=m=>names[m%12]+'₀₁₂₃₄₅₆₇₈₉'[Math.floor(m/12)-1];
const degree=m=>Math.floor(m/12)*7+[0,0,1,2,2,3,3,4,4,5,6,6][m%12];
function nameplate(x,y){
 // A cut seal, cast around a pair of eighth notes.
 c.save();c.translate(x,y);c.rotate(-.042);
 rect(0,0,58,62,red,5);c.beginPath();c.roundRect(4,4,50,54,3);path('#fff8df',1.8);
 c.beginPath();c.moveTo(19,42);c.lineTo(19,19);c.lineTo(44,13);c.lineTo(44,37);path(paper,3);
 line(19,22,43,16,paper,3);
 for(let i=0;i<2;i++){
  c.beginPath();c.ellipse(15+i*24,43-i*5,6.8,4.8,-.37,0,TAU);path(paper,1,true)
 }
 for(let i=0;i<360;i++)rect(rand(i)*56,rand(i+11)*61,rand(i+43)*1.7,.9,'#ffe8bc77');
 c.restore();
 txt('听见错音',x+79,y+49,51,ink,song,800,'left',4);
}
function deltaText(d){return (d>0?'高':'低')+'了'+(Math.abs(d)===1?'半音':Math.abs(d)===2?'一个全音':Math.abs(d)+' 个半音')}
function ring(x,y,rx,ry,color=red,f=1){
 c.save();c.translate(x,y);c.rotate(-.35);
 for(let i=0;i<3;i++){
  c.beginPath();c.ellipse(1.3*i,-1*i,rx+i*1.8,ry-i*1.3,i*.024,-2.55,-2.55+TAU*cl(f)*(i===0?1.06:i===1?.92:.35));path(color,[3.3,1.5,1.7][i]);
 }
 c.restore();
}
function barLines(ns,x0,x1,y,g,showTime,bass){
 for(let i=0;i<5;i++)line(x0,y+i*g,x1,y+i*g,'#39362f',g*.051);
 line(x0,y,x0,y+4*g,ink,g*.073);
 mus(bass?0xe062:0xe050,x0+g*.55,y+g*(bass?1:3),g*4.05);
 if(showTime){mus(0xe086,x0+g*4.3,y+g,4*g);mus(0xe088,x0+g*4.3,y+3*g,4*g)}
}
function notesOnStaff(list,base,g){
 const bass=false;
 const toneY=m=>base+g*.5*((bass?degree(57):degree(77))-degree(m));
 const heavy=1.1;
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
   const col=err?red:n.now?'#9f5408':ink;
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
   if(err)ring(x-(names[m%12].length>1?g*.66:0),y,g*(names[m%12].length>1?1.9:1.25),g*1.16,red,n.circle??1)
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

// Piano. The middle C5 sits at x = 410. Main playing range stays clear of the right action rail.
function layoutKeys(){
 const unit=82;
 function keyx(m){
  const mod=names[m%12][1];
  return (degree(m)-37+(mod==='♯'?.5:mod==='♭'?-.5:0))*unit
 }
 const keys=[];
 for(let i=56;i<93;i++){
  let x=keyx(i);if(x>=-unit&&x<=W+unit)keys.push({x,m:i,dark:names[i%12].length>1})
 }
 return {unit,keys,keyx}
}
function piano(info,m,force,wrong,guide,ghosts){
 const {keys,unit}=info,y=KEYTOP,h=BASE-y,ah=h*.55;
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
   glow(x,bot-110,43,wrong?'#ff9c68c2':'#fff4a9ad');
   printPitch(k,x,bot-112,Math.min(48,unit*.59),wrong?'#691206':'#532d00','center');
   line(x-14,bot-102,x+14,bot-102,wrong?'#891f0c':'#965112',1.7);
  });
  if(k===guide&&k!==m)alpha(cl(force*1.88),()=>{
   c.beginPath();c.arc(x,bot-124,Math.min(31,unit*.39),0,TAU);path('#a86f10',2.35);
   printPitch(k,x,bot-115,Math.min(34,unit*.42),'#754b10','center')
  })
  if(k%12===0&&pr<.02&&k!==guide&&x>unit*.34&&x<W-unit*.34)txt(note(k),x,bot-105,23,'#756d5b',roman,500,'center');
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
   printPitch(k,0,b-39,Math.min(33,w*.65),'#fff7d7','center');
   line(-13,b-30,13,b-30,'#fff4bb',1.5)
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
 const col=wrong?'#c32910':'#ac5d00';
 const glowCol=wrong?'#ee3715':'#ed9710';
 const reach=Math.min(1.13,(Math.abs(dx)+dy)/521);
 const focus=1-sm(age/.45);
 // Four vibrating components are weighted by measured partials, slowed for the eye.
 function wave(u,f=0){
  let s=Math.sin(PI*u),ph=TAU*u+1.25*t+seed;
  let life=age*5.75,warp=0;
  for(let i=0;i<4;i++){
   const harmonic=i+1;
   warp+=Math.sin(PI*harmonic*u)*Math.cos(life*(1+.5*i)+f*.48)*(spec[i]||0)/harmonic;
  }
  let spread=Math.min(510,dy)*.335*(.64+.54*Math.cos(ph+.35*t)+.28*Math.sin(2*ph+life*.35))*reach;
  let vx=a*Math.min(570,dy)*(.164*Math.sin(ph+.65*t)+.067*Math.sin(PI*3*u+seed))+.102*Math.min(550,dy)*warp;
  let r=s*f;
  return [x+dx*sm(u)+s*vx+spread*r*1.32,y+dy*u-dx*.077*r*Math.sin(ph-.6)+warp*dy*.036]
 }
 alpha(energy,()=>{
  const count=old?7:16;
  for(let j=-count;j<=count;j++){
   const f=j/count;c.beginPath();
   let steps=old?33:59;
   for(let i=0;i<=steps;i++){let [ax,ay]=wave(i/steps,f);i?c.lineTo(ax,ay):c.moveTo(ax,ay)}
   path(col+(j===0?'dd':j%5===0?'b3':'79'),j===0?3.3:j%5===0?2:1.2)
  }
  if(old)return;
  for(let i=0;i<4;i++){
   if(!(spec[i]>.085))continue;
   const phase=(Math.max(0,age)*3.5+i*.197)%1,f=[-.09,.63,-.72,.21][i];
   const [bx,by]=wave(sm(phase),f);
   alpha(spec[i]*Math.sin(PI*phase),()=>{
    glow(bx,by,i?25:47,glowCol+'b9');
    dot(bx,by,i?3.9:6.4,'#fffdce')
   });
  }
  for(let i=1;i<207;i++){
   let q=i*2+seed,drift=rand(q+58),u=1-((rand(q)+t*(.18+.46*drift))%1);
   let [px,py]=wave(u,rand(q+1)*2-1),z=Math.sin(PI*u),size=1.05+3.65*rand(q+77)**5;
   px+=z*(rand(q+19)-.5)*(78+55*focus);py+=z*(drift-.5)*43;
   dot(px,py,size,wrong?(i%2?'#cd321cbd':'#b4332687'):(i%2?'#c28429c2':'#b76e1778'));
   if(size>2.9){glow(px,py,16,'#ffcd56a8');dot(px,py,size*.7,'#fffbd6')}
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
 for(let i=0;i<5;i++)birds(W*.66+35*Math.sin(t*.24)+i*44,KEYTOP-78+Math.sin(i*1.42+t*.43)*14-i*8,[.82,1.18,.62,.9,.51][i],Math.sin(t*1.21+i)*.23);
}
// Measure partials along the decay of a detected note. The detector never sees the score.
// The visual envelope and key release can outlast a noisy transient between two real notes.
function stringProfiles(notes,pcm,sr){
 const stride=Math.max(1,Math.floor(sr/11000));
 const step=.024;
 for(let i=0;i<notes.length;i++){
  const n=notes[i],until=Math.min((notes[i+1]?.t??pcm.length/sr)-n.t,Math.max(4,n.d+.54));
  const span=cl(4.1/n.hz,.042,.082);
  const count=Math.round(span*sr/stride);
  const w=TAU*n.hz/sr*stride;
  const re=[1,2,3,4].map(()=>new Float32Array(count));
  const im=re.map(()=>new Float32Array(count));
  for(let j=0;j<count;j++){
   const wnd=.5-.5*Math.cos(TAU*j/count);
   for(let h=0;h<4;h++){
    if((h+1)*n.hz>=.47*sr/stride)continue;
    const a=(h+1)*w*j;
    re[h][j]=Math.cos(a)*wnd;
    im[h][j]=Math.sin(a)*wnd
   }
  }
  const data=[];let peak=0;
  const stop=Math.max(step,until-span*.37);
  for(let u=0;u<stop;u+=step){
   const off=Math.round(sr*(n.t+u-span/2));
   let p=[],sum=0;
   for(let h=0;h<4;h++){
    let x=0,y=0;
    for(let j=0;j<count;j++){
     const index=off+j*stride,s=index<0||index>=pcm.length?0:pcm[index];
     x+=s*re[h][j];y+=s*im[h][j]
    }
    const energy=Math.sqrt(x*x+y*y);
    p.push(energy);sum+=energy*energy/(h+1)
   }
   const top=Math.max(...p,1e-6);
   const v=Math.sqrt(sum);
   if(u<.23)peak=Math.max(peak,v);
   data.push({v,p:p.map(x=>Math.sqrt(x/top))});
  }
  let end=until,below=0;
  for(let j=0;j<data.length;j++){
   const a=data[j];a.v=cl(a.v/(peak||1));
   if(j<3)continue;
   below=a.v<(i===notes.length-1?.023:.063)?below+1:0;
   if(below===4){end=Math.min(end,(j-2)*step);break}
  }
  n.vibration={step,data};
  n.sounding=Math.min(until,Math.max(.056,end));
 }
}
function stringAt(n,age){
 if(!n.vibration)return {v:n.amp,p:n.overtones};
 const {data,step}=n.vibration,i=cl(age/step,0,data.length-1);
 const a=data[Math.floor(i)],b=data[Math.ceil(i)],f=i%1;
 return {v:mix(a.v,b.v,f),p:a.p.map((v,k)=>mix(v,b.p[k],f))}
}
// Engrave accidentals using the same music typeface as the score.
// Several platform fonts leave the flat a whole CJK character wide.
function printPitch(m,x,y,size,color=ink,align='left'){
 const token=names[m%12],digit=String(Math.floor(m/12)-1),mod=token[1];
 c.font='600 '+size+'px '+roman;
 const w=c.measureText(token[0]).width;
 c.font='600 '+(.49*size)+'px '+roman;
 const ws=c.measureText(digit).width;
 const accidental=mod?(mod==='♭'?.32:.418)*size:0;
 const width=w+ws+accidental+.028*size;
 if(align==='right')x-=width;
 if(align==='center')x-=width*.5;
 txt(token[0],x,y,size,color,roman,600);
 if(mod)mus(mod==='♭'?0xe260:0xe262,x+w+.047*size,y-(mod==='♭'?.197:.32)*size,size*.914,color);
 txt(digit,x+w+accidental+.028*size,y+size*.024,size*.49,color,roman,600);
 return width
}

function volumeAt(track,t){
 const wave=track.wave, i=cl(Math.floor(t/track.resolution),0,wave.length-1);
 let sum=0,w=0;
 for(let k=-6;k<=4;k++){
  const a=1-Math.abs(k)*.14;sum+=a*(wave[i+k]||0);w+=a
 }
 return cl(sum/(w||1))
}
function noteEnergy(s,n){
 const age=s.t-n.t,d=n.sounding??n.d,vol=.18*volumeAt(s.track,s.t)+.82*stringAt(n,age).v;
 if(s.t===0&&!s.playing)return .86;
 if(age<0||age>d+.04)return 0;
 const touch=cl(1.52*n.amp+.1)**.5;
 return cl((.092+touch*.146+.67*Math.sqrt(vol)+.364*Math.exp(-age*10))*sm((age+.012)/.042)*(1-sm((age-d+.025)/.065)))
}
function rosette(x,y,size,col){
 c.save();c.translate(x,y);c.rotate(Math.PI/4);rect(-size,-size,size*2,size*2,col);c.restore();
}
function lightKey(x,wrong,age,idx,power){
 alpha(cl(power*1.68),()=>{
  glow(x,KEYTOP,145,wrong?'#ff5529bc':'#ffb832cc',.53);glow(x,KEYTOP-4,61,'#fff6acb1',.6);dot(x,KEYTOP-6,7,'#fffed0');
  for(let i=1;i<64;i++){
   let q=rand(i+idx)*.47,d=age+q*.17,life=cl(1-d/.48);
   if(life<.01)continue;
   let px=x+(rand(i+54)-.5)*(22+d*440),py=KEYTOP-7-(33+335*q)*(1-life)**.7;
   alpha(life,()=>dot(px,py,1+rand(i)*2.55,i%3?'#fff5a4':wrong?'#c92a12':'#d7870a'))
  }
 });
}
