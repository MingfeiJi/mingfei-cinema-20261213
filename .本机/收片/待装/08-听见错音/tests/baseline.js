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
 const dt=.006,hop=Math.round(sr*dt),sec=hop/sr,flux=[],frames=[],ampl=[];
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
 function pitch(p){
  const win=Math.min(1000,Math.floor(sr*.074));
  const f=spec(raw,Math.round(p*hop)-Math.floor(win/2),win);
  let best=-1,bk=0,second=0;
  for(let k=Math.ceil(58/df);k<Math.min(220,Math.round(1600/df));k++){
   if(f[k]<f[k-1]||f[k]<f[k+1])continue;
   let weight=f[k];
   for(let i=2;i<=5;i++){
    let j=k*i;if(j>f.length-4)break;
    let pk=Math.max(f[j-1],f[j],f[j+1]);
    weight+=Math.min(3*f[k],pk)*[0,0,.54,.36,.25,.17][i];
   }
   weight*=Math.min(1,Math.pow(k*df/350,.36));if(weight>best){second=best;best=weight;bk=k}else if(weight>second)second=weight;
  }
  if(bk<=0)return [0,0,0];
  const a=Math.log(f[bk-1]+1e-8),b=Math.log(f[bk]+1e-8),c=Math.log(f[bk+1]+1e-8);
  let hz=(bk+clamp(.5*(a-c)/(a-2*b+c||1),-.5,.5))*df;
  if(hz<355)hz=periodHz(p*hop,hz);
  return [69+12*Math.log2(hz/440),hz,best/(second+.001)];
 }
 const peak=ampl.reduce((s,x)=>Math.max(s,x),0);
 const floor=med([...ampl]);
 const gate=Math.min(peak*.06,Math.max(.008*peak,floor*.17));
 const fmax=flux.reduce((s,x)=>Math.max(s,x),0);
 const candidates=[];
 for(let i=0;i<flux.length;i++){
  const v=flux[i];
  if(v<fmax*.055||v<Math.max(...flux.slice(Math.max(0,i-7),i+8)))continue;
  const local=med(flux.slice(Math.max(0,i-26),i+24));
  if(v<Math.max(fmax*.085,local*2.25))continue;
  const ahead=ampl.slice(i,i+11),prevAmp=med(ampl.slice(Math.max(0,i-11),i));
  const strength=med(ahead);
  if(strength<gate*1.5||strength<prevAmp*.72&&v<fmax*.22)continue;
  let start=i;while(start>Math.max(i-3,0)&&ampl[start-1]>Math.max(strength*.18,prevAmp*1.18))start--;
  if(candidates.length&&start-candidates.at(-1).i<.088/sec){
   if(v>candidates.at(-1).v)candidates.pop();else continue;
  }
  candidates.push({i:start,v,strength});
 }
 const notes=[];
 for(let j=0;j<candidates.length;j++){
  let {i,v,strength}=candidates[j],end=candidates[j+1]?.i||ampl.length;
  let arr=[];
  for(let k=i+6;k<Math.min(i+31,end-3);k+=3){
    let q=pitch(k);if(q[0]&&ampl[k]>gate)arr.push(q);
  }
  if(!arr.length)continue;
  let pos=med(arr.map(q=>q[0])),m=Math.round(pos),hz=440*2**((pos-69)/12);
  if(m<29||m>103)continue;
  let stop=end;
  for(let k=i+10;k<end-5;k++)if(ampl[k]<gate&&med(ampl.slice(k,k+6))<gate){stop=k;break;}
  if(stop-i<.063/sec)continue;
  // Suppress weak spectral ripples during the uninterrupted decay of a sustained pitch.
  const previous=notes.at(-1);
  if(previous?.m===m&&previous.t+previous.d>=i*sec-.015&&v/fmax<.16&&strength/peak<previous.amp*1.12){
   previous.d=Math.min(stop*sec,pcm.length/sampleRate)-previous.t;continue
  }
  notes.push({m,hz,cents:Math.round((pos-m)*100),t:i*sec,d:Math.min((stop-i)*sec,pcm.length/sampleRate-i*sec),amp:strength/peak,attack:v/fmax,clarity:med(arr.map(q=>q[2]))});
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
