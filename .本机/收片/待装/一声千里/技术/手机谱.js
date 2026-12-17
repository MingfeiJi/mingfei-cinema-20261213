// 联映的琴声来自标准长版。重新按 24 帧的曝光中心演奏，谱线位置是随后星河的起点。
const wrongByEar=Ear.differences(tracks.take.notes,SCORE)
if(wrongByEar.length!==3) throw Error('未找到三处错音')
const vars=window.rowNotes
const focus=wrongByEar[0].j
const pFocus=wrongByEar.map(e=>e.j)
const shots=vars.map((item,i)=>{
 const bank=item.kind==='original'?'original':'take'
 const idx=i<3?pFocus[i]:focus-2+(i-3)%5
 const n=tracks[bank].notes[idx]
 if(n.m!==item.m)throw Error('音序不一致 '+i+'/'+idx+' '+n.m+' '+item.m)
 return {idx,bank,at:item.at,n}
})
function cueAt(t){
 let id=0
 while(id+1<shots.length&&shots[id+1].at<=t)id++
 const {bank,n,at,idx}=shots[id]
 const track=tracks[bank],age=t-at
 const power=age<0?0:noteEnergy({track,t:n.t+age,playing:true},n)*(1-smooth(age,.332,.562))
 const wrong=id<3||(id>=8&&idx===focus)
 return {id,t:12+t,bank,age,n,idx,cut:{bank: t<5.8666?'original':'take',name:'recital'},at:n.t+age,partials:stringAt(n,Math.max(age,0)).p,power:power*(1-smooth(t,8.04,8.238)),wrong}
}
function sampler(q,t){
 const y=697,g=42
 const pts=[329,570,805]
 const n=shots.slice(0,3).map((e,i)=>{
  const age=t-e.at
  return {...e.n,x:pts[i],idx:e.idx,now:q.id===i&&q.power>.03,age:Math.max(0,age),err:age>=0,circle:smooth(age,-.01,.264),u:2,beam:null}
 })
 txt('听这三个音',CENTER,410,112,ink,song,800,'center',6)
 subtitle('山雨初歇',501,GOLD,49)
 if(q.id<3&&q.power>.01){
  let p=n[q.id]
  musicThread(p.x,y+g*.5*(degree(77)-degree(p.m))+7,q,true,1.12)
 }
 scoreLine(y,g,n,false)
 notesOnStaff(n,y,g)
 for(let i=0;i<3;i++){
   const a=smooth(t,shots[i].at,shots[i].at+.24)
   if(a>0){
    rollIn(a,19,()=>printPitch(n[i].m,pts[i],1015,78,DARKRED,'center'))
   }else{
    rosette(pts[i],995,5,'#a77442')
   }
 }
}
function titleTwo(q,t){
 txt('第一处',CENTER,377,99,ink,song,800,'center',9)
 if(t<5.86)rollIn(1-smooth(t,5.677,5.86),-9,()=>subtitle('先听原谱',443,GOLD,43))
 else rollIn(smooth(t,5.857,6.01),10,()=>subtitle('再听试奏',443,DARKRED,43))
}
function takeFrame(frame){
 let t=(frame+.5)/24
 let q=cueAt(t)
 c.drawImage(base,0,0);horizon(t+.46);
 if(t<3.28)sampler(q,t)
 else if(t<3.6){
  rollIn(1-smooth(t,3.28,3.49),-36,()=>sampler({...q,power:0},t))
  rollIn(smooth(t,3.44,3.60),26,()=>{titleTwo(q,t);comparison(q)})
 }else{titleTwo(q,t);comparison(q)}
 const savedPitch=program.original
 if(q.id<3)program.original=wrongByEar[q.id].expected.m
 keyboard(q,false)
 program.original=savedPitch
 return canvas.toDataURL('image/jpeg',.994).split(',')[1]
}
window.projectFrame=takeFrame
window.table=shots.map(e=>[e.at,e.n.m,e.idx,KEYBOARD.keyx(e.n.m)])
