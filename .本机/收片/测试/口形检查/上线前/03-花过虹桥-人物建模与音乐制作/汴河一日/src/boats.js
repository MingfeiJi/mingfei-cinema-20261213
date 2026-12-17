'use strict';
let junk,mast,hinge,rig=[];
const travel=t=>(23.4-t)*2.6;
function angleMast(z){return 1.385*(z>=0?S(20.48,7.7,z):1-S(13.62,25.02,-z))}
function junkHull(hero,color,open=false){
 const n=24;
 function part(i,s,h){
 let u=2*i/n-1;
 return [s*(1.889-.954*pow(abs(u),3.42))*(.739+.261*h),-.428+h*1.46+.68*pow(abs(u),4.),u*(7.349+.496*h)]
 }
 for(let j=0;j<n;j++){
  let l=part(j,-1,1),b=part(j,1,1),c=part(j+1,1,1),d=part(j+1,-1,1);
  face([l,b,c,d],tint(0xaf794a,r(.9,1.14)),1,[0,0,3.4,0,3.4,.56,0,.56]);
  for(let s of [-1,1]){
   for(let k=0;k<6;k++){
    let h=k/6,f=(k+1)/6;
    face([part(j,s,h),part(j+1,s,h),part(j+1,s,f),part(j,s,f)],k===0?ink:k===2?color:tint(0x87492b,r(.75,1.016)),1,[0,0,.7,0,.7,.304,0,.304])
   }
   for(let k of [1,.692])rod(part(j,s,k),part(j+1,s,k),k===1?.083:.058,k===1?amber:pine,5,undefined,1,false);
   if(hero&&j%2===0){
    let [x,y,z]=part(j,s,1);
    cyl(x,y,z,.064,.5,pine,7);cyl(x,y+.463,z,.077,.071,amber);
    if(j<22){let [a,b,c]=part(j+2,s,1);rod([x,y+.419,z],[a,b+.419,c],.046,pine)}
   }
  }
 }
 for(let i of [0,24]){
  face([part(i,-1,0),part(i,1,0),part(i,1,1),part(i,-1,1)],color);
  rod(part(i,-1,1),part(i,1,1),.127,cedar);
 }
 if(open)return;
 let z0=hero?1.97:-4.87,z1=5.19;
 let bands=hero?5:9;
 for(let s of [-1,1]){
   box(s*1.22,1.509,(z0+z1)*.5,.071,.9,z1-z0,cedar);
   for(let z=z0;z<z1;z+=(z1-z0)/bands){
    box(s*1.244,1.637,z,.082,1.198,.114,pine);
    box(s*1.265,1.675,z+.264,.031,.494,.421,0x382322)
   }
   box(s*1.32,2.024,(z0+z1)*.5,.113,.146,z1-z0+.39,pine)
 }
 for(let j=0;j<12;j++){
  function p(i,z){let a=PI*i/12;return [1.508*cos(a),2.052+.803*sin(a),z]}
  face([p(j,z0-.25),p(j,z1+.25),p(j+1,z1+.25),p(j+1,z0-.25)],j%2?0xb88342:0xcda057,4);
  for(let i=0;i<=bands;i++){let z=lerp(z0-.25,z1+.25,i/bands);rod(p(j,z),p(j+1,z),.042,pine,5,.042,1,false)}
 }
 for(let z of [z0,z1]){
   box(.0,1.55,z,2.322,.97,.043,0x5e402b);
   box(.0,1.71,z,.916,1.179,.061,0x30201a);
   for(let s of [-1,1])box(s*.553,1.638,z,.16,1.31,.12,cedar)
 }
 if(hero){
  for(let s of [-1,1]){
   lamp(s*1.07,2.4,z0-.324,.82);
   for(let j=0;j<4;j++){
     let X=s*1.162,Z=-2.62+.759*j,H=r(.31,.49);basket(X,1.037,Z,.323,H);
     oval(X,1.043+H,Z,.288,.122,.288,j%3===1?0xd4ba86:0xb39c68,10,5,4);
     for(let k=0;k<9;k++)oval(X+.21*cos(k*2.4),1.103+H,Z+.19*sin(k*2.4),.086,.068,.075,j%3===1?0xdfbf6a:0xc19b57,5,3)
   }
   box(s*1.017,1.51,-6.399,.369,.462,.623,pine);
  }
  cyl(0,1.12,-2.886,.279,1.07,cedar,10,.221,1);
  for(let h of [1.412,1.948])cyl(0,h,-2.886,.293,.091,ink);
  rod([-.527,2.148,-2.886],[.527,2.148,-2.886],.104,amber);
  rod([-1.432,1.321,-5.424],[1.432,1.321,-5.424],.108,pine)
 }
}
function connect(obj,A,flag=.03){
 let m=shape(obj,()=>cyl(0,0,0,flag,1,0x493629,5,flag,1));
 m.position.copy(A);rig.push([m,A])
}
function ferry(){
 junk=group(traffic);
 shape(junk,()=>junkHull(true,0x873521));
 hinge=V(0,2.162,-2.886);
 mast=shape(junk,()=>{
   cyl(0,0,0,.131,10.22,cedar,10,.063,1);
   for(let y of [.327,1.4,3.7,6.61,8.73,9.58,9.95])cyl(0,y,0,.141-y*.006,.124,ink);
   cyl(0,10.231,0,.114,.163,gold,8,.064);
   rod([-.529,9.31,0],[.529,9.31,0],.047,amber);
   for(let j=0;j<6;j++){
    let u=j*.367;
    face([[.02,9.934-.031*j,u],[.02,9.903-.031*j,u+.367],[.02,9.342+.052*j,u+.367],[.02,9.29+.052*j,u]],j===0?gold:0xbe3721,18)
   }
 });mast.position.copy(hinge);
 connect(junk,V(-1.48,1.554,-4.677),.021);connect(junk,V(1.48,1.554,-4.677),.021);
 connect(junk,V(-1.294,1.668,6.84),.019);connect(junk,V(1.294,1.668,6.84),.019);
 person(junk,-.856,1.25,-5.782,PI+.548,'oar');
 person(junk,.751,1.097,-4.195,-.746,'rope');
 person(junk,-.53,1.036,-1.54,2.802,'rope');
 person(junk,.823,1.285,6.12,2.68,'oar');
 const paddles=[];
 for(let i of [0,3]){
  let m=shape(junk,()=>{
   rod([0,-3.896,0],[0,.378,0],.055,amber,12,.024);
   rod([0,-3.276,0],[0,-3.887,0],.089,0x582c22,8,.134);
   box(0,-3.429,0,.264,1.019,.061,pine);
   for(let h of [-2.78,-.325,.286])cyl(0,h,0,.055,.064,ink,12,.054);
   for(let j=0;j<15;j++)cyl(0,-.27+j*.038,0,.029,.021,0x9b6942,10,.029);
   oval(0,.39,0,.043,.055,.041,0x8d522a);
  });paddles.push([m,i])
 }
 function rope(r,shade){
  const m=shape(junk,()=>cyl(0,0,0,r,1,shade,8,r,1));
  return (a,b)=>{
    m.position.copy(a);
    let v=b.clone().sub(a);
    m.scale.y=max(.001,v.length());
    m.quaternion.setFromUnitVectors(hingeY,v.normalize())
  }
 }
 let loads=[];
 for(let side of [-1,1]){
   let on=side>0?1:2;
   let joint=V(side*.449,2.18,-2.886);
   const link=[rope(.017,0x885134),rope(.024,0xbd8750),rope(.022,0x97643d),rope(.022,0x865537)];
   loads.push([side,on,joint,link]);
   shape(junk,()=>{
    rod([side*.449,2.18,-2.935],[side*.449,2.18,-2.837],.107,pine,13);
    for(let j=0;j<5;j++){
     let R=.109+.018*j;
     for(let k=0;k<18;k++){
      let p=t=>[.61*side+R*cos(t),1.061+.01*j,-2.886-side*(1.941+R*sin(t))];
      rod(p(k*TAU/18),p((k+1)*TAU/18),.019,0x986734,5,.019,1,false)
     }
    }
   })
 }
 function boatWork(t,top){
   for(let [m,i] of paddles){
    let c=cast[i],s=i===0?-1:1;
    let a=t*2.64+i*.69;
    let d=V(-s*.578,.846,.49*sin(a)).normalize();
    let p=V(s*(1.132+.026*cos(a)),i===0?2.376+.089*cos(a):2.386+.078*cos(a),(i===0?-6.148:5.731)+.111*sin(a));
    m.position.copy(p);m.quaternion.setFromUnitVectors(hingeY,d);
    c.upper.rotation.set(.136-.079*sin(a),-.117*s*cos(a),.049*s*sin(a),'YXZ');
    let left=p.clone().addScaledVector(d,-s*.147),right=p.clone().addScaledVector(d,s*.151);
    gripRod(c,left,right,0);gripRod(c,right,left,1)
   }
   for(let [s,i,anchor,line] of loads){
    let c=cast[i],a=3.88*t+.944*i;
    let active=max(windowAt(t,15.01,15.53,20.53,21.16),windowAt(t,27.83,28.61,32.73,33.38));
    let exert=(.076+.924*active)*cos(a);
    c.upper.rotation.set(.161+.16*exert+.034*sin(t+2*s),.113*sin(a)*active,.016*cos(a),'YXZ');
    c.upper.position.y=.894+.041*exert-.017*active;
    let p=V(s*(i===1?.54:.32),2.078+.057*exert+.064*sin(t*2.16+s),c.z-s*(-.398-.087*exert));
    let d=anchor.clone().sub(p).normalize(),left=p.clone().addScaledVector(d,-s*.112),right=p.clone().addScaledVector(d,s*.112);
    gripRod(c,left,right,0);gripRod(c,right,left,1);
    let end=p.clone().addScaledVector(d,-.231);
    line[0](anchor,top);line[1](anchor,end);
    let tail=end.clone();tail.y-=.43;tail.x+=.037*cos(t*3.+s);tail.z-=.124*s;
    line[2](end,tail);line[3](tail,V(s*.571,1.09,-2.886-1.928*s))
   }
 }
 motors.push(t=>{
   let z=U.boat.value=travel(t);
   junk.position.set(0,.054*sin(2.46*t),z);
   junk.rotation.z=.012*cos(2.246*t);junk.rotation.x=.004*sin(1.314*t);
   mast.rotation.x=angleMast(z);
   let top=V(0,9.34,0).applyEuler(mast.rotation).add(hinge);
   boatWork(t,top);
   for(let [m,A] of rig){let d=top.clone().sub(A);m.scale.y=d.length();m.quaternion.setFromUnitVectors(V(0,1,0),d.normalize())}
 });
 for(let side of [-1,1])for(let i of [-3,-2,-1,1,2,3]){
   let dock=group(traffic),size=r(.527,.864),z=i*18.33;
   dock.scale.setScalar(size);dock.position.set(side*(abs(i)===1?9.896:10.37),0,z);dock.rotation.y=(side>0?PI:0)+r(-.05,.05);
   shape(dock,()=>{
     junkHull(false,choice([0x2e5257,vermilion,0x4b4031]),i===-2);
     if(i===2||i===-3){
       cyl(0,1,-5,.112,9.4,cedar,7,.051,1);
       for(let s of [-1,1])rod([0,9.8,-5],[s*1.39,1.13,1.6],.026,ink,4);
     }
   });
   if(abs(i)===1)person(dock,.25,1.416,-6.43,2.58,'look',null,false);
   motors.push(t=>{dock.position.y=.048*sin(t*2.1+z);dock.rotation.z=.022*sin(1.541*t+z)})
 }
 for(let s of [-1,1])for(let j of [1,2,3,4]){
  let canoe=group(traffic);
  shape(canoe,()=>{
   junkHull(false,0x593125,true);basket(-.4,1.03,-1.44,.59,.961);basket(.475,1.03,.29,.59,.781);
   parasol(0,1.08,2,1.614,0xeda545,3.572)
  });
  canoe.scale.setScalar(.454);canoe.rotation.y=s>0?PI:0;
  let worker=person(canoe,-.16,1.25,-4.989,PI,'oar',null,false);worker.scale.setScalar(1.74);
  const man=cast[cast.length-1];
  const paddle=shape(man.upper,()=>{
   rod([0,-2.68,0],[0,.293,0],.036,0x8d5229,8,.021);
   box(0,-2.475,0,.128,.502,.039,0x673821);
   cyl(0,.252,0,.032,.073,pine)
  });
  motors.push(t=>{
   canoe.position.set(6.424*s,.03*cos(t),s*((j-2.5)*31.46+t*1.37-25));
   const a=t*2.457+man.phase;
   man.upper.rotation.set(.119+.098*sin(a),-.146*cos(a),.034*sin(a),'YXZ');
   const dir=V(-.559,.826,.368*sin(a)).normalize(),pos=V(.174,.169+.031*cos(a),.307+.039*sin(a));
   paddle.position.copy(pos);paddle.quaternion.setFromUnitVectors(hingeY,dir);
   reach(man,0,pos.clone().addScaledVector(dir,.181),dir);
   reach(man,1,pos.clone().addScaledVector(dir,-.171),dir)
  })
 }
}

