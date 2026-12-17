'use strict';
const silk=[0x436674,0x9e4233,0xd7ad6d,0x78857a,0xc87743,0x863226,0x426877,0x665660,0xe4c998,0x517973,0xc65b38,0xb6926f];
const phaseHair=t=>t%3===1;
const cast=[],birds=[],motors=[];
const spots=[],groundOval=new T.PlaneGeometry(.217,.354);
const groundShade=shader(`varying vec2 p;
void main(){
 p=uv-.5;
 gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
}`,`varying vec2 p;
void main(){
 float a=1.-smoothstep(.061,.255,dot(p,p));
 gl_FragColor=vec4(.134,.062,.031,a*.535);
}`,{depthWrite:false,transparent:true,polygonOffset:true,polygonOffsetFactor:-1.3,polygonOffsetUnits:-1});
function person(parent,x,y,z,angle,job='guest',walk=null,fine=true){
 let obj=group(parent);obj.position.set(x,y,z);obj.rotation.y=angle;
 const sailor=job==='oar'||job==='rope',hat=sailor||job==='porter'||rand()<.19,lady=!sailor&&job!=='porter'&&rand()<.37;
 let tunic=sailor?choice([0x2c6172,0x8a6346,0x5a7068]):choice(silk),skirt=lady?choice(silk):tint(tunic,.814),skin=choice([0xd99866,0xebb682,0xeabc89]),hair=0x271e1c;
 let scale=r(.915,1.046);let id=cast.length,kind=identity(id,job,lady),dress=isWoman(kind);
 const tailored={
  147:[0xbb4428,0x315c57,1.016],139:[0x296979,0x9a4534,1.021],109:[0xe0a34e,0x694450,.984],138:[0xb23726,0x325c72,.996],
  110:[0x778573,0x485360,1.046],137:[0xf0c384,0x786039,1.007],92:[0x997866,0x43796c,1.002],
  105:[0x80523a,0x422b28,1.038],132:[0x31676d,0xd69c54,.975],131:[0x445968,0x79513b,1.009],
  0:[0x385b65,0x423b33,1.043],1:[0xb78551,0x775031,1.01],2:[0x6f4837,0x523e37,1.016],3:[0x416c69,0x373d3b,1.03]
 };
 if(tailored[id])[tunic,skirt,scale]=tailored[id];
 obj.scale.setScalar(scale);
 let upper=group(obj);upper.position.y=.894;
 const robe=shape(upper,()=>{
  if(!hat&&!lady&&job!=='merchant')rand();
  if(job==='porter'){
   // 竹扁担稍稍弯曲，落在肩垫中线上。
   for(let k=0;k<14;k++){
    let a=(k-7)*.153,b=a+.153;
    rod([0,-.037*a*a,a],[0,-.037*b*b,b],.024,0xc89653,9,.024,1,false);
   }
   for(let j of [-1,1])for(let i=0;i<3;i++){
    let z=j*(.992+i*.019);
    rod([0,-.036,z],[0,-.036,z+j*.014],.031,0x703121,9,.03)
   }
   box(0,-.018,-.013,.082,.039,.156,0x864530,4)
  }
 });
 
 let coat=piece(upper,sailor||job==='porter'?'coat2':dress?'coat1':'coat0',id,tunic,skirt)
 let hem=piece(obj,sailor?'hem2':dress?'hem1':'hem0',id,tunic,skirt)
 let arms=[],legs=[];
 for(let side of [-1,1]){
  const special=id===147||id===139||id===138||!sailor&&job==='guest'&&(id%5===0||isWoman(kind)&&id%3===0);
  const prop=side===(id===139?-1:1)&&special;
  const action=sailor||job==='porter'&&side===1;
  let arm=piece(upper,action?'arm3':prop?'arm2':job==='look'?'arm1':'arm0',id,tunic,skirt);arm.scale.x=side;
  arm.position.set(.175*side,.33,.0);arm.rotation.x=job==='porter'?-.928:0;
  const leg=group(obj);
  const shoe=shape(leg,()=>{
   oval(0,.064,.038,.077,.055,.147,0x2c2222,13,6);
   oval(0,.023,.038,.078,.023,.148,0x715749,13,5);
   oval(0,.084,.131,.067,.049,.067,dress?0x633328:0x3b302b,11,5);
   cyl(0,.069,-.026,.055,.071,dress?0xc89870:0x8e7b61,10,.054)
  });
  const shin=shape(obj,()=>{
   cyl(0,0,0,.054,1,0x463934,13,.074);cyl(0,0,0,.056,.34,0xb5a47b,13,.063);
   for(let h of [.047,.236])cyl(0,h,0,.064,.028,0x68564b,8)
  });
  leg.userData.shin=shin;
  leg.userData.thigh=shape(obj,()=>{
    cyl(0,0,0,.068,1,0x473b36,11,.082);
    oval(0,.019,0,.065,.097,.066,0x483c37,9,5)
  });
  if(parent===traffic){
   let inkSpot=new T.Mesh(groundOval,groundShade);inkSpot.rotation.x=-PI*.5;
   inkSpot.renderOrder=6;
   leg.userData.spot=inkSpot;obj.add(inkSpot);spots.push(inkSpot)
  }
  arms.push(arm);legs.push(leg)
 }
 let c={id,obj,upper,legs,arms,job,walk,x,y,z,phase:r(0,TAU),scale,kind,coat,hem,robe,dist:0,angle};
 cast.push(c);newActor(c,hat);
 let prev=seed;seed=91839+id*5;accessories(c);garland(c);seed=prev;
 return obj
}
function crowd(){
 for(let i=0;i<2;i++){
  let d=i?1:-1;
  for(let j=0;j<8;j++)person(traffic,0,0,d*1.226,d*PI/2,j===(d===1?1:6)?'porter':'guest',{d,offset:4.75*j+i*1.42,v:1.013,bridge:true});
  for(let j=0;j<9;j++){
    let x=d*([.32,1.44,2.35,3.51,5.3,8.8,10.09,13.75,15.11][j]);
    let z=(j%3===2?-1:1)*3.08;
    person(traffic,x,arch(x),z,z>0?.05:3.1,'look')
  }
  for(let s of [-1,1]){
   for(let x of [7,12])person(traffic,d*x,arch(x*d),s*1.992,s<0?PI:0,'merchant');
   for(let j=0;j<14;j++){
    let z=(j+.48)*4.1-28.7+(s+d)*.66;
    person(traffic,d*(20.37+s*.88),bankY,z,s>0?0:PI,j===7?'porter':'guest',{d:s,v:1.029,offset:z+28.7,bridge:false},abs(z)<18)
   }
   for(let j=0;j<8;j++){
    let z=s*(6.35+j*4.1)+r(-.56,.58);
    person(traffic,d*(j%2===0?18.835:21.96),bankY,z,j%2===0?d*PI/2:-d*PI/2,'merchant',null,false)
   }
   for(let j=0;j<3;j++){
    let z=s*(7.25+3.71*j);
    person(traffic,d*12.75,pierY(z),z,-d*PI/2,'look')
   }
  }
 }
 for(let j=0;j<21;j++){
  let o=group(traffic),w=[];
  for(let s of [-1,1])w.push(shape(o,()=>{
   face([[0,0,.12],[.32*s,.16,.017],[.67*s,.07,-.089],[.29*s,.104,-.087]],0x3a3633)
  }));
  shape(o,()=>{face([[-.08,.01,-.27],[0,0,.183],[.08,.01,-.28]],0x343333)});
  birds.push([o,w,r(0,TAU),r(10,21)])
 }
}

