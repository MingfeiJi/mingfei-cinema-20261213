const {Ear}=require('./ear.js'),fs=require('fs'),sp=require('child_process');
global.window={};
require('./reference.js');
function read(file){
 let a=sp.execFileSync('ffmpeg',['-nostdin','-loglevel','error','-threads','1','-i',file,'-f','f32le','-ac','1','-ar','44100','-'],{maxBuffer:3e7});
 return new Float32Array(a.buffer,a.byteOffset,a.byteLength/4);
}
for(let file of process.argv.slice(2)){
 const pcm=read(file);
 console.time(file);
 const {notes}=Ear.detect(pcm,44100);console.timeEnd(file);
 const truth=JSON.parse(fs.readFileSync('src/truth.json'));
 console.log(Ear.grade(notes,window.SCORE,truth));
 if(process.env.LOG)console.table(notes.map(n=>({t:n.t.toFixed(3),m:n.m,hz:n.hz.toFixed(1),dt:Math.round(1e3*(n.t-truth.reduce((a,b)=>Math.abs(n.t-a.t)<Math.abs(n.t-b.t)?a:b).t)),expect:truth.find(t=>Math.abs(n.t-t.t)<.10)?.m||'-',atk:n.attack.toFixed(2),amp:n.amp.toFixed(2),clr:n.clarity.toFixed(2)})))
}
