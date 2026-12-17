'use strict';
let faceAngle=.541,faceLift=.071,faceZoom=31.;
const duration=39, capture=location.search.includes('capture'),wideStreet=location.search.includes('wide');
function renderScene(t,custom=null){
 living(t);
 U.irisFocus.value=0;
 if(custom||mode==='tour'||mode==='street'||mode==='portrait'){
   let z=travel(t),q,s;
   if(custom)s=custom;
   else if(mode==='portrait'){
    let o=cast[147].pivot.getWorldPosition(V(0,0,0));
    const dist=1.162, adj=cam.aspect<.86?1.206:1.;
    s=[o.x+dist*sin(faceAngle),o.y+faceLift,o.z+dist*cos(faceAngle),o.x,o.y-.057,o.z,faceZoom*adj];
    U.irisFocus.value=dist-.114;
   }
   else if(mode!=='street'&&!wideStreet&&t>=7.99&&t<9.68){
    q=(t-7.99)/1.69;
    const a=.368+.642*q, span=1.374-.224*q;
    const o=cast[147].pivot.getWorldPosition(V(0,0,0)),h=.066*(1.-q);
    s=[o.x+span*sin(a),o.y+.128-.076*q,o.z+span*cos(a),o.x-h*cos(a),o.y-.057-.017*q,o.z+h*sin(a),28.2+4.4*q];
    U.irisFocus.value=span-.132;
   }
   else if(t<7.4){
    q=t/7.4;
    s=[21.5-6.5*q,18.73-8.92*q,40-17.74*q, -3,5.46+.74*q+(capture?0:2.47-1.71*q),-2+1.71*q,46+3*q+(capture?0:1.3)]
   }else if(t<11.7){
    q=(t-7.4)/4.3;
    s=[20.37-.029*q,3.62+.021*sin(18*q),11.5-10.53*q,20.29-11.92*q*q*q*q,3.51+2.79*q*q,-4.4+1.714*q,61]
   }else if(t<16.4){
    q=(t-11.7)/4.7;
    let x=15.82-11.62*q,h=S(.49,1,q);
    s=[x,arch(x)+1.851+.021*sin(q*24)+3.113*h,.032, x-10+7*h,8.767-2.653*h,16.8*h,60-7*h]
   }else if(t<22.31){
    q=(t-16.4)/5.91;
    s=[-12.36+5.25*q,10.78-5.741*q,z+11.25,0,5.967-3.611*S(.13,.7,q),z-1.84-2.3*q,53]
   }else if(t<26.94){
    q=t-22.31;
    s=[1.184,2.644+.048*sin(2.46*t),z+1.416,-.413,7.173-4.781*S(1.19,4.54,q),z-8.48,70]
   }else if(t<33.7){
    q=(t-26.94)/6.76;
    s=[-7.31-4.06*q,4.76+3.48*q,z-13.31, 0,2.92+2.35*S(.35,.84,q),z+.75,53]
   }else{
    q=(t-33.7)/5.3;
    s=[-13-5.31*q,12.36+11.26*q,-45.81-19.41*q,2,3.791, -12+4*q,49]
   }
   let [x,y,Z,a,b,c,f]=s;
   cam.position.set(x,y,Z);cam.lookAt(a,b,c);cam.fov=f;cam.updateProjectionMatrix()
 }
 for(let c of cast){
  let {x,z,y}=c.obj.position;
  let dist3=c.pivot.getWorldPosition(V(0,0,0)).distanceTo(cam.position);
  c.dist=dist3;
  if(c.obj.parent!==traffic)continue;
  let dist=Math.hypot(cam.position.x-x,cam.position.z-z);
  c.obj.visible=mode!=='walk'||dist>.272||abs(cam.position.y-y)>2.47;
 }
 U.fade.value=capture?min(1,(duration-t)*1.62):1;
 paintWorld(t);
}
let mode='tour',time=0;
function resize(){let d=min(devicePixelRatio,1660/innerWidth,1040/innerHeight);adjust(round(innerWidth*d),round(innerHeight*d))}
function start(){
 waterfront();ferry();crowd();resize();
 window.renderAt=renderScene;
 window.addEventListener('hf-seek',e=>renderScene(e.detail.time));
 window.ready=true;
}
start();
