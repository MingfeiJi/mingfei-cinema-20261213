// A proofreader's spread. Left and right are two independent transcriptions.
// Both examples use the same pulse and framing so a change of pitch is easy to see.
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
function phraseName(s){
 let line1=s.coda?'《山雨初歇》　尾声':s.custom?(s.track.microphone?'吉他实录　·　':'')+'识别出 '+s.track.notes.length+' 个音':s.overview?(s.film?(s.tapeTime==null?'《山雨初歇》　听见了吗？':'《山雨初歇》　重听错音'):'《山雨初歇》　点红圈对听'):s.compare?'第 '+(s.focus+1)+' 处　·　第 '+(s.errors[s.focus].expected.b+1)+' 小节':s.show?'《山雨初歇》　点红圈对听':s.t>=s.track.duration-.02?'听完了，看看你找对了几处。':s.t>4.45&&!s.film?'听到错音，点一下音符。':s.film&&s.t>12.68?'你听出了几处？':'这段旋律里，藏了几处错音？';
 let badge=s.custom?'扒谱':s.overview?'揭晓':s.compare?'对听':s.show?(s.original?'原谱':'复听'):'盲听';
 const a=small?34:28,b=small?35:34;
 let x=small?47:570,y=small?184:78;
 txt(badge,x,y+5,a,red,sans,600,'left',4);
 line(x+2*a+28,y-24,x+2*a+28,y+10,'#998b70',1.5);
 const width=txt(line1,x+2*a+56,y+7,b,ink,song,600);
 if(s.compare)txt('采样模拟',x+2*a+92+width,y+5,small?23:22,gray,sans,500,'left',1);
}
function comparison(s){
 const err=s.errors[s.focus],playing=s.original?0:1,t=s.t,idx=currentNote(s.track.notes,t),n=s.track.notes[idx],age=t-n.t;
 const k=layoutKeys(s.center),power=noteEnergy(s,n);
 let pulseKey=null;
 const sheets=[originalTrack,blind];
 const y0=small?309:326,g=small?22:28;
 const margin=small?39:85,L=small?W-margin*2:W/2-184;
 const starts=small?[margin,margin]:[margin,W-margin-L];
 const labels=['原谱','实弹'];
 let groups=[];
 for(let i=0;i<2;i++){
  const on=playing===i,notes=sheets[i].notes;
  const x=starts[i],y=y0+(small?i*271:0),mid=x+L*.547,ty=y-(small?62:92);
  const target=notes[err.j],key=i===0?err.expected.m:err.played.m,col=i===0?'#995f12':red;
  const roll=notes.slice(Math.max(0,err.j-2),err.j+3);
  const a=roll[0].t,b=roll.at(-1).t;
  const list=roll.map((q,j)=>{
    const pad=g*4.8,u=(q.t-a)/(b-a);
    const f=.6*u+.4*j/(roll.length-1);
    const xx=x+pad+(L-pad-g*1.65)*f;
    return {...q,x:xx,y:y+(degree(77)-degree(q.m))*.5*g,now:on&&q.idx===idx&&!!power,age,err:i&&q.idx===err.j?err:null}
  });
  groups.push({x,y,g,L,col,on,mid,ty,notes,list,target,key});
 }
 const liveGroup=groups[playing],cur=liveGroup.list.find(q=>q.idx===idx);
 horizon(s.clock);
 if(cur&&power){
  pulseKey=k.keyx(n.m);
  for(const a of liveGroup.list){
   const lag=t-a.t-(a.sounding??a.d);
   if(lag<0||lag>.67||a.idx>=idx)continue;
   resonance(a.x,a.y,k.keyx(a.m),KEYTOP-8,s.clock,cl(1-lag/.67)*.27,a.idx===err.j&&playing,t-a.t,a.idx*.13)
  }
  resonance(cur.x,cur.y+4,pulseKey,KEYTOP-7,s.clock,power,!!playing&&idx===err.j,Math.max(0,age),cur.idx*.13,stringAt(n,age).p);
 }
 if(!small){
  let cx=W*.5;line(cx-54,221,cx+54,221,'#9e543b',2.3);line(cx+54,221,cx+42,212,'#9e543b',2.3);line(cx+54,221,cx+42,230,'#9e543b',2.3);
  txt(deltaText(err.delta),cx,272,29,red,song,700,'center');
  line(cx,321,cx,371,'#ab9773',1);rosette(cx,386,5,'#9a8461');line(cx,401,cx,451,'#ab9773',1);
 }
 for(const [i,q] of groups.entries()){
  const {x,y,g,L,col,on,mid,ty,notes,list,target,key}=q;
  const labelY=ty;
  const glyphX=x+(small?232:258);
  let val=pitchName(key);
  alpha(on?1:.65,()=>{
   let ax=glyphX-(small?114:134);
   if(on&&s.playing){
    const amp=volumeAt(s.track,s.t);
    for(let u=-2;u<=2;u++){
     let h=5+(9-Math.abs(u)*2.3)*(.7+amp*1.68)*(.91+.31*Math.cos(u*3+s.clock*23));
     rect(ax-50+u*7,labelY-14-h,4,2*h,col,2)
    }
   }else{
    c.beginPath();c.moveTo(ax-55,labelY-26);c.lineTo(ax-36,labelY-14);c.lineTo(ax-55,labelY-2);path(col,1,true)
   }
   txt(labels[i],ax,labelY,small?34:39,ink,song,800);
   let width=printPitch(key,glyphX-19,labelY,small?58:74,col);
   txt(target.hz.toFixed(1)+' Hz',glyphX+width+3,labelY-2,small?26:30,'#514737',roman,500);
   if(small&&i===1)txt(deltaText(err.delta),x+L-12,labelY,30,red,song,700,'right');
   if(on){
    const u=cl((t-list[0].t)/(list.at(-1).t+list.at(-1).d-list[0].t));
    line(ax-64,labelY+16,x+L-33,labelY+16,'#b9a885',1);
    line(ax-64,labelY+16,mix(ax-64,x+L-33,u),labelY+16,col,3);
    dot(mix(ax-64,x+L-33,u),labelY+16,4,col)
   }
  });
  button('audition'+i,'听这一段'+labels[i],x+8,labelY-(small?46:70),L-16,small?256:328,()=>actions.compare(s.focus,i));
  alpha(on?1:.61,()=>{
   barLines(list,x,x+L,y,g,false,false);
   for(let j=1;j<list.length;j++)if(list[j].b!==list[j-1].b){
    let xx=mix(list[j-1].x,list[j].x,names[list[j].m%12].length>1?.34:.55);
    line(xx,y,xx,y+4*g,ink,2)
   }
   notesOnStaff(list,y,g,{...s,original:!i},false,false)
  });
  let tg=list.find(a=>a.idx===err.j);
  if(!i){
   let q=tg.x,yy=small?y-18:y-24;line(q-18,yy-15,q,yy,col,2.65);line(q,yy,q+18,yy-15,col,2.65)
  }
 }
 const mistakeNow=playing===1&&idx===err.j;
 piano(k,n.m,power,mistakeNow,mistakeNow?err.expected.m:0,new Map());
 if(power&&cur)lightKey(pulseKey,mistakeNow,age,idx,power);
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
// A sheet drawn over the previous page. The wooden rail and keys stay in place.
function brushWipe(previous,u){
 if(!previous||u>=1)return;
 const y0=small?211:140,y1=KEYTOP-20;
 const x=(W+418)*sm(u)-209;
 const edge=y=>x+(y-y0)/(y1-y0)*116-58+Math.sin(y*.016)*2.8;
 c.save();
 c.beginPath();c.rect(0,y0,W,y1-y0);c.clip();
 c.save();c.beginPath();c.moveTo(edge(y0),y0);
 for(let y=y0;y<=y1+8;y+=4)c.lineTo(edge(y)+rand(y)*1.75,y);
 c.lineTo(W,y1);c.lineTo(W,y0);c.closePath();c.clip();
 c.drawImage(previous,0,0);
 c.restore();
 // A little paper thickness, a fine dark edge, then a quickly dissipating shadow.
 c.save();c.transform(1,0,116/(y1-y0),1,x-58-116*y0/(y1-y0),0);
 rect(-112,y0,115,y1-y0,grad(-112,0,3,0,[[0,'#fffde900'],[.56,'#fffbe4ae'],[.89,'#fffdf0f4'],[1,'#dfd1af']]));
 rect(0,y0,117,y1-y0,grad(0,0,117,0,[[0,'#4228054c'],[.3,'#60482126'],[1,'#60482100']]));
 line(0,y0,0,y1,'#9b805682',1.3);line(-5,y0,-5,y1,'#fffce3c7',2.5);
 c.restore();
 c.restore();
 // Fade type to clean paper before the next heading. No superimposed lettering.
 const x0=small?0:516,hTop=small?137:17,w=small?W:666,h=small?73:108;
 const copyTitle=im=>c.drawImage(im,x0,hTop,w,h,x0,hTop,w,h);
 if(u<.24){
  copyTitle(back);
  alpha(1-sm(u/.24),()=>copyTitle(previous))
 }else if(u<.54)alpha(1-sm((u-.24)/.3),()=>copyTitle(back));
 if(u<.26)c.drawImage(previous,0,BASE,W,H-BASE,0,BASE,W,H-BASE);
 if(u<.41)alpha(1-sm(u/.41),()=>c.drawImage(previous,0,y1,W,BASE-y1,0,y1,W,BASE-y1));
}

