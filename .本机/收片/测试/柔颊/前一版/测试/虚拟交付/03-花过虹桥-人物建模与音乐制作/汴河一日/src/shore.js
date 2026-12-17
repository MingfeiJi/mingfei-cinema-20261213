'use strict';
// 桃花以多枚朝向不同的花瓣成簇。柳树沿垂枝长出狭叶，统一由材质的风场推动。
function canopy(x,y,z,rx,ry,rz,color,hues,far,peach){
 const save=seed;
 seed=(save^0x16967427)>>>0;
 let ballPoint=(i,k)=>{
  let a=i*TAU/9,b=k*PI/4-PI/2;
  let h=1+.086*cos(5*a+3*b)+.099*cos(7*a+b);
  return [x+.847*rx*h*cos(a)*cos(b),y+.819*ry*sin(b),z+.791*rz*h*sin(a)*cos(b)]
 };
 for(let k=0;k<4;k++)for(let i=0;i<9;i++){
  let C=tint(color,.75+.068*k+.073*sin(i+k));
  let A=ballPoint(i,k),B=ballPoint(i+1,k),D=ballPoint(i,k+1),E=ballPoint(i+1,k+1);
  let P=k===0?[A,E,D]:k===3?[A,B,E]:[A,B,E,D];
  face(P,C,5,null, k===0?.86:.97)
 }
 let count=far?29:peach?77:59;
 for(let i=0;i<count;i++){
   let a=i*2.39996,theta=r(-1.29,1.44),distance=r(.875,1.24)*cos(theta);
   let X=x+rx*distance*cos(a),Z=z+rz*distance*sin(a),Y=y+ry*sin(theta);
   let d=r(.1,.25)*(far?1.14:1),C=tint(choice(hues),r(.875,1.128));
   if(peach&&!far){
    for(let j=0;j<5;j++){
     let b=a+j*TAU/5,dx=d*.774*cos(b),dz=d*.785*sin(b),dy=.51*d*sin(b*2+.32*a);
     face([[X,Y,Z],[X+.5*dx-.41*dz,Y+.77*dy+d*.21,Z+.5*dz+.41*dx],[X+dx,Y+dy,Z+dz],[X+.5*dx+.41*dz,Y+.77*dy+.014,Z+.5*dz-.41*dx]],j===1?tint(C,1.138):C,5,null,[.741,.97,1.054,.98]);
    }
   }else{
    let dx=d*cos(a)*1.24,dz=d*sin(a)*1.27,dy=d*sin(a*1.179);
    let w=peach?.75:.537;
    face([[X-dx,Y+.32*dy,Z-dz],[X+w*dz,Y+d,Z-w*dx],[X+dx,Y+dy,Z+dz],[X-w*dz,Y-d*.62,Z+w*dx]],C,5,null,[.827,1.19,1.04,.975]);
    face([[X-dz,Y+.04,Z+dx],[X+w*dx,Y+d*.36,Z+w*dz],[X+dz,Y-d*.9,Z-dx],[X-w*dx,Y-d*.28,Z-w*dz]],tint(C,.939),5,null,[1.02,1.043,.843,.86])
   }
 }
 seed=save;
}
function branchlet(X,Y,Z,t,h,C,D,hues,peach,k){
 const save=seed;
 if(peach){
   let d=.151+.75*D,f=X+.08*sin(t),g=Y-.46*h,b=Z+.11*cos(t);
   face([[f-d,g,b],[f,g+d,b+.09],[f+d,g,b],[f,g-.11,b-.04]],C,5,null,[.931,1.111,.936,.786]);
   for(let j=0;j<5;j++){
    let a=.16*j+1.1,d0=.21*cos(j*1.27),d1=.242*sin(j*1.27);
    face([[f,g,b],[f+d0-d1*.66,g+.102,b+d1+d0*.69],[f+1.318*d0,g+.046+.116*sin(a*4.),b+d1*1.418],[f+d0+d1*.66,g-.041,b+d1-d0*.68]],choice(hues),5,null,[.778,.936,1.156,.995])
   }
 }else{
   let length=h*(1.233+.317*cos(t*3.)),a=t+.32;
   let path=f=>[X+.12*sin(f*PI+a)+.144*f*f,Y+.074-f*length,Z+.095*cos(t+f*5.)-.057*f];
   for(let j=0;j<5;j++){
     let A=path(j/5),B=path((j+1)/5);
     let q=A[0]+.023,w=B[0]+.022;
     face([A,[q,A[1],A[2]+.023],[w,B[1],B[2]+.023],B],tint(C,.794),5,null,.932);
     for(let p of [-1,1]){
       let f=(j+.43+.36*p)/5,[u,v,w]=path(f),b=a+cos(j*1.257+k*3.51),ex=p*cos(b),ez=p*sin(b);
       let d=.124+.219*D+.103*sin(f*4.11),H=.23+.12*cos(t*f)+.151*D;
       let co=tint(choice(hues),1.042-.26*f+.137*cos(t*16.+j));
       let left=[u+.73*d*ex-.062*ez,v-H*.49,w+.71*d*ez+.062*ex];
       let right=[u+.38*d*ex+.075*ez,v-H*.373,w+.42*d*ez-.075*ex];
       let end=[u+d*ex+.01,v-H,w+d*ez];
       face([[u,v,w],left,end,right],co,5,null,[.861,1.044,.791,1.046]);
     }
   }
 }
 seed=save;
}
function willow(x,z,size,peach=false,far=false){
 const inView=far&&abs(x)<24&&abs(z)<65;
 const hues=peach?[0xdc685a,0xe98d7c,0xeeaa95,0xffd7bd,0xd37362]:[0xa3a845,0x9ea849,0x56733d,0x788a43,0xb4b841,0x658854];
 frame(x,bankY,z,r(0,TAU),()=>{
  let prev=[0,-.5,0],col=0x52402e;
  for(let i=1;i<=4;i++){let end=[.29*sin(.87*i),i*.99,.31*sin(i*1.3)];rod(prev,end,.518-i*.064,col,7,.454-i*.064);prev=end}
  for(let i=0;i<(far?6:11);i++){
   let a=i*2.4,base=[.21,2+.208*i,0],u=cos(a),v=sin(a),dist=r(1.65,3.75),top=r(4.62,6.52)+2.94/dist,mid=[u*dist*.57,lerp(base[1],top,.55),v*dist*.57];
   rod(base,mid,.202,col,6,.131);rod(mid,[dist*u,top,v*dist],.137,col,5,.037);
   for(let j=0;j<(far?2:4);j++){
    let x=dist*u+r(-1.1,1.1),z=dist*v+r(-1.3,1.3),y=top+r(-.55,.93);
    if(!far)rod(mid,[x,y,z],.068,col,4,.013,1,false);
    let c=choice(hues);
    canopy(x,y,z,r(.78,1.57),r(.5,1.07),r(.86,1.38),tint(c,r(.68,.965)),hues,far&&!inView,peach);
    if(inView){
     let s=seed;
     for(let k=0;k<12;k++){
       let t=r(0,TAU),h=r(.83,2.35);
       branchlet(x+1.13*cos(t),y+.39*sin(k),z+1.13*sin(t),t,h,choice(hues),.19,hues,peach,k)
     }
     seed=s
    }
    if(far)continue;
    for(let k=0;k<14;k++){
      let t=r(0,TAU),f=r(.55,1.55),X=x+f*cos(t),Z=z+f*sin(t),Y=y+r(-.33,.64),h=peach?r(.12,.57):r(.44,2.422);
      let C=choice(hues),D=r(.095,.362);
      branchlet(X,Y,Z,t,h,C,D,hues,peach,k);
      if(!peach&&k%2===0)for(let j=0;j<4;j++)rand();
    }
   }
  }
 },0,0,size)
}
function pierY(z){return .74+.91*S(9,15,abs(z))}
function waterfront(){
 shape(town,()=>{
 for(let sign of [-1,1]){
 box(88*sign,bankY-1.49,0,140.86,2.968,300,0xb39574,9);
 box(sign*17.31,.426,0,.62,2.385,240,0x836c50,3);
 for(let j=0;j<7;j++)for(let i=-26;i<26;i++){
  let d=j%2?.602:0;
  box((17.498+(j+.5)*1.05)*sign,bankY-.063,i*2.65+d,1.041,.13,2.641,tint(0xc1a786,r(.907,1.08)),9)
 }
 for(let j=0;j<5;j++)for(let i=-29;i<29;i++){
  let z=1.86*i+(j%2?.7:0);
  box(17.313*sign,.048+j*.364,z,.75,.352,1.843,tint(0x8c826b,r(.78,1.132)),3)
 }
 for(let j=-28;j<28;j++){
  let z=j*1.88;
  box(sign*17.31,1.568,z,.82,.176,1.86,tint(0xb0a588,r(.834,1.079)),3);
  if(abs(z)>4.5&&abs(z)<11.8){
   cyl(sign*17.09,1.63,z,.091,.74,pine);
   for(let k of [.26,.64])rod([sign*17.09,1.63+k,z],[sign*17.09,1.63+k,z+1.88],.047,pine);
  }
 }
 for(let j=-55;j<=55;j++){
  let z=j*.38,y=pierY(z);
  box(sign*13.233,y-.085,z,2.176,.167,.372,tint(0x946747,r(.814,1.158)));
  if(abs(z)>10.4)box(sign*15.68,y-.085,z,2.915,.164,.372,tint(0x946747,r(.804,1.116)));
  if(j%5===0){
   for(let s of [12.27,14.22]){
    cyl(sign*s,-.32,z,.115,y+.469,pine);cyl(sign*s,y+.043,z,.133,.061,amber);
   }
  }
 }
 for(let i=0;i<7;i++){
  let z=(i<4?-1:1)*(25+(i%4)*9.8);
  box(sign*14.65,1.14,z,5,.282,2.79,cedar);
  for(let x of [12.24,14,16])for(let t of [-1,1])cyl(sign*x,-.61,z+t*1.24,.135,2.607,pine,8)
 }
 }
 })
 rainbow();
 for(let side of [1,-1]){
 let angle=-PI*.5*side;
 shape(town,()=>frame(29.2*side,bankY,0,angle,()=>house(12.6,7.14,2,2,side===1?0:1,true)));
 for(let cz of [-1,1]){
 let Z=6.87,id=0;
 while(Z<96){
 let w=r(6.84,10.48),d=r(5.4,7.28),z=(Z+w/2)*cz,level=abs(z)<32?2:abs(z)<57?1:0,fl=rand()>.59?2:1;
 shape(town,()=>frame((24.81+d/2+r(-.32,.85))*side,bankY,z,angle,()=>house(w,d,fl,level,2+(id++%9))));
 Z+=w+r(.58,1.55)
 }
 }
 for(let row=0;row<4;row++)for(let j=-2;j<=2;j++){
  shape(town,()=>{
   for(let k=0;k<4;k++){
    let z=j*43+10.7*(k-1.5)+r(-.8,.8);
    frame((38+row*10.72+r(-.7,.7))*side,bankY,z,angle+r(-.053,.053),()=>house(r(7.28,10.16),r(6.83,8.44),choice([1,2,2,2,3,3]),0,1))
   }
  })
 }
 for(let z of [-59,-38,-24,-13,13,26,42,57]){
   let treeX=abs(z)===13?22.891:17.78;
   shape(town,()=>willow(treeX*side,z,r(.74,1.074),z===-24||z===26||z===57,abs(z)>33));
 }
 for(let j=-4;j<=4;j++){
  shape(town,()=>{for(let i=0;i<3;i++)willow(side*r(32.1,45.8),j*20+i*5,r(1.113,1.658),rand()<.23,true)})
 }
 for(let k of [-1,1]){
  shape(town,()=>{
  for(let j=0;j<8;j++){
   let z=(6.35+j*4.1)*k;
   let sx=[18.04,22.56,18.07,22.79][j%4];
   if(j===1||j===3||j===5)sx=22.78;
   stall(sx*side,bankY,z,sx<20?-angle:angle,j+2+(side>0?2:0));
   if(j%3===1)basket(side*(sx-.38),bankY,z+1.43,.343,.401,0xbba858)
  }
  for(let j=0;j<10;j++){
    let z=k*(7+4.56*j),x=side*16.83;
    if(j===2||j===3||j===1)continue;
    cyl(x,bankY,z,.038,3.98,pine);
    rod([x-side*.7,5.45,z],[x+.62*side,5.45,z],.04,pine);
    lamp(x-side*.525,5.45,z,.953);
    if(j%3===0){box(x,4.26,z,.06,1.749,.507,0x963c23);frame(x,4.26,z,angle,()=>board(0,0,.04,.527,1.73,'酒','#9c3624','#f1c081',true))}
  }
  })
 }
 }
 tower(-37,-34,.913);tower(54,41,.96);tower(36,-74,.79);
 shape(town,()=>{
  for(let s of [-1,1])for(let k=0;k<2;k++)for(let i=0;i<24;i++){
   let z=s*r(88,119),x=r(-75,75),h=r(3,9);
   if(abs(x)<17)continue;
   box(x,h*.5,z,9,h,7,0x8a7562);
   frame(x,h,z,0,()=>roof(10,8,0,r(1.32,2.33),slate))
  }
 })
}

