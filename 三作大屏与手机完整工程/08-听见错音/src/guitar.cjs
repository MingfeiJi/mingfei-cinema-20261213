// Read an unmodified copy of the supplied listening test, keep all labels outside the detector.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const input=process.argv[2]||'tests/guitarset-trio.json';
const blob=fs.readFileSync(input);
const text=(input.endsWith('.gz')?require('zlib').gunzipSync(blob):blob).toString('utf8');
const songs=JSON.parse(text.trim().startsWith('[')?text:text.split('const songs=')[1].split(',q=s=>document.')[0]);
const {Ear}=require(path.resolve(process.argv[3]||'src/ear.js'));
const hash=d=>crypto.createHash('sha256').update(d).digest('hex');
function test(x){
 const buf=Buffer.from(x.src.split(',')[1],'base64');
 if(buf.toString('ascii',0,4)!=='RIFF'||buf.readUInt16LE(22)!==1||buf.readUInt32LE(24)!==44100||buf.readUInt16LE(34)!==16)throw Error('Use the reference browser for other audio formats');
 let off=buf.indexOf('data')+8;
 const samples=Float32Array.from(new Int16Array(buf.buffer,buf.byteOffset+off,buf.readUInt32LE(off-4)/2),a=>a/32768);
 const notes=Ear.detect(samples,44100).notes;
 const refs=x.refs.map(([t,m,d])=>({t,m,d})),hits=new Map();
 function match(i,seen){
  const n=notes[i]
  for(let j=0;j<refs.length;j++){
   if(seen.has(j)||Math.abs(refs[j].t-n.t)>.05||refs[j].m!==n.m)continue
   seen.add(j)
   if(!hits.has(j)||match(hits.get(j),seen)){hits.set(j,i);return true}
  }
  return false
 }
 notes.forEach((_,i)=>match(i,new Set()))
 const used=new Set(hits.values()),miss=refs.filter((r,i)=>!hits.has(i)),extra=notes.filter((n,i)=>!used.has(i));
 let result={name:x.name,key:x.key,wavSHA256:hash(buf),annotationsSHA256:hash(JSON.stringify(x.refs)),n:refs.length,found:notes.length,match:hits.size,miss:miss.length,extra:extra.length};
 if(process.env.DETAIL)fs.writeFileSync('work/dsp/'+process.env.DETAIL+'-'+songs.indexOf(x)+'.json',JSON.stringify({notes,refs,miss,extra}));
 return result
}
const scores=songs.map(test),total={n:0,match:0,extra:0,miss:0,found:0};
for(let row of scores)for(let k of Object.keys(total))total[k]+=row[k];
total.precision=total.match/total.found;total.recall=total.match/total.n;total.f1=2*total.match/(total.n+total.found);
console.log(JSON.stringify({detectorSHA256:hash(fs.readFileSync(process.argv[3]||'src/ear.js')),scores,total},null,2))