// 小道具跟随手腕，使用相同的衣袖末端坐标，跟着人物呼吸和步伐起落。
function blossom(x,y,z,rad,hue){
 let ph=r(0,1.1);
 for(let layer=0;layer<2;layer++)for(let i=0;i<6-layer;i++){
  let a=i*TAU/(6-layer)+ph+.573*layer;
  let hue1=tint(hue,.937+cos(i*8.)*.085+.113*layer);
  function pt(u,t){
   let d=rad*(1.-.27*layer)*t*(1.+.047*cos(4*u+ph)-.125*u*u);
   let b=rad*(.04+sqrt(max(0,sin(t*t*PI*.975))))*.501*u*(1.-.22*layer);
   let curve=rad*(.034*t+.284*t*(1.72-t)+.211*layer*t+.107*u*u+.08*u*t+.049*cos(5*u+ph)*t*t);
   return [x+d*cos(a)-b*sin(a),y+d*sin(a)+b*cos(a),z+curve];
  }
  for(let j=0;j<5;j++)for(let k=0;k<4;k++){
   const u=j*.4-1.,t=k*.25;
   face([pt(u,t),pt(u+.4,t),pt(u+.4,t+.25),pt(u,t+.25)],tint(hue1,.65+.177*k),15,null,[.86,.87,1.,1.])
  }
 }
 for(let j=0;j<13;j++){
   const t=j*2.4,v=rad*.056*sqrt(j),w=rad*.053;
   oval(x+v*cos(t),y+v*sin(t),z+rad*(.25+.06*cos(t*5)),w,w,w,j%2?0xffc547:0xf5a639,5,3,15)
 }
}
function accessories(c){
 if(c.id===147)return;
 const side=c.id===139?0:1;
 let item=c.id===147?'flowers':c.id===139?'fan':c.id===138?'basket':c.id===109?'ribbon':c.job==='guest'&&c.id%5===0?'bag':c.job==='guest'&&isWoman(c.kind)&&c.id%3===0?'fan':null;
 if(!item)return;
 if(item==='ribbon'){
  c.ribbon=shape(c.pivot,()=>{
   for(let s of [-1,1]){
    let p=(t,b)=>[s*(.033+.055*sin(t*PI*.73)+.021*sin(t*7.))+.019*b*(1.-.211*t),.066-.445*t+.011*t*b,-.157-.026*sin(PI*t*1.86)-.082*t-.009*b*sin(t*6.)];
    for(let j=0;j<24;j++){
     let a=j/24,b=(j+1)/24;
     face([p(a,-1),p(a,1),p(b,1),p(b,-1)],0xc24c31,4);
     rod(p(a,1),p(b,1),.0019,gold,4,.0019,0,false)
    }
    let [x,y,z]=p(1,0);
    oval(x,y,z,.014,.019,.014,0xebc889);
    rod([x,y-.014,z],[x,y-.083,z+.014],.006,0xa8281a,7,.014)
   }
  });return
 }
 let obj=shape(c.upper,()=>{
   if(item==='flowers'){
    for(let i=0;i<11;i++){
     let a=i*2.4,x=.133*sin(a)*sqrt(i/11),y=.228+.089*cos(a),z=.046*sin(i*3.2);
     rod([-.012,-.098,0],[x,y,z],.004,0x587445,5);
     face([[0,.02,.015],[x+.053,.109,z],[x+.081,.143,z],[x,.131,z]],0x789151,0);
     frame(x,y,z,.485*sin(a),()=>blossom(0,0,0,.049+.008*cos(i*2.7),choice([0xe84135,0xd85a65,0xfed4cf,0xfba642])),.4*cos(a),-.327+.294*sin(a));
    }
    cyl(0,.044,0,.031,.03,0xd49542);
   }else if(item==='fan'){
    cyl(0,-.11,0,.012,.262,amber,8,.013);
    let N=40;function point(i){let a=TAU*i/N;return [.151*cos(a),.275+.156*sin(a),.0]}
    for(let j=0;j<N;j++){
      face([[0,.27,-.006],point(j),point(j+1)],0xeac897,16);
      rod(point(j),point(j+1),.004,0x863a24,5,.003,1,false)
    }
    for(let j of [0,1]){
      let u=.006*(j?1:-1);rod([-.12,.203,u],[.076,.322,u],.003,0x7c4635,5);
      rod([.022,.29,u],[.005,.367,u],.003,0x644732,5);
      for(let [x,y] of [[.054,.318],[.008,.354],[-.045,.251],[.004,.291]])blossom(x,y,u,.019,0xbd4a3a)
    }
    cyl(0,-.224,0,.009,.112,0xdb7846,6);oval(0,-.234,0,.018,.028,.018,0x328982)
   }else if(item==='bag'){
    oval(0,-.105,0,.107,.128,.095,0x865531,9,6,4);cyl(0,-.035,0,.072,.031,gold);
   }else{
    basket(0,-.378,0,.18,.184);
    for(let k=0;k<15;k++){
     let a=k*2.4;
     oval(.117*sin(a),-.176+.024*cos(k),.102*cos(a),.043,.044,.044,choice([0xf1a637,0xeab545,0xc9642c]),8,5)
    }
    function q(j){return [.174*cos(j*PI/18),-.182+.19*sin(j*PI/18),0]}
    for(let j=0;j<18;j++)rod(q(j),q(j+1),.012,0x7a4530,5,.012,1,false);
   }
 });
 c.handProp={side,item,obj}
}
function handGesture(c,t,k){
 if(c.ribbon)c.ribbon.rotation.set(.077+.092*sin(k),-.61*c.pivot.rotation.y-.087*cos(k-.61),.126*cos(3.21*t+.46));
 let prop=c.handProp;
 if(!prop)return;
 let {item,side,obj}=prop,arm=c.arms[side];
 let lift=.04*sin(t*3.413+c.phase);
 if(item==='flowers'){
  let show=windowAt(t,7.28,8.1,8.6,9.21);
  arm.rotation.set(.186-.249*show+lift,-.519+.107*show,.049,'YXZ');
  obj.rotation.set(-.081,-.46,-.038+.222*show);
 }else if(item==='fan'){
  let meet=windowAt(t,7.4,8.13,8.5,9.93);
  arm.rotation.set(-.017-.196*meet+lift,.434,.027,'YXZ');
  obj.rotation.set(.122+.319*sin(t*4.36+c.phase),.188+.265*sin(t*3.17),.141+.144*sin(t*3.13))
 }else if(item==='basket'){
  arm.rotation.set(.42+.108*sin(k),.084,.19,'YXZ');
  obj.rotation.set(-.093*sin(k+.63),-.26,.09)
 }else arm.rotation.set(.494+lift,0,.136,'YXZ');
 let point=V(0,-.326,.317).applyQuaternion(arm.quaternion).add(arm.position);
 obj.position.copy(point)
}
const axisLeg=V(0,1,0);
// 以半步为单位求两次落脚位置。支撑阶段锁住足底，摆动阶段再过渡到下一落点。
function lane(c,t,q){
 const {id,phase,walk}=c,{d,bridge}=walk;
 let s=sin(t*.891+phase)*.074+.111*cos(phase*5.3);
 if(c.job==='porter')s=-d*.117+.022*cos(t+phase);
 if(id===139||id===138)s+=.067;
 if(bridge)s-=d*.073*max(1.-S(0.,2.22,abs(abs(q)-7)),1.-S(0.,2.54,abs(abs(q)-12)));
 if(id===109)s+=.19*windowAt(t,7.26,7.97,8.54,9.44);
 return s
}
function gaitOffset(c,t){
 const weight=(c.id===109||c.id===138||c.id===139)?.054:.123;
 return weight*sin(t*1.029+c.phase)-(c.job==='porter'?.299*sin(t*.7+c.phase):0)
}
function contact(c,delta){
 const {v,d,offset}=c.walk;
 let dist=c.distWalk+delta;
 let time=(dist-offset)/v;
 for(let j=0;j<4;j++)time=(dist-offset-gaitOffset(c,time))/v;
 return lane(c,time,c.coord+d*delta)
}
function foot(c,i,u,stride){
 let leg=c.legs[i],step=(u+i*.5)%1,side=i?1:-1;
 let z=stride?stride*(.286-step+S(.572,1,step)):side*(c.job==='oar'||c.job==='rope'?.154:.039)*(.59+sin(c.phase));
 let toes=step>.57?sin((step-.57)/.43*PI):0;
 let lift=.087*pow(max(0,toes),1.37);
 let x=(.084+(c.job==='oar'||c.job==='rope'?.074:.002))*side, slope=0,roll=0,y=0;
 if(stride){
  let moving=c.walk,d=moving.d;
  let off=(.286-step)*stride*c.scale,full=stride*c.scale;
  let difference=lerp(contact(c,off),contact(c,off+full),S(.572,1.,step))-c.sway;
  let dx=x+((moving.bridge?-1:1)*d*difference/c.scale);
  let da=c.obj.rotation.y-c.angle;
  x=dx*cos(da)-z*sin(da);
  z=z*cos(da)+dx*sin(da);
 }
 if(c.walk?.bridge||!c.walk&&abs(c.x)<17.6&&abs(c.z)<4.1&&c.obj.parent===traffic){
  let d=sin(c.obj.rotation.y);
  y=(arch(c.obj.position.x+(z*d+x*cos(c.obj.rotation.y))*c.scale)-c.obj.position.y)/c.scale;
  const X=c.obj.position.x+(z*d+x*cos(c.obj.rotation.y))*c.scale;
  let incl=abs(X)<span?tilt(X):0;
  slope=incl*d;roll=incl*cos(c.obj.rotation.y);
 }
 if(c.obj.parent===junk){
  let p=c.obj.position.z+(z*cos(c.angle)-x*sin(c.angle))*c.scale;
  let rise=4*.68*Math.pow(p/7.845,3)/7.845;
  let alt=1.039+.68*Math.pow(p/7.845,4);
  y=(alt-c.obj.position.y)/c.scale;
  slope=rise*cos(c.angle);roll=-rise*sin(c.angle);
 }
 lift+=.021*toes*abs(slope);
 let lean=(.34-.513*S(.66,.94,step))*toes;
 leg.position.set(x,y+lift+.002,z);
 leg.rotation.set(-slope+lean,side*.079,roll,'ZXY');
 let o=leg.userData.spot;
 if(o){
   o.position.set(x,y+.008,z+.016);
   o.rotation.set(-PI*.5-slope,0,roll,'ZXY');
   o.scale.setScalar(1.14-.32*toes)
 }
 let m=leg.userData.shin;
 m.position.set(x,y+lift+.084,z-.023+lean*.061);
 // 膝在髋与踝之间前送，起步屈膝，着地前伸展。
 let hip=V(side*.097,.784+.012*cos(u*TAU*2),.011);
 let knee=m.position.clone().lerp(hip,.502);
 knee.x+=side*.012;
 knee.z+=.036+.078*toes+.016*abs(slope);
 let bone=knee.clone().sub(m.position);
 m.scale.y=bone.length();m.quaternion.setFromUnitVectors(axisLeg,bone.normalize());
 let thigh=leg.userData.thigh;thigh.position.copy(knee);
 bone=hip.sub(knee);thigh.scale.y=bone.length();thigh.quaternion.setFromUnitVectors(axisLeg,bone.normalize())
}
function living(t){
 for(let c of cast){
  let {obj,upper,arms,legs,phase,walk,job,scale,id}=c,k=t*1.639+phase;
  let bias=0,activity=0;
  if(walk){
   let {d,offset,v,bridge}=walk;
   let len=bridge?38:57.4;
   let dist=c.distWalk=offset+t*v+gaitOffset(c,t);
   let q=c.coord=d*(dist%len-len/2);
   let weave=c.sway=lane(c,t,q);
   // 自由步行时迎面行人先侧让，避开视点。游览和录制仍按同一条路走。
   if(!capture&&mode==='walk'){
    let along=bridge?cam.position.x:cam.position.z;
    let across=bridge?cam.position.z:cam.position.x;
    let e=(bridge?c.z:c.x)+weave-across;
    let bias=bridge?d:-d;
    let live=(1-S(.47,1.97,abs(q-along)))*(1-S(.105,.733,abs(e)));
    if(abs(cam.position.y-(bridge?arch(q):bankY)-1.6)<1.45)
     weave+=live*((abs(e)>.145?Math.sign(e):bias)*.656-e);
   }
   let sidestep=.028*sin(t*.85+phase);
   obj.rotation.y=c.angle+sidestep;
   if(bridge){
    obj.position.set(q,arch(q),c.z+weave);
    bias=d*tilt(q);
   }else{
    obj.position.set(c.x+weave,bankY,q)
   }
   let step=(.986+.07*cos(phase))*scale;
   let u=(phase/TAU+dist/step)%1;
   k=u*TAU;
   for(let i=0;i<2;i++){
    let s=i?1:-1;
    foot(c,i,u,step/scale);
    if(job!=='porter'){
     arms[i].rotation.set(.616-s*.316*cos(k-.219)+.057*sin(phase),-.097*s,.038*s+.021*sin(k),'YXZ')
    }else arms[i].rotation.set(-.72+.019*sin(k*2),.08*s,.314*s,'YXZ')
   }
   let dip=cos(k*2-.54)*.016;
   upper.position.set(-.027*sin(k-.074),.9-dip,.003*cos(k));
   upper.rotation.set(.035+.134*bias,-.113*cos(k-.36),.024*sin(k+.32),'YXZ');
   if(job==='porter'){upper.rotation.y*=.38;shoulderLoad(c,k,bias)}
   c.hem.position.set(-.021*sin(k),.003-dip,.006);
   c.hem.rotation.y=.073*cos(k+.17);activity=1;
  }else{
    foot(c,0,0,0);foot(c,1,0,0);
    upper.position.y=.894+.007*sin(k*1.63);
    if(job==='rope'||job==='oar'){
     let y=sin(t*2.64+phase);
     upper.rotation.x=.216+.218*y;
     for(let a of arms)a.rotation.x=-.45+.41*y
    }else{
     let watch=job==='look';
     upper.rotation.y=.154*sin(k*.56);
     upper.rotation.z=-.027*sin(k*.42);
     upper.position.x=.026*cos(k*.48);
     upper.rotation.x=(watch?.241:.027)+.039*sin(k*1.07);
     arms[0].rotation.x=(watch?-.18:.259)-.139*sin(k*.89);
     arms[1].rotation.x=(watch?-.15:.236)-.184*sin(k*1.13);
     let calls=windowAt(t,13.07+.63*sin(id),16.73+.19*sin(phase),20.67,24.94+sin(phase));
     if(watch&&abs(c.z)<4.1){
      let boatZ=travel(t),yaw=atan2(-c.x,boatZ-c.z);
      let track=atan2(sin(yaw-c.angle),cos(yaw-c.angle))*.38;
      upper.rotation.y+=max(-.694,min(.694,track))*calls;
      upper.rotation.x+=.161*calls;
      arms[0].rotation.x-=.255*calls;
      arms[1].rotation.x-=((id%4)===1?1.063+.255*cos(5.6*t+.41*phase):.368)*calls;
      arms[1].rotation.z=.062+.166*calls
     }
     if(!watch&&id!==147){
      let offer=pow(max(0.,sin(.736*t+.551*phase)),4);
      arms[0].rotation.set(.553-.785*offer+.057*sin(k),.23,-.014-.112*offer);
      arms[1].rotation.set(.498-.381*offer+.125*sin(k+.383),-.212,.064);
      upper.rotation.y-=.184*offer;
      upper.rotation.x+=.116*offer;
     }
     if(id===147){
      upper.rotation.set(.033+.018*sin(k),-.578-.124*windowAt(t,7.49,8.1,8.64,9.35),.01);
      let offer=windowAt(t,7.29,7.956,8.643,9.657);
      arms[0].rotation.set(.513-.625*offer+.036*cos(k),.415+.265*offer,-.03,'YXZ')
     }
    }
  }
  attend(c,t);handGesture(c,t,k);
  poseRow(id,1,legs[0].position.z,legs[1].position.z,bias,activity);
  let flex=walk?.065-.122*cos(k-.527):.032+.073*sin(k);
  let hold=c.handProp?.side;
  if(id===147){let gift=.66*windowAt(t,8.038,8.811,9.09,9.74);poseRow(id,2,(.112+.84*windowAt(t,7.15,7.99,9.12,10.02))*(1.-gift),gift,0,1)}
  else poseRow(id,2,hold===0?0:flex,hold===1?0:-.92*flex,0,1)
 }
 gestures.needsUpdate=true;
 for(let [o,w,t0,h] of birds){
  let a=t0+t*.112;
  o.position.set(23*cos(a),h+1.44*sin(a*2),30*sin(a)-14);
  o.rotation.y=-a;w[0].rotation.z=-.42*sin(t*5.2+t0);w[1].rotation.z=-w[0].rotation.z
 }
 for(let m of motors)m(t)
}


