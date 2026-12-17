'use strict';
const pine=0x693525,cedar=0x8f5031,amber=0xc88b47,vermilion=0x9e3720,gold=0xe2ad50,ink=0x382928,tea=0xc5884c,clay=0xd6bb90,slate=0x42515a;
const bankY=1.65,span=17.6,peak=5.85,bw=3.72;
function arch(x){return bankY+peak*max(0,1-x*x/(span*span))}
const tilt=x=>Math.atan(-2*x*peak/(span*span));
function lamp(x,y,z,s=1,c=0xee5830){
 frame(x,y,z,0,()=>{
  cyl(0,-.16,0,.019,.22,pine,5);cyl(0,-.195,0,.117,.056,ink);
  oval(0,-.4,0,.215,.257,.215,c,17,9,6);
  for(let i=0;i<12;i++){
   let a=i*TAU/12;
   for(let j=1;j<6;j++){
    let q=j*PI/7,b=(j+1)*PI/7;
    let point=t=>[.214*cos(a)*sin(t),-.4+.256*cos(t),.214*sin(a)*sin(t)];
    rod(point(q),point(b),.0042,0xa1472a,3,.004,0,false)
   }
  }
  for(let j=-2;j<3;j++)rod([j*.006,-.736,0],[j*.018,-.897-.026*cos(j),.009*j],.009,0xc73721,4,.006,0,false);
  for(let h of [-.221,-.582])cyl(0,h,0,.161,.018,gold);
  cyl(0,-.69,0,.1,.074,ink);cyl(0,-.86,0,.038,.17,vermilion,7,.024)
 },0,0,s)
}
function parasol(x,y,z,a=1.4,c=0xf1bc5e,height=2.72){
 let m=24;
 frame(x,y,z,0,()=>{
 cyl(0,0,0,.043,height+.12,pine,8,.038,1);
 cyl(0,height+.025,0,.114,.095,cedar,8,.073);
 function p(i,f,o=0){let u=i*TAU/m;return [a*f*cos(u),height-a*(.28*f+.124*f*f)+o,a*f*sin(u)]}
 for(let i=0;i<m;i++){
 let k=tint(c,i%2===0?.97:1.02);
 face([p(i,0),p(i,.74),p(i+1,.74)],k);
 face([p(i,.74),p(i,1),p(i+1,1),p(i+1,.74)],k);
 face([p(i,1),p(i,1,-.054),p(i+1,1,-.054),p(i+1,1)],pine);
 rod(p(i,0,.004),p(i,.74,.004),.011,cedar,4,.008,0,false);
 rod(p(i,.74),p(i,1.025),.011,cedar,4,.008,0,false);
 if(i%3===0)rod([0,height-.81,0],p(i,.46),.012,cedar,4,.009,1,false);
 if(i%6===0){
  let q=p(i,.993,-.035);
  let e=[q[0],q[1]-.141,q[2]];
  rod(q,e,.007,pine);
  oval(e[0],e[1],e[2],.023,.026,.023,0xf0b859);
  cyl(e[0],e[1]-.152,e[2],.023,.128,0xbc3729,8,.013)
 }
 }
 })
}
function basket(x,y,z,a=.24,h=.29,fill=-1){
 cyl(x,y,z,a*.74,h,0xb48347,10,a,4);cyl(x,y+h*.8,z,a,.026,cedar,10);cyl(x,y+h,z,a*1.05,.03,tea,10);cyl(x,y+h+.026,z,a*.91,.011,pine,10);
 if(fill>=0)for(let i=0;i<9;i++)oval(x+a*.59*cos(i*2.4),y+h+.045+(i>6?.074:0),z+a*.59*sin(i*2.4),a*.285,a*.304,a*.28,tint(fill,r(.78,1.18)),10,6)
}
function stall(x,y,z,turn,id,f=true){
 let c=[0xe2a232,0xd3552e,0x99ac62,0xffca61,0xa8422a,0x60795c][id%6];
 frame(x,y,z,turn,()=>{
  box(0,.81,0,2.3,.08,.8,cedar);box(0,.532,.38,2.24,.424,.042,choice([0x436473,0xa24628,0xcf9b52,0x75734c]),4);
  for(let t of [-1,1])for(let j of [-1,1])box(t,.181,j*.275,.074,1.26,.073,pine);
  for(let i=-1;i<=1;i++){
   if(id%4===1){
    for(let j=0;j<3;j++)box(i*.67,.923+j*.112,.01,.61,.11,.55,choice([0xaf4132,0x339197,0xeec37c,0x3c5d63,0xf6d9af]),4)
   }else {
    let atFloral=x>17&&z>6&&z<7;
    basket(i*.68,.847,0,.29,.18,atFloral?-1:(i===1?0xe5a32a:c));
    if(atFloral){
     for(let k=0;k<9;k++)rand();
     for(let row=0;row<9;row++){
      let rad=.226+.0071*row;
      for(let k=0;k<32;k++){
       let a=k*TAU/32,b=a+TAU/32;
       function bpt(t,r){return [i*.68+r*sin(t),.858+row*.0187,r*cos(t)]}
       rod(bpt(a,rad+(k%2?.005:0)),bpt(b,rad+(k%2?0:.005)),.0066,(row+k)%2?0xd3a965:0x825436,4,.0076,1,false)
      }
     }
    }
    if(x>17&&z>6&&z<7){
     let state=seed;
     for(let j=0;j<21;j++){
      let X=i*.68+.053*sqrt(j)*sin(j*2.4),Z=.052*sqrt(j)*cos(j*2.4),Y=1.223+.046*cos(j*.817)-.0031*j;
      rod([X,1.032,Z],[X+.016,Y,Z],.0046,0x48602a,7);
      for(let k=0;k<4;k++){
       let a=k*1.57+.83*j;
       function lp(t,s){
        let w=s*.031*sin(t*PI);
        return [X+.085*t*cos(a)+w*sin(a),1.043+(Y-1.04)*(.42*t+.23*sin(t*PI))+.014*abs(s),Z+.12*t*sin(a)-w*cos(a)]
       }
       for(let r=0;r<5;r++)for(let s of [-1,1]){
         const f=r/5,b=f+.2;
         face([lp(f,s),lp(f,0),lp(b,0),lp(b,s)],(j+k)%2?0x55692e:0x68833b,15,null,[.61,.71,.87,.96])
       }
      }
      frame(X,Y,Z,.3+1.69*sin(35*j),()=>blossom(0,0,0,.053+.011*sin(4*j),choice(i===0?[0xffb75d,0xffdc9f,0xff8844]:[0xee6249,0x9f1925,0xe99a82,0xffc6ab])),.374*cos(j*4.21),-.91+.283*sin(j))
     }
     seed=state
    }
   }
  }
  if(f)parasol(.16,0,-.38,1.51,choice([0xffc054,0xe3a239,0xe38832,0xd96537,0xffdc8b]),2.99);
 })
}
function rainbow(){
 // 交错拱肋与过梁
 shape(town,()=>{
 for(let i=0;i<24;i++){
 let a=span*(i/12-1),b=a+span/12;
 for(let side of [-1,1]){
 let z=side*bw;
 for(let [dy,h,w,c] of [[-.56,.4,.3,pine],[-.186,.153,.36,cedar],[.32,.108,.107,vermilion],[.78,.112,.146,pine],[1.04,.14,.176,vermilion],[1.121,.036,.19,amber]]){
 frame((a+b)/2,(arch(a)+arch(b))/2+dy,z,0,()=>box(0,0,0,Math.hypot(b-a,arch(b)-arch(a))+.035,h,w,c),tilt((a+b)*.5))
 }
 if(i%2===0){
 let y=arch(a);
 box(a,y+.31,z,.23,1.98,.23,0x833723);box(a,y+1.24,z,.302,.13,.302,pine);box(a,y+1.36,z,.228,.14,.228,amber);
 cyl(a,y+1.426,z,.116,.13,amber,6,.028);
 for(let k of [.14,1.15])box(a,y+k,z,.235,.056,.238,gold);
 }
 for(let j=0;j<3;j++){let x=a+(j+.5)*(b-a)/3;box(x,arch(x)+.575,z,.055,.44,.065,cedar)}
 }
 if(i%2===0){rod([a,arch(a)-.82,-4.13],[a,arch(a)-.82,4.13],.218,pine,9);
 for(let k of [-1,1])rod([a,arch(a)-.82,k*4.115],[a,arch(a)-.82,k*4.171],.17,amber,9)}
 }
 for(let j=-8;j<=8;j++){
 let z=j*.419,b=j%2===0?7:6;
 for(let i=0;i<b;i++){
 let x=span*(2*i/b-1),x1=x+span*2/b;
 rod([x,arch(x)-.88,z],[x1,arch(x1)-.88,z],.221,tint(pine,r(.84,1.16)),8,.221,1,true)
 }}
 for(let j=0;j<120;j++){
 let x=span*((j+.5)/60-1);
 frame(x,arch(x)-.107,0,0,()=>box(0,0,0,.294/cos(tilt(x)),.21,7.54,tint(0xc38754,r(.864,1.068))),tilt(x))
 }
 for(let a of [-1,1])for(let b of [-1,1]){
  let x=17.72*a,z=b*3.87;
  cyl(x,bankY,z,.17,7.86,pine,10,.095,1);
  for(let i of [1.2,4.6,6.66,7.5])cyl(x,bankY+i,z,.162,.128,gold);
  for(let i of [-1,1])rod([x-.97,bankY+5.55+i*.82,z],[x+.97,bankY+5.55-i*.82,z],.078,0xbc6531,6);
  cyl(x,bankY+7.83,z,.38,.092,amber);
  oval(x,bankY+8.24,z,.105,.305,.15,0xf7eed9);
  rod([x,bankY+8.4,z],[x+.02,bankY+8.76,z-.09],.053,0xf7eed9);
  rod([x,bankY+8.75,z-.06],[x,bankY+8.73,z-.4],.055,pine,5,.003);
  for(let k of [-1,1])face([[x,bankY+8.18,z],[x+k*.65,bankY+8.51,z+.15],[x,bankY+8.19,z+.28]],0xeee6c8);
 }
 for(let side of [-1,1])for(let x of [-12,-7,7,12]){
  let z=side*3.075;
  stall(x,arch(x),z,side===1?PI:0,round(abs(x)+(side+1)*1.5),abs(x)===12);
  if(abs(x)===7){
    let h=arch(x)+2.47;
    for(let a of [-1,1])cyl(x+a*1.43,arch(x+a*1.43),z+side*.35,.042,h+.42-arch(x+a*1.43),pine);
    for(let j=0;j<10;j++){
      let X=x+j*.337-1.68;
      let weft=(d,t)=>[X+.337*d,h+.4*t-.067*sin(PI*t)+.034*pow(abs(j-4.5+d)/5,2),z-side*1.12+1.65*t*side];
      for(let k=0;k<5;k++){
       let a=k/5,b=(k+1)/5;
       face([weft(0,a),weft(1,a),weft(1,b),weft(0,b)],j%2?0xb68143:0xd8ac6b,17,[0,a,1,a,1,b,0,b]);
      }
      let end=(s,d)=>[X+.337*s,h-.024-d*(.103+.042*sin(s*PI)),z-side*1.123];
      for(let i=0;i<4;i++){
       let a=i/4,b=(i+1)/4;
       face([end(a,0),end(b,0),end(b,1),end(a,1)],j%2?0x9f472a:0xb05333,17,[a,0,b,0,b,1,a,1]);
       rod(end(a,1),end(b,1),.009,0xeebc6a,5,.009,0,false)
      }
      if(j===0||j===9){
       let x1=X+(j===9?.31:.02),z1=z-side*1.126;
       cyl(x1,h-.35,z1,.005,.21,pine);
       oval(x1,h-.26,z1,.037,.049,.037,0xe6be82);
       cyl(x1,h-.417,z1,.036,.123,0xad3626,7,.019)
      }
    }
    rod([x-1.72,h+.4,z+side*.53],[x+1.72,h+.4,z+side*.53],.051,pine);
    rod([x-1.72,h,z-side*1.12],[x+1.72,h,z-side*1.12],.051,pine);
    for(let a of [-1,1])rod([x+1.43*a,h+.35,z+side*.53],[x+1.43*a,h,z-side*1.12],.047,pine)
  }
 }
 })
}
function roof(w,d,y,h,c,detail=0,tower=false){
 let a=w*.5,b=d*.5;
 let ridge=tower?.045:max(.4,a-b*.64);
 let Y=(u,v)=>y+h*pow(1.-v,1.62)+h*(.25+.14*v)*pow(abs(u),4.);
 for(let side of [-1,1]){
  let p=(u,v)=>[u*lerp(ridge,a,v),Y(u,v),side*b*v];
  let N=detail===2?16:detail===1?10:6,L=detail===2?6:3;
  for(let i=0;i<N;i++){
   let u=i/N*2-1,o=u+2/N;
   for(let j=0;j<L;j++){
    let v=j/L,t=(j+1)/L;
    face([p(u,v),p(o,v),p(o,t),p(u,t)],tint(c,1.01-.028*(i%2)),2,[u*a*5,v*b,o*a*5,v*b,o*a*5,t*b,u*a*5,t*b]);
   }
   let A=p(u,1),B=p(o,1);
   face([A,B,[B[0],B[1]-.2,B[2]],[A[0],A[1]-.2,A[2]]],detail?cedar:pine,1);
   if(detail===2){for(let s=0;s<3;s++){let q=p(lerp(u,o,(s+.5)/3),1);rod(q,[q[0],q[1],q[2]+side*.105],.075,0x5b6a6c,6)}}
  }
  for(let j=0;j<L;j++){
   let v=j/L,t=(j+1)/L;
   let A=p(1,v),B=p(1,t),C=p(-1,v),D=p(-1,t);
   let E=[A[0],A[1],-A[2]],F=[B[0],B[1],-B[2]];
   face([A,B,F,E],c,2,[v*b*5,v*b,t*b*5,t*b,-t*b*5,t*b,-v*b*5,v*b]);
   face([C,D,[-F[0],F[1],F[2]],[-E[0],E[1],E[2]]],c,2,[v*b*5,v*b,t*b*5,t*b,-t*b*5,t*b,-v*b*5,v*b]);
   if(detail){rod(A,B,.107,0x445052,6,.107,1,false);rod(C,D,.107,0x445052,6,.107,1,false)}
  }
  if(detail)for(let s of [-1,1]){
   let [x,h,z]=p(s,1);rod([x,h,z],[x+s*.242,h+.384,z+side*.2],.13,c,6,.041)
  }
 }
 if(!tower){
 for(let j=0;j<6;j++){let u=j/3-1,v=u+1/3;
 rod([ridge*u,Y(u,0),0],[ridge*v,Y(v,0),0],detail?.158:.12,c,6,.15,1,false)}
 for(let t of [-1,1])rod([t*ridge,Y(1,0),0],[t*(ridge+.17),Y(1,0)+.43,0],.17,c,6,.073)
 }
}
const inns=['十千腳店','汴水茶坊','香藥鋪','清風酒肆','孫家香飲','上色綾絹','新酒','茶湯','米行','書肆','趙家食店'];
function house(w,d,floors,level,id,main=false){
 let hi=main?4.17:3.43,eaves=main?1.59:1.04,fc=main?0x8c3022:choice([0x60382b,0x723c28,0x653328,0x4e3127]),tc=choice([0x3a4952,0x455660,0x514d45,0x526264,0x454748]);
 let wall=choice([0xe7ce9e,0xefddb5,0xc6ac85,0xbda079,0xe0c09a]);
 for(let k=0;k<floors;k++){
 let y=k*hi,b=d/2,a=w/2;
 box(0,y+hi*.49,0,w,hi*.98,d,wall,3,.856);
 if(level){
 box(0,y+.193,0,w+.38,.36,d+.52,0x655447,3);
 box(0,y+hi-.38,0,w+.4,.3,d+.4,fc);
 let bays=main?5:3,l=(w-.28)/bays;
 for(let i=0;i<=bays;i++){
   let X=i*l-a+.14;
   cyl(X,y,b+.43,.127,hi,fc,8,.127,1);
   if(level===2){
    cyl(X,y,b+.43,.189,.28,0x827061,8);
    for(let j of [.47,hi-.7])cyl(X,y+j,b+.43,.136,.069,amber);
    for(let h of [0,1])box(X,y+hi-.61+h*.167,b+.46,.49+h*.56,.175,.37+h*.255,fc);
    box(X,y+hi-.399,b+.53,.141,.153,1.11,0x524133)
   }
   if(i===bays)break;
   let x=X+l*.5;
   box(x,y+1.616,b+.037,l-.122,2.78,.061,fc);
   box(x,y+1.84,b+.083,l-.29,1.97,.04,k?(main?0xd6823e:0x6a5643):0x382824,0);
   if(level===2){
     let n=ceil(l/.225);
     for(let m=1;m<n;m++)box(X+.12+m*(l-.24)/n,y+1.82,b+.13,.042,2.1,.048,0x583420);
     for(let m=0;m<6;m++)box(x,y+.968+m*.355,b+.156,l-.18,.038,.04,0x624022);
     if(!k){box(x,y+.551,b+.097,l-.322,.507,.075,0x924426);box(x,y+.561,b+.143,l-.45,.372,.068,0x6e3425)}
     if((main||i%2===0)&&k===0){
      rod([X,y+hi-.366,b+.37],[X+.31,y+hi-.366,b+1.23],.057,cedar);
      cyl(X+.31,y+hi-.468,b+1.12,.016,.128,ink);
      lamp(X+.31,y+hi-.41,b+1.12,main?1.29:.89,main?0xff632b:choice([0xda4a24,0xffb34d]));
     }
   }
 }
 for(let t of [-1,1])for(let h=0;h<=3;h++)box(t*(a+.022),y+hi/2,h*d/3-b,.112,hi,.18,fc);
 if(k&&level===2){
  box(0,y+.043,b+.636,w+.87,.177,1.44,fc);
  for(let i=0;i<32;i++)box(w*(i/31-.5),y+.56,b+1.27,.076,.99,.081,fc);
  for(let h of [.28,.99])box(0,y+h,b+1.27,w+.64,.097,.126,cedar);
 }
 if(k===0&&level>0){
  let front=b+eaves+.04;
  box(0,y+hi-.79,front,main?4.3:3.3,.977,.21,pine);
  board(0,y+hi-.79,front+.111,main?4.14:3.16,.9,inns[id%inns.length],main?'#40211a':'#36251e');
  if(level===2){
   let x=-a+.37;
   rod([x,y+hi+.04,b+.39],[x,y+hi+.04,b+2.42],.058,pine);
   let word=choice(['新酒','好茶','香飲','酒','茶坊']),cloth=choice(['#a0361b','#34505b','#dbc497']);
   rod([x-.397,y+hi+.056,b+2.19],[x+.397,y+hi+.056,b+2.19],.021,pine,8);
   for(let s of [-1,1])oval(x+s*.4,y+hi+.056,b+2.19,.037,.037,.037,amber);
   board(x,y+hi-1.116,b+2.19,.677,2.36,word,cloth,cloth==='#dbc497'?'#632a1a':'#ffe5a4',true,true)
  }
 }
 }
 if(k===floors-1||level)roof(w+2*eaves,d+2*eaves,y+hi,main?2.315:k===floors-1?1.96:1.28,tc,level);
 }
}
function tower(x,z,h=1){
 shape(town,()=>frame(x,bankY,z,-.29,()=>{
 for(let j=0;j<6;j++){
 let a=8.05-.84*j,y=j*3.63;
 box(0,y+1.72,0,a,3.64,a,0xb7804c);
 for(let t of [-1,1]){
  for(let i=-2;i<=2;i++){box(i*(a-.2)/4,y+1.87,t*a/2,.212,3.62,.213,pine);box(t*a/2,y+1.87,i*(a-.2)/4,.212,3.62,.213,pine)}
  box(0,y+1.931,t*a*.5,a-.31,1.53,.053,0x382522);
  box(t*a*.5,y+1.931,0,.053,1.53,a-.31,0x382522)
 }
 for(let s of [-1,1]){
  for(let h of [1.087,2.824]){
   box(0,y+h,s*(a*.5+.055),a+.811,.089,.092,amber);
   box(s*(a*.5+.055),y+h,0,.092,.089,a+.811,amber);
  }
  for(let k=-3;k<=3;k++){
   box(k*a/6,y+3.071,s*(a*.5+.313),.19,.27,.92,0x76452c);
   box(s*(a*.5+.313),y+3.071,k*a/6,.92,.27,.19,0x76452c);
  }
 }
 roof(a+4,a+4,y+3.3,j===5?3.55:2.4,slate,1,true)
 }
 cyl(0,25.28,0,.289,3.76,amber,8,.084);for(let i=0;i<5;i++)cyl(0,25.68+.49*i,0,.67-i*.078,.21,amber,9)
 },0,0,h))
}

