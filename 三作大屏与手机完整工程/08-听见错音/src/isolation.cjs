// Solo-note generalization check. Samples are read from their original FLAC streams.
const fs=require('fs'), {Ear}=require('./ear.js'), sp=require('child_process');
const index=JSON.parse(fs.readFileSync('work/keys.json')),b=fs.readFileSync('work/solo.pcm');
let offset=0,report=[];
for(const [m,size] of index){
 const data=new Float32Array(b.buffer,b.byteOffset+offset,size);offset+=4*size;
 const res=Ear.detect(data,44100),out=res.notes[0]?.m??null;
 report.push({m,out,num:res.notes.length,first:res.notes[0]?.t,correct:out===m});
}
console.log(JSON.stringify({fileCount:report.length,firstCorrect:report.filter(r=>r.correct).length,multiple:report.filter(r=>r.num>1).length,wrong:report.filter(r=>!r.correct),report},null,2));
