'use strict';
// 由同一份 Blender 曲面生成的近景、倒影和阴影网格。人物编号绑定妆发，移动相机不换人。
const ActorGeo=new Map(),Actors=new Map();
function actorGeometry(key){
 if(ActorGeo.has(key))return ActorGeo.get(key);
 const [n,s]=window.ACTOR_BANK[key],binary=atob(s),bytes=new Uint8Array(binary.length);
 for(let i=0;i<bytes.length;i++)bytes[i]=binary.charCodeAt(i);
 const src=new DataView(bytes.buffer);
 const xyz=new Float32Array(n*3),norm=new Float32Array(n*3),rgb=new Float32Array(n*4),data=new Float32Array(n*3);
 let material=key.includes('head')?11:key.includes('arm')?13:key.includes('hem')?14:12;
 for(let i=0;i<n;i++){
  let b=i*13;
  for(let a=0;a<3;a++){xyz[i*3+a]=src.getInt16(b+a*2,true)/8192;norm[i*3+a]=src.getInt8(b+6+a)/127;rgb[i*4+a]=src.getUint8(b+9+a)/255}
  rgb[i*4+3]=1;data[i*3]=material;data[i*3+1]=src.getUint8(b+12);
  if(material===12&&data[i*3+1]===4){
    const t=S(.43,.58,xyz[i*3+1]);
    xyz[i*3]*=1.-.483*t;xyz[i*3+2]*=1.-.47*t;
    xyz[i*3+1]-=.029*t;xyz[i*3+2]+=.008*t
  }
 }
 let geo=new T.BufferGeometry();
 for(let [k,buf,size] of [['position',xyz,3],['normal',norm,3],['paint',rgb,4],['info',data,3]])geo.setAttribute(k,new T.BufferAttribute(buf,size))
 geo.setIndex(new T.BufferAttribute(new Uint16Array(bytes.buffer.slice(13*n)),1));geo.computeBoundingSphere()
 ActorGeo.set(key,geo);return geo
}
function personMesh(key,id,coat,skirt){
 let g=actorGeometry(key),b=new T.BufferGeometry();
 for(let a of ['position','normal','info'])b.setAttribute(a,g.attributes[a]);b.setIndex(g.index);
 if(coat){
  let label=[key,coat,skirt].join('/');
  if(!Actors.has(label)){
   let p=g.attributes.paint.clone(),t=g.attributes.info;
   for(let j=0;j<p.count;j++){
    const c=[0xffffff,coat,skirt,0xeac181][t.getY(j)]??0xffffff;
    p.setXYZ(j,p.getX(j)*(c>>16)/255,p.getY(j)*(c>>8&255)/255,p.getZ(j)*(c&255)/255)
   }
   Actors.set(label,p)
  }
  b.setAttribute('paint',Actors.get(label));
 }else b.setAttribute('paint',g.attributes.paint);
 b.setAttribute('who',new T.Uint8BufferAttribute(new Uint8Array(g.attributes.position.count).fill(id),1));
 b.boundingSphere=g.boundingSphere;return b
}
const suits=[];
function piece(parent,key,id,coat=0,skirt=0){
 let g=personMesh(key,id,coat,skirt),m=new T.Mesh(g,pigments);
 let quick=personMesh('shadow_'+key,id,coat,skirt);
 suits.push({m,id,g,quick,key});parent.add(m);return m
}
function equip(fast){
 fitToShot(fast);
 for(let o of spots)o.visible=!fast;
 for(let {m,id,g,quick,key} of suits){
  m.geometry=fast||(!key.startsWith('head')&&cast[id].dist>19.5)?quick:g
 }
}
function identity(id,role,lady){
 const fixed={0:6,1:3,2:9,3:2,4:4,7:7,8:6,22:6,23:2,24:7,25:4,26:1,88:3,89:5,90:9,91:6,92:8,93:0,94:7,95:4,96:1,97:3,98:6,99:0,100:2,101:5,102:9,103:1,104:7,105:4,108:3,109:8,110:2,111:5,112:6,113:7,114:9,115:4,131:6,132:0,134:4,135:5,136:3,137:9,138:5,139:1,140:6,141:3,147:0,148:3,149:4,150:1};
 if(id in fixed)return fixed[id];
 let seq=role==='porter'||role==='oar'||role==='rope'?[3,6,2,9]:lady?[0,1,5,7,8]:role==='merchant'?[4,6,7,9,2]:[2,3,6,9,4];
 return seq[(id+floor(id/3)*2)%seq.length]
}
function isWoman(kind){return [0,1,5,7,8].includes(kind)}
function newActor(c,hat){
 const id=c.id,kind=c.kind,woman=isWoman(kind);
 const pivot=group(c.upper);pivot.position.set(0,id===147?.535:woman?.55:.559,.003);
 const model=maskIndex(id,kind);
 const skull=dressed(pivot,'face'+model,id);
 if(id===147)leadWardrobe(c);
 const aspect=.974+.042*sin(id*3.44),ht=.988+.028*sin(id*1.27);
 if(id!==147)skull.scale.set(aspect*(woman?1.12:1.15),ht*1.09,1.103);
 if(hat&&kind!==4&&!woman&&![2,3].includes(id)){
  let cap=shape(pivot,()=>{
   const straw=[0xd9a154,0xdbb369,0xc7944f,0xb47a3f][id%4];
   const knot=id%3===1?0x88412b:0x543126;
   for(let side of [-1,1]){
    rod([.128*side,.154,-.019],[.105*side,-.028,.014],.004,knot,5,.0035);
    rod([.105*side,-.028,.014],[.038*side,-.084,.07],.0035,knot,5,.0045);
   }
   cyl(0,.144,0,.354,.175,straw,42,.058,4);cyl(0,.14,0,.356,.012,0x78462a,42,.356);cyl(0,.319,0,.061,.018,pine,18);
   for(let k=0;k<28;k++){let a=k*TAU/28;rod([.06*sin(a),.318,.06*cos(a)],[.351*sin(a),.146,.351*cos(a)],.0031,0x946035,4,.002)}
   for(let k=1;k<=6;k++){let dh=k*.023,rad=.354-dh*1.69;
     for(let j=0;j<24;j++){let a=j*TAU/24,b=a+TAU/24;
      rod([rad*sin(a),.145+dh,rad*cos(a)],[rad*sin(b),.145+dh,rad*cos(b)],.002,0xb17c45,3,.002,0,false)
     }}
  });cap.position.y=.036;cap.scale.set(.86,.884,.88)
 }
 c.skull=skull;c.pivot=pivot;
 const warmth=(id===147?.993:id===139?1.017:id===138?.954:.886+.129*(.5+.5*sin(id*6.72)));
 poseRow(id,3,warmth,1+.714*(warmth-1),1+.489*(warmth-1),[147,139,138,109].includes(id)?1+id%2:((c.job==='guest'||woman)&&id%3!==0?2:0));
}
function windowAt(t,a,b,c,d){return S(a,b,t)*(1-S(c,d,t))}
function attend(c,t){
 let a=c.phase,i=c.id,market=c.job==='merchant',onDeck=c.job==='oar'||c.job==='rope',woman=isWoman(c.kind);
 let facing=.102*sin(t*.713+a)+.059*cos(1.4*t+.83*a),pitch=.033*sin(t*1.766+a),roll=.03*cos(t+.426*a),gx=0,gy=0,talk=0;
 let m=(t+a*1.31)%(3.63+.857*sin(i));
 let blink=S(.001,.079,m)*(1-S(.099,.216,m));
 let gaze=.66*sin(.77*t+a)+.245*sin(1.43*t+a);
 gx=.136*Math.tanh(gaze*4.1);
 gy=.14*sin(t*1.23+a);
 if(market){facing+=.326*sin(a+.78*t);pitch+=.04}
 if(onDeck){pitch+=.094;facing+=.146*sin(a+.69*t)}
 if(c.job==='look'){
  let focus=S(13,18,t)*(1-S(26,31,t));
  pitch+=.09;
  if(c.obj.parent===traffic){
   const dz=travel(t)-c.z,desired=atan2(-c.x,dz);
   let interest=focus*(.438+.562*S(-3,7,dz*(c.z>0?1:-1)));
   let delta=desired-c.angle-c.upper.rotation.y;
   let yaw=atan2(sin(delta),cos(delta));
   let y=atan2(c.y+.192,Math.hypot(dz,c.x))-c.upper.rotation.x;
   facing=lerp(facing,max(-.767,min(.767,yaw)),interest);
   pitch=lerp(pitch,max(-.048,min(.571,y)),interest);
   gx=lerp(gx,.293*Math.tanh(yaw*1.74),interest);
   gy=lerp(gy,-.07-.254*min(.8,y),interest)
  }
 }
 if(i===147){
   // 她先看左手里的花，再抬眼招呼。目光先到，头和肩膀随后。
   let meet=windowAt(t,7.41,7.93,8.51,9.56);
   facing=-.434-.211*meet+.247*S(8.22,9.05,t)+.225*windowAt(t,8.19,8.836,9.18,9.756);
   pitch=.064-.186*meet+.031*sin(t*6.93);
   roll=.034+.071*meet;
   gx=-.11+.27*S(8.17,8.99,t);gy=.334*meet-.174;
   talk=windowAt(t,7.64,7.8,8.82,9.03)*(.394+.319*sin(20.2*t)+.085*cos(8.68*t));
   blink=windowAt(t,7.512,7.579,7.621,7.708)+windowAt(t,9.02,9.09,9.13,9.25)
 }
 if(i===139){
   let meet=windowAt(t,7.212,7.97,8.459,9.45);
   let side=.76*S(7.52,8.85,t);
   facing=lerp(facing,-.137-side-c.upper.rotation.y,meet);
   pitch-=.119*meet+.052*windowAt(t,8.06,8.337,8.42,8.69);
   gy+=.24*meet;gx-=.226*meet;roll+=.042*meet;
   blink=windowAt(t,7.493,7.562,7.581,7.675)+windowAt(t,8.62,8.69,8.71,8.81);
 }
 if(i===138){
   let meet=windowAt(t,8.36,9.07,9.625,10.55);
   facing=lerp(facing,-.368-.388*S(9.22,9.79,t)-c.upper.rotation.y,meet);
   pitch-=.087*meet;gx-=.268*meet;gy+=.173*meet;roll-=.057*meet;
 }
 if(i===109){facing+=.626*windowAt(t,7.38,8.08,8.76,9.82);gx+=.26}
 if(i===0||i===1||i===2){
  let working=windowAt(t,15.26,16.86,20.18,21.6)+windowAt(t,27.34,29.11,32.61,33.97);
  if(i===1){facing+=.331-.373*working;pitch-=.399*working;gx+=.211;}
  if(i===2){facing+=.335*working;pitch+=.236*(1-working)}
  if(i===0)pitch-=.212+.081*sin(t*2.64);
 }
 if(i===0||i===1)talk=windowAt(t,15.81,16.116,17.94,18.25)*(.55+.35*cos(16.1*t));
 if(market&&i!==147)talk=.4*max(0,sin(.83*t+a*3))*max(0,.3+.7*cos(18.18*t+a));
 c.pivot.rotation.set(pitch,facing,roll,'YXZ');
 poseRow(i,0,gx,gy,blink,sat(talk))
}

