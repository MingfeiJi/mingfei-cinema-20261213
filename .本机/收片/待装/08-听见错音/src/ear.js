// Mono, sample rates >= 8 kHz. Analysis is self contained. No access to score or ground truth.
(function(exports){
'use strict';
const clamp=(x,min,max)=>Math.min(max,Math.max(min,x)), med=a=>a.sort((a,b)=>a-b)[a.length>>1]||0;
function spectrum(N){
 const re=new Float64Array(N),im=new Float64Array(N),cos=[],sin=[],swap=[];
 for(let i=0;i<N;i++){
  cos[i]=Math.cos(2*Math.PI*i/N);sin[i]=-Math.sin(2*Math.PI*i/N);
  let j=0;for(let k=N;k>1;k>>=1)j=j*2+(Math.floor(i*k/N)&1);swap[i]=j;
 }
 return (data,pos,length)=>{
  for(let i=0;i<N;i++){let j=swap[i];im[i]=0;
   re[i]=j>=length?0:(data[pos+j]||0)*(.5-.5*cos[Math.floor(N*j/length)]);
  }
  for(let s=2;s<=N;s*=2){
   let h=s/2;for(let o=0;o<N;o+=s)for(let a=o,b=o+h,m=0;a<o+h;a++,b++,m+=N/s){
    let x=re[b]*cos[m]-im[b]*sin[m],y=re[b]*sin[m]+im[b]*cos[m];
    re[b]=re[a]-x;im[b]=im[a]-y;re[a]+=x;im[a]+=y;
   }
  }
  const out=new Float32Array(N/2);for(let i=0;i<N/2;i++)out[i]=Math.sqrt(re[i]*re[i]+im[i]*im[i]);return out;
 };
}
function detect(pcm,sampleRate){
 const step=Math.max(1,Math.floor(sampleRate/10500)),sr=sampleRate/step,n=Math.ceil(pcm.length/step);
 let raw=new Float32Array(n),top=0,last=0,y=0;
 for(let i=0;i<n;i++){
  let sum=0;for(let j=i*step;j<Math.min(pcm.length,(i+1)*step);j++)sum+=pcm[j];
  const a=sum/step;y=.984*y+a-last;last=a;raw[i]=y;top=Math.max(top,Math.abs(y));
 }
 if(top<.00008)return {notes:[],wave:[],duration:pcm.length/sampleRate};
 for(let i=0;i<n;i++)raw[i]/=top;
 const dt=.006,hop=Math.round(sr*dt),sec=hop/sr,flux=[],ampl=[];
 const spec=spectrum(1024),short=spectrum(512),df=sr/1024;
 let prev=null,prev2=null;
 for(let p=0;p<n;p+=hop){
  let r=0;for(let j=p;j<Math.min(n,p+hop);j++)r+=raw[j]*raw[j];ampl.push(Math.sqrt(r/hop));
  const bins=short(raw,p-2*hop,4*hop);let onset=0;
  for(let j=3;j<Math.min(210,bins.length);j++){
   let m=prev2?Math.max(prev2[j-1],prev2[j],prev2[j+1]):0;
   onset+=Math.max(0,Math.sqrt(bins[j]) - Math.sqrt(m)*1.10);
  }
  flux.push(onset);prev2=prev;prev=bins;
 }
 const peak=ampl.reduce((s,x)=>Math.max(s,x),0);
 const floor=med([...ampl]);
 const gate=Math.min(peak*.06,Math.max(.008*peak,floor*.17));
 const fmax=flux.reduce((s,x)=>Math.max(s,x),0);
 // A plucked string may have much more energy at a harmonic than at its fundamental.
 // Check low spectral peaks against periodicity of the waveform itself.
 function periodHz(center,high){
  const maxLag=Math.ceil(sr/42),minLag=Math.floor(sr/390),len=Math.floor(sr*.055);
  const off=Math.max(0,Math.min(n-len-maxLag-1,center-Math.floor((len+maxLag)/2)));
  if(off+maxLag+len>=n)return high;
  const v=new Float64Array(maxLag+1);let cumulative=0;
  for(let lag=1;lag<=maxLag;lag++){
   let d=0;for(let j=off;j<off+len;j+=2){let e=raw[j]-raw[j+lag];d+=e*e}
   cumulative+=d;v[lag]=lag*d/(cumulative+1e-14);
  }
  let best=0;
  for(let j=minLag;j<maxLag;j++){
   if(v[j]<=v[j-1]&&v[j]<=v[j+1]&&v[j]<.235&&(!best||v[j]<v[best]*.36-.007))best=j
  }
  if(!best)return high;
  const a=v[best-1],b=v[best],d=v[best+1];
  const freq=sr/(best+clamp(.5*(a-d)/(a-2*b+d||1),-.5,.5));
  const ratio=high/freq;
  return Math.abs(ratio-Math.round(ratio))<.11&&ratio>.83?freq:high
 }
 // Salience is evaluated on peaks, not a quantized note grid. Harmonic agreement
 // and the concentration of energy over a stable plateau suppress fret and key noise.
 function tone(p){
  const win=Math.min(1024,Math.floor(sr*.061)),center=Math.round(p*hop);
  const f=spec(raw,center-(win>>1),win);
  let peaks=[],max=0,energy=0,lo=Math.max(3,Math.floor(42/df)),hi=Math.min(490,Math.floor(4150/df));
  for(let k=lo;k<hi;k++){
   energy+=f[k]*f[k];if(f[k]>max)max=f[k];
  }
  for(let k=lo;k<hi;k++){
   if(f[k]<max*.032||f[k]<f[k-1]||f[k]<f[k+1])continue;
   const a=Math.log(f[k-1]+1e-8),b=Math.log(f[k]+1e-8),c=Math.log(f[k+1]+1e-8);
   const shift=clamp(.5*(a-c)/(a-2*b+c||1),-.5,.5);
   const hz=(k+shift)*df,power=Math.exp(b-.25*(a-c)*shift);
   peaks.push([hz,power,k])
  }
  if(!peaks.length||max<.0001)return [0,0,0,0,0];
  peaks.sort((a,b)=>b[1]-a[1]);peaks.length=Math.min(peaks.length,19);
  let best=0,bestHz=0,runner=0,clarity=0,toneLevel=0;
  let tested=[];
  for(let j=0;j<Math.min(6,peaks.length);j++){
   for(let partial=1;partial<=4;partial++){
    const hz=peaks[j][0]/partial;
    if(hz<41||hz>1550||tested.some(q=>Math.abs(q/hz-1)<.019))continue;
    tested.push(hz);
    let sharp=0,harm=0,base=0,count=0,acc=0,norm=0,odd=0;
    for(let [v,pow,k] of peaks){
     const h=Math.round(v/hz);if(h<1||h>10)continue;
     const diff=Math.abs(v-hz*h);
     const tol=Math.max(8,Math.min(29,.014*v));
     if(diff>tol*1.6)continue;
     const val=pow/(1+(diff/tol)**2);
     if(h===1)base=Math.max(base,val);
     if(h%2)odd+=val;
     if(val>max*.118)count++;
     sharp+=val/(h**.42);
     harm+=val*val;
     const weight=(val/max)**1.52*Math.min(1.8,h);
     acc+=v/h*weight;norm+=weight
    }
    if(norm<.01||odd<max*.076||base<max*.045&&count<3)continue;
    let score=(sharp*.62+base*.38)*(base>max*.052?1:.78)*(1+.04*Math.min(4,count))*Math.min(1,(hz/365)**.29);
    if(score>best){
     runner=best;best=score;bestHz=acc/norm;clarity=clamp(harm*1.5*1024/win/energy,0,1);toneLevel=Math.sqrt(harm)/win*2.82
    }else if(score>runner)runner=score;
   }
  }
  if(!best)return [0,0,0,0,0];
  return [69+12*Math.log2(bestHz/440),bestHz,clarity,toneLevel,best/(runner+.001)]
 }
 const framesPitch=[];for(let i=0;i<ampl.length;i+=2)framesPitch.push(tone(i));
 const bins=framesPitch,shortGap=.078/sec, attacks=[];
 const levels=bins.map(q=>q[3]).sort((a,b)=>a-b);
 const high=levels[Math.floor(.95*levels.length)];
 const floorAmp=Math.max(gate*1.3,high*.145);
 const midNote=med(bins.filter(f=>f[3]>.43*high&&f[2]>.42).map(f=>f[0]));
 for(let i=0;i<flux.length;i++){
  const v=flux[i];
  if(v<.032*fmax||v<Math.max(...flux.slice(Math.max(0,i-5),i+6)))continue;
  const local=med(flux.slice(Math.max(0,i-21),i+22));
  if(v<local*2)continue;
  const strength=med(ampl.slice(i+1,i+11));
  if(strength<gate*1.35)continue;
  if(attacks.length&&i-attacks.at(-1).i<shortGap){
   if(v>attacks.at(-1).v)attacks.pop();else continue;
  }
  attacks.push({i,v})
 }
 // Smooth pitch changes: a hammer-on or a slide can settle without a second attack.
 let stable=[],lastNote=-1;
 for(let j=0;j<bins.length-4;j++){
  const u=bins[j],m=Math.round(u[0]);
  if(u[2]<.46||m===lastNote||u[3]<gate||m<29||m>103)continue;
  let patch=bins.slice(j,j+6);
  let valid=patch.filter(f=>Math.abs(f[0]-m)<.52&&f[2]>.50&&f[3]>gate);
  if(valid.length<5)continue;
  const near=attacks.some(a=>Math.abs(a.i-j*2)<.071/sec);
  if(!near&&lastNote>=0){
   const prev=bins.slice(Math.max(0,j-5),j);
   const loudness=valid.reduce((sum,f)=>sum+f[3],0)/valid.length;
   const support=prev.filter(f=>f[3]>gate&&f[2]>.45&&Math.abs(f[0]-lastNote)<.71).length;
   const fluxHere=Math.max(...flux.slice(Math.max(0,j*2-6),j*2+5));
   if(support>=2&&loudness>high*.23&&fluxHere>.009*fmax&&Math.abs(m-lastNote)<=7){
    stable.push({i:j*2,v:fluxHere,slur:true})
   }
  }
  lastNote=m
 }
 let candidates=attacks.concat(stable).sort((a,b)=>a.i-b.i);
 const notes=[];
 for(let j=0;j<candidates.length;j++){
  let {i,v,slur}=candidates[j],end=candidates[j+1]?.i||ampl.length;
  const vrel=v/fmax;
  const before=med(ampl.slice(Math.max(0,i-12),i-1)),strength=med(ampl.slice(i+3,i+13));
  let body=[];
  for(let k=Math.ceil((i+4)/2);k<Math.min((end-1)/2,(i+19)/2);k++){
   const f=bins[k];if(f&&f[0]&&f[3]>=gate*.7)body.push(f)
  }
  if(body.length<3)continue;
  // Group estimates by pitch then refine the winning group's frequency.
  const modes=new Map();
  for(let f of body){
   let m=Math.round(f[0]);modes.set(m,(modes.get(m)||0)+f[2]**1.4*Math.sqrt(f[3]))
  }
  let m=[...modes].sort((a,b)=>b[1]-a[1])[0][0];
  let agreed=body.filter(f=>Math.abs(f[0]-m)<.68);
  if(agreed.length<3||m<29||m>103)continue;
  let pos=med(agreed.map(f=>f[0])),hz=440*2**((pos-69)/12);
  // Low open strings favour the second/third harmonic. Only substitute a lower
  // period if it persists over the body of the note, and is consistent with the register.
  if(hz<340&&midNote<58){
   let low=[];
   for(let off of [6,9,12,15,18,21,24,27,30]){
    if(i+off>=end-2)break;
    low.push(periodHz((i+off)*hop,hz))
   }
   const f0=med(low);
   if(low.length>=3&&f0>41&&f0<hz*.75&&f0<155){hz=f0;pos=69+12*Math.log2(hz/440)}
  }
  m=Math.round(pos);
  let quality=med(agreed.map(f=>f[2]));
  let toneAmp=med(agreed.map(f=>f[3]));
  if(quality<.41||toneAmp<floorAmp||quality*agreed.length<1.66)continue;
  if(Math.abs(midNote-m)>15&&toneAmp<high*.45&&quality<.92)continue;
  if(vrel<.097&&toneAmp<high*.29&&quality<.75)continue;
  const prev=notes.at(-1);
  if(prev&&prev.t+prev.d>=i*sec-.02){
   if((prev.m===m&&(vrel<.16||slur||strength<before*.88&&vrel<.29))||(m-prev.m===12&&vrel<.075&&strength<prev.amp*peak)){
    prev.d=Math.min(pcm.length/sampleRate,end*sec)-prev.t;continue
   }
   if(vrel<.125&&strength<before*.72&&quality<.74)continue;
  }
  let stop=end;
  for(let k=i+10;k<end-4;k++)if(ampl[k]<gate&&med(ampl.slice(k,k+6))<gate){stop=k;break;}
  if(stop-i<.052/sec)continue;
  // Relative partial strengths drive the vibrating lines in the player.
  // Measure the decoded signal at the fundamental and its first three overtones.
  const specLen=Math.min(1024,Math.floor(sr*.061));
  const probe=spec(raw,Math.max(0,Math.round((i+9)*hop-specLen/2)),specLen);
  const partials=[1,2,3,4].map(h=>{
   const k=Math.round(h*hz/df);
   return k<1||k>probe.length-2?0:Math.max(probe[k-1],probe[k],probe[k+1])
  });
  const norm=Math.max(1e-5,...partials);
  const overtones=partials.map(v=>Math.sqrt(v/norm));
  notes.push({m,hz,overtones,cents:Math.round((pos-m)*100),t:i*sec,d:Math.min((stop-i)*sec,pcm.length/sampleRate-i*sec),amp:strength/peak,attack:vrel,clarity:quality,slur:!!slur});
 }

 return {notes,wave:ampl.map(a=>a/peak),resolution:sec,duration:pcm.length/sampleRate};
}
// Time-only one-to-one alignment. Pitch is never used to choose a match.
function align(a,b,tolerance=.125){
 let pairs=[],j=0;
 for(let i=0;i<a.length;i++){
  while(j<b.length&&b[j].t<a[i].t-tolerance)j++;
  if(j>=b.length)break;
  while(j+1<b.length&&Math.abs(b[j+1].t-a[i].t)<Math.abs(b[j].t-a[i].t))j++;
  if(Math.abs(a[i].t-b[j].t)<=tolerance)pairs.push([i,j++]);
 }
 return pairs;
}
function differences(notes,score){
 return align(score,notes).filter(([i,j])=>score[i].m!==notes[j].m).map(([i,j])=>({i,j,expected:score[i],played:notes[j],delta:notes[j].m-score[i].m}));
}
function grade(notes,score,truth){
 const pairs=align(truth,notes), n=truth.length;
 let times=pairs.map(([i,j])=>Math.abs(truth[i].t-notes[j].t));
 let pitch=pairs.filter(([i,j])=>truth[i].m===notes[j].m).length;
 const found=differences(notes,score).map(d=>d.i), targets=differences(truth,score).map(d=>d.i);
 return {n,detected:notes.length,extra:notes.length-pairs.length,missing:n-pairs.length,pitch,onset:times.filter(t=>t<=.050).length,mae:times.reduce((a,b)=>a+b*1000,0)/(times.length||1),hit:found.filter(i=>targets.includes(i)).length,errors:targets.length,falseAlarms:found.filter(i=>!targets.includes(i)).length};
}
exports.Ear={detect,differences,align,grade};
})(typeof module==='object'?module.exports:window);
