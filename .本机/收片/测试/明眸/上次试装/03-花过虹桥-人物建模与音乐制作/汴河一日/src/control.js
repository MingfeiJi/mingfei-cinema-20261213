'use strict';
// 游览、船上和栈道都使用同一世界坐标。
const $=id=>document.getElementById(id),view=$('view'),seek=$('seek');
let yaw=0,pitch=0,zoom=60,px=20.31,pz=12.27,py=0,onPier=false,turn=0,paused=false,walking=false;
const held={},sinCam=new T.Euler(0,0,0,'YXZ');
const clamp=(x,a,b)=>min(b,max(a,x));
let toastTimer,showsound=false,enabled=false;
const music=(capture?[]:tracks).map(f=>{let a=new Audio(f);a.loop=true;a.volume=.61;return a});
function toast(txt){$('toast').textContent=txt;$('toast').style.opacity=1;clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').style.opacity=0,2180)}
function syncSound(){
 music.forEach(a=>{
 if(enabled&&!paused){if(Number.isFinite(a.duration))a.currentTime=time;a.play().catch(()=>{});}
 else a.pause()
 });
 $('soundpath').setAttribute('d',enabled?'M16 9q3 3 0 6m3-9q6 6 0 12':'m16 10 5 5m0-5-5 5');
 $('sound').setAttribute('aria-label',enabled?'关闭声音':'开启声音')
}
function soundSwitch(){enabled=!enabled;syncSound();toast(enabled?'已开启市声与水声':'声音已关')}
function setPaused(v){paused=v;
 $('pausepath').setAttribute('d',v?'M8 5l11 7-11 7z':'M8 5v14m8-14v14');$('pause').setAttribute('aria-label',v?'继续':'暂停');syncSound()}
function panel(v){$('panel').hidden=!v;$('guide').setAttribute('aria-expanded',v)}
function clean(){document.body.classList.toggle('clean');panel(false)}
function setMode(next){
 mode=next;turn=0;
 $('flower').textContent=mode==='portrait'?'看街景':mode==='street'?'看花娘':'花摊';
 $('flower').setAttribute('aria-pressed',mode==='portrait'?'true':'false');
 document.body.classList.toggle('walking',mode==='walk');
 for(let k of ['walk','ride','tour'])$(k).classList.toggle('active',mode===k);
 panel(false)
}
function tour(t=0){setMode('tour');time=t;setPaused(false)}
function visit(id){
 if(id===5||id===6){
  setMode(id===5?'portrait':'street');time=8.54;faceAngle=.541;faceLift=.071;faceZoom=31;
  setPaused(true);
  toast(id===5?'拖动看侧脸　滚轮变焦　6 看街景':'5 回到花娘近景　空格继续游览');return
 }
 if(mode==='street'||mode==='portrait')setPaused(false);
 if(id===3){setMode('ride');yaw=0;pitch=.012;zoom=76;time=15.24;setPaused(false);toast('随船前行　拖动环顾');return}
 setMode('walk');onPier=id===4;zoom=65;pitch=-.022;
 if(id===1){px=17.762;pz=1.34;yaw=-1.353;pitch=.248}
 if(id===2){px=2.472;pz=3.22;yaw=-PI+.201;pitch=-.34;time=16.68;setPaused(false)}
 if(id===4){px=13.124;pz=6.11;yaw=.739;pitch=.188;time=19.13;setPaused(false)}
 if(!id){px=20.36;pz=17.36;yaw=0;toast('向前到桥头，向左可下栈道')}
}
function observe(){
 if(mode==='tour'||mode==='street'||mode==='portrait'){
  sinCam.setFromQuaternion(cam.quaternion);yaw=sinCam.y;pitch=sinCam.x;zoom=cam.fov;
  setMode('look')
 }
}
function reverse(){observe();turn=PI}
function nearest(){
 if(mode==='walk')return;
 let {x,z}=cam.position;let xs=x>0?1:-1;
 observe();setMode('walk');zoom=65;pitch=clamp(pitch,-.31,.23);
 onPier=false;
 if(abs(z)<4.2&&abs(x)<17.65&&cam.position.y>arch(x)){px=x;pz=clamp(z,-1.33,1.33)}
 else if(abs(x)<16.69&&abs(z)<20){px=xs*13.42;pz=z;onPier=true}
 else{px=xs*20.35;pz=clamp(z,-39,39)}
}
function allowed(x,z){
 for(let c of cast){
  if(!c.walk&&c.obj.parent===traffic&&onPier===(abs(c.x)<16&&abs(c.z)>5)&&
     (c.x-x)**2+(c.z-z)**2<.149)return false
 }
 let a=abs(x),b=abs(z);
 if(onPier){
  if(b>20.85||a<12.57)return false;
  if(a>=14.02&&b<12.68)return false;
  if(a>17.32&&b>=12.68){onPier=false;return true}
  return a<=17.43
 }
 if(a<12.57&&b>3.25)return false;
 if(a<17.58){
  if(b>12.68&&b<20.84&&a>15.71){onPier=true;return true}
  if(b>3.28)return false;
  if(b>1.955&&((a>5.23&&a<8.75)||(a>10.31&&a<13.79)))return false
  return true
 }
 if(a>23.834||b>45.61)return false;
 if(a<18.98&&b>4.06&&!(b>12.65&&b<20.86))return false;
 for(let j=0;j<8;j++)if(abs(b-6.35-j*4.1)<1.533&&(j%2?a>21.698:a<19.05))return false;
 if(abs(b-13)<.77&&a>22.22)return false;
 return true
}
let strides=0;
function move(dt){
 let x=+!!(held.d||held.arrowright)-!!(held.a||held.arrowleft),z=+!!(held.w||held.arrowup)-!!(held.s||held.arrowdown);
 walking=x!==0||z!==0;
 if(!walking)return;nearest();
 let d=dt*(held.shift?6.18:3.132)/Math.hypot(x,z);
 let X=px+d*(x*cos(yaw)-z*sin(yaw)),Z=pz-d*(x*sin(yaw)+z*cos(yaw));
 if(allowed(X,pz))px=X;if(allowed(px,Z))pz=Z;strides+=d
}
function control(dt){
 move(dt);
 if(turn>0){let inc=min(turn,dt*6.15);turn-=inc;yaw+=inc}
 if(mode==='walk'){
  let level=onPier?lerp(pierY(pz),bankY,S(14.36,17.39,abs(px))):arch(px);
  py=level+1.608+(walking?.031*sin(strides*4.631):.007*sin(time*2));
  cam.position.set(px,py,pz)
 }
 if(mode==='ride')cam.position.set(1.254,2.746+.054*sin(time*2.46),travel(time)+1.364);
 if(mode!=='tour'){
  cam.rotation.set(pitch,yaw,0,'YXZ');cam.fov=zoom;cam.updateProjectionMatrix()
 }
}
let pointer=null;
view.addEventListener('pointerdown',e=>{panel(false);pointer=[e.pointerId,e.clientX,e.clientY];view.setPointerCapture(e.pointerId)});
view.addEventListener('pointermove',e=>{
 if(!pointer||e.pointerId!==pointer[0])return;
 let dx=e.clientX-pointer[1],dy=e.clientY-pointer[2];
 if(!dx&&!dy)return;
 if(mode==='portrait'){
  faceAngle=clamp(faceAngle-dx*.006,-.638,1.694);
  faceLift=clamp(faceLift+dy*.002,-.218,.419);
  pointer=[pointer[0],e.clientX,e.clientY];return;
 }
 observe();turn=0;yaw-=dx*zoom*.000095;pitch=clamp(pitch-dy*zoom*.000095,-1.36,1.38);
 pointer=[pointer[0],e.clientX,e.clientY]
});
view.onlostpointercapture=()=>pointer=null;
view.onwheel=e=>{e.preventDefault();if(mode==='portrait'){
  faceZoom=clamp(faceZoom+e.deltaY*.036,15.,48.);return;
 }observe();zoom=clamp(zoom+e.deltaY*.041,28,85)};
$('flower').onclick=()=>visit(mode==='portrait'?6:5);
$('sound').onclick=soundSwitch;$('pause').onclick=()=>setPaused(!paused);
$('tour').onclick=()=>tour();$('walk').onclick=()=>visit(0);$('ride').onclick=()=>visit(3);$('turn').onclick=reverse;
$('guide').onclick=()=>panel($('panel').hidden);$('close').onclick=()=>panel(false);
$('hide').onclick=$('restore').onclick=clean;
for(let b of document.querySelectorAll('[data-place]'))b.onclick=()=>visit(+b.dataset.place);
for(let b of document.querySelectorAll('[data-key]')){
 b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);held[b.dataset.key]=true};
 b.onlostpointercapture=()=>held[b.dataset.key]=false
}
seek.oninput=()=>{setMode('tour');time=+seek.value};seek.onchange=syncSound;
window.addEventListener('keydown',e=>{
 if(e.metaKey||e.altKey||e.ctrlKey)return;
 let k=e.key.toLowerCase();if(k.startsWith('arrow')||k===' ')e.preventDefault();
 if(e.repeat)return;held[k]=true;
 if(k===' ')setPaused(!paused);if(k==='h')clean();if(k==='v')soundSwitch();if(k==='r')reverse();if(k==='b')visit(3);if(k==='t')tour();if(k==='m')panel($('panel').hidden);
 if(k==='escape'){panel(false);document.body.classList.remove('clean')}
 if(['1','2','3','4','5','6'].includes(k))visit(+k)
});
window.addEventListener('keyup',e=>held[e.key.toLowerCase()]=false);
window.addEventListener('blur',()=>{for(let k of Object.keys(held))held[k]=false});
window.addEventListener('resize',resize);
function status(){
 const {x,y,z}=cam.position;
 seek.value=time;seek.style.setProperty('--p',100*time/duration+'%');
 $('caption').textContent=mode==='portrait'?'花娘 · 赠花':mode==='street'?'花摊 · 原机位':mode==='walk'?onPier?'桥下栈道':abs(x)<17.55?'虹桥':'沿河街市':mode==='look'?'驻足环顾':
 mode==='ride'||time>=16.4&&time<33.7?time<15.5?'抵近虹桥':time<20.48?'落桅':time<28.65?'过桥':time<33.03?'起桅':'驶离虹桥':
 time<7.4?'长卷初展':time<11.7?'十千脚店':time<16.4?'桥市':'回望汴河';
 if(!$('panel').hidden){
  $('boatmark').setAttribute('transform','translate('+clamp(163+3.92*travel(time),16,310)+' 67)');
  $('here').setAttribute('transform','translate('+clamp(163+3.92*z,8,318)+' '+clamp(67+1.758*x,8,121)+') rotate('+(sinCam.setFromQuaternion(cam.quaternion).y*180/PI-90)+')')
 }
 if(enabled&&!paused){
  let under=abs(z)<4&&y<6&&abs(x)<16;
  music[1].volume=clamp(1.12-abs(x)*.032-y*.017,.26,1);
  music[2].volume=under?.175:clamp(1.-abs(z)*.015-max(0,y-8)*.021,.08,1.);
  music[0].volume=.749;
  for(let a of music)if(a.readyState>=3&&!a.seeking&&abs(a.currentTime-time)>.78)a.currentTime=time
 }
}
let prev=0,frameNo=0;
function animate(now){
 let dt=prev?min(.083,(now-prev)*.001):0;prev=now;
 if(!paused)time+=dt;
 if((mode==='portrait'||mode==='street')&&time>=11.7)setMode('tour');
 if(time>=duration){
  if(mode==='ride'){time=0;setMode('tour')}else time%=duration;
  if(enabled)syncSound()
 }
 control(dt);renderScene(time);if(frameNo++%3===0)status();
 if(frameNo===2)$('load').style.opacity=0;
 requestAnimationFrame(animate)
}
if(capture){$('load').style.display='none';document.body.classList.add('clean')}
else requestAnimationFrame(animate);

