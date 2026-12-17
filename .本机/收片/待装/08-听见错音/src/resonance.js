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

// A free-rhythm engraving for imported solos. Keep a little extra room for
// accidentals and compress silent bars. Interpolation preserves every onset.
function spaceSolo(r){
 const a=r.notes;
 let key=a.map(v=>v.m).sort((a,b)=>a-b)[a.length>>1];
 let bass=key<59,octave=0;
 let beam=-1,len=0;
 const gaps=a.slice(1).map((n,i)=>n.t-a[i].t).sort((a,b)=>a-b);
 const median=gaps[gaps.length>>1]||.32;
 const velocity=cl(122/median,294,510);
 let pos=0;
 for(let i=0;i<a.length;i++){
  const q=a[i],prev=a[i-1],gap=prev?q.t-prev.t:0;
  const accel=names[q.m%12].length>1||q.natural;
  if(prev)pos+=cl(gap*velocity,accel?106:83,338);
  if(bass&&q.m>=72)bass=false;
  if(!bass&&q.m<=48)bass=true;
  if(bass)octave=q.m<36||octave>0&&q.m<41?12:0;
  else octave=q.m>87||octave<0&&q.m>82?-12:0;
  q.bass=bass;q.shift8=octave;q.paperX=pos;
  let gapAfter=a[i+1]?a[i+1].t-q.t:q.sounding;
  const time=Math.min(gapAfter,q.sounding+.11);
  q.u=time<.37?1:time<.73?2:time<.92?3:time<1.4?4:6;
  if(q.u===1){
   if(!prev||prev.u!==1||gap>.37||prev.bass!==bass||len>2||Math.abs(q.m-prev.m)>=9||Math.abs(q.m-a[beam].m)>=10){beam=i;len=1}
   else len++;
   q.beam=beam;
  }
 }
 for(let i=0;i<a.length;i++){
  const a0=a[i-1],n=a[i],a1=a[i+1];
  const left=a0?(n.paperX-a0.paperX)/(n.t-a0.t):0;
  const right=a1?(a1.paperX-n.paperX)/(a1.t-n.t):0;
  n.speed=2*left*right/(left+right||1)
 }
 r.scroll=velocity;
}
function soloPosition(arr,t){
 if(t<=arr[0].t)return arr[0].paperX;
 if(t>=arr.at(-1).t)return arr.at(-1).paperX;
 const i=currentNote(arr,t),a=arr[i],b=arr[i+1],d=b.t-a.t,u=cl((t-a.t)/d);
 return mix(a.paperX,b.paperX,sm(u))+d*u*(1-u)*(a.speed*(1-u)-b.speed*u)
}