// 由肩、肘、掌心和握点解算两段动作。所有坐标以人物胸廓为基准，长度采用米。
// 掌心跟随实物，肘尖外撇且始终落在肩与掌的下侧。
const handAt=V(0,-.217,.43),elbowAt=V(.07,-.228,.088),forearm=handAt.clone().sub(elbowAt);
const hingeY=V(0,1,0);
function basis(a,b){
 let f=a.clone().normalize(),n=f.clone().cross(b).normalize(),t=n.clone().cross(f);
 return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(f,t,n))
}
function reach(c,side,grip,pole=null){
 const arm=c.arms[side],s=side?1:-1;
 let P=grip.clone().sub(arm.position),L=max(.001,P.length());
 c.reach??=[0,0];c.reach[side]=L;
 let to=P.clone().multiplyScalar(1/L);
 let hint=V(s*.64,-1.,-.56);
 let down=hint.clone().addScaledVector(to,-to.dot(hint)).normalize();
 let A=elbowAt.length(),B=forearm.length(),D=max(B-A+.023,min(A+B-.011,L));
 let u=(D*D+A*A-B*B)/(2*D),h=sqrt(max(.001,A*A-u*u));
 let joint=down.multiplyScalar(h).addScaledVector(to,u);
 let rest=elbowAt.clone();rest.x*=s;
 let localWrist=forearm.clone();localWrist.x*=s;
 let fb=P.clone().sub(joint);
 let qa=basis(joint,fb).multiply(basis(rest,localWrist).invert());
 let up=armLocalY(fb,joint,pole);
 let qb=basis(fb,up).multiply(basis(localWrist,hingeY).invert());
 arm.quaternion.copy(qa);
 let offset=P.clone().sub(joint).addScaledVector(localWrist.clone().applyQuaternion(qb),-1).applyQuaternion(qa.clone().invert());
 let q=qa.invert().multiply(qb).normalize();
 if(q.w<0)q.set(-q.x,-q.y,-q.z,-q.w);
 poseRow(c.id,4+side,q.x,q.y*s,q.z*s,q.w);
 poseRow(c.id,6+side,offset.x*s,offset.y,offset.z,1);
}
function armLocalY(d,e,pole){
 let aim=e.clone().negate();
 if(!pole)return aim;
 let norm=d.clone().normalize(),a=pole.clone().normalize(),pm=a.clone().addScaledVector(norm,-a.dot(norm));
 if(pm.lengthSq()<.014)return aim;
 if(pm.dot(aim)<0)pm.negate();
 return aim.normalize().lerp(pm.normalize(),.931)
}
function unbody(c,p){
 return p.clone().sub(c.obj.position).applyQuaternion(c.obj.quaternion.clone().invert()).multiplyScalar(1/c.scale).sub(c.upper.position).applyQuaternion(c.upper.quaternion.clone().invert())
}
function gripRod(c,point,other,side){
 const dst=unbody(c,point),d=unbody(c,other).sub(dst);
 reach(c,side,dst,d)
}
function shoulderLoad(c,k,bias){
 // 扁担压在右肩，篮筐前后错开，手掌在担前后把稳。
 let arm=c.robe,dip=.043*cos(k*2+.28),s=.065*sin(k+.24);
 arm.rotation.set(dip-.758*bias-c.upper.rotation.x,.219+.044*cos(k),.024*cos(k+.63),'YXZ');
 arm.position.set(.186,.423+.006*sin(2*k),.009);
 let pin=z=>V(0,-.037*pow(z,2),z).applyQuaternion(arm.quaternion).add(arm.position);
 let p0=pin(.42),p1=pin(.24);
 reach(c,1,p0,p0.clone().sub(p1));
 for(let [i,g] of c.baskets.entries()){
   g.position.copy(pin(i?1.017:-1.017));
   g.rotation.set(-c.upper.rotation.x-s,arm.rotation.y,-c.upper.rotation.z+.036*sin(k+.71))
 }
 c.arms[0].rotation.set(.571+.249*cos(k+.23),.01,-.144-.045*sin(k),'YXZ')
}
function garland(c){
 // 首饰、帛带和袖端对齐的细节。手中果篮与茶筐用竹编提梁。
 if(c.job==='porter'){
  c.baskets=[];
  for(let i=0;i<2;i++){
   let g=shape(c.upper,()=>{
    for(let s of [-1,1])for(let a of [-1,1]){
     rod([0,0,0],[.188*s,-.611,.157*a],.008,pine,5);
    }
    basket(0,-.899,0,.241,.316);
    for(let j=0;j<14;j++){
     let a=j*2.4,h=.167*sqrt(j/14);
     oval(h*cos(a),-.551+.042*cos(a*3.),h*sin(a),.054,.05,.056,i===0?0xe2a74a:0xcf623a,8,4)
    }
    for(let j=0;j<3;j++)cyl(0,-.761+j*.034,0,.225+j*.003,.009,0x8b5930,17)
   });
   c.baskets.push(g)
  }
 }
}
