'use strict';
// 烘焙自 Blender 工程。脸的位移来自眼睑和启唇形态键，袖子和花蕊用同组模拟动作的三个姿态。
const faceTemplates=new Map(), facesOnScene=[];
function castPart(code){
 if(faceTemplates.has(code))return faceTemplates.get(code);
 const [n,buffer]=window.SONG_CAST[code],s=atob(buffer),bytes=new Uint8Array(s.length);
 for(let j=0;j<s.length;j++)bytes[j]=s.charCodeAt(j);
 const view=new DataView(bytes.buffer);
 const p=new Float32Array(3*n),a=new Float32Array(3*n),b=new Float32Array(3*n),norm=new Float32Array(3*n),rgb=new Float32Array(4*n),kind=new Float32Array(3*n);
 const isFace=code.startsWith('face'),d=isFace?11000:290;
 for(let j=0;j<n;j++){
  const i=20*j;
  for(let k=0;k<3;k++){
   p[3*j+k]=view.getInt16(i+2*k,true)/16384;
   norm[3*j+k]=view.getInt8(i+6+k)/127;
   rgb[4*j+k]=view.getUint8(i+9+k)/255;
   a[3*j+k]=view.getInt8(i+13+k)/d;b[3*j+k]=view.getInt8(i+16+k)/d
  }
  rgb[4*j+3]=1;
  kind[3*j]=isFace?11:12;kind[3*j+1]=view.getUint8(i+12);
  kind[3*j+2]=isFace?1:code.startsWith('body')?2:3
 }
 const geom=new T.BufferGeometry();
 for(let [prop,arr,k] of [['position',p,3],['normal',norm,3],['info',kind,3],['paint',rgb,4],['formA',a,3],['formB',b,3]])geom.setAttribute(prop,new T.BufferAttribute(arr,k));
 const array=n<=65535?Uint16Array:Uint32Array;
 geom.setIndex(new T.BufferAttribute(new array(bytes.buffer,20*n),1));
 geom.computeBoundingSphere();geom.boundingSphere.radius+=isFace?.009:.423;
 faceTemplates.set(code,geom);
 return geom
}
function dressed(parent,code,id,isFace=true){
 function make(lod){
  const org=castPart(code+'_'+lod),g=new T.BufferGeometry();
  for(let k in org.attributes)g.setAttribute(k,org.attributes[k]);
  g.setAttribute('who',new T.Uint8BufferAttribute(new Uint8Array(org.attributes.position.count).fill(id),1));
  g.setIndex(org.index);g.boundingSphere=org.boundingSphere;return g
 }
 const low=make(2),mid=isFace?make(1):low,high=make(0);
 const m=new T.Mesh(high,pigments);
 facesOnScene.push({id,m,low,mid,high,isFace,mode:0});parent.add(m);return m
}
function fitToShot(fast){
 for(let o of facesOnScene){
   const c=cast[o.id],dist=c.dist,q=c.id===147||c.id===138||c.id===139;
   if(fast)o.m.geometry=o.low;
   else{
    if(o.mode===0&&dist>4.17)o.mode=1;
    if(o.mode<=1&&dist>(q?14.2:9.65))o.mode=2;
    if(o.mode===2&&dist<(q?13.6:9.14))o.mode=1;
    if(o.mode===1&&dist<3.92)o.mode=0;
    o.m.geometry=!o.isFace||o.mode===0?o.high:o.mode===1?o.mid:o.low
   }
 }
}
function leadWardrobe(c){
 c.coat.visible=c.hem.visible=false;
 for(let a of c.arms)a.visible=false;
 for(let a of c.legs){a.visible=a.userData.shin.visible=a.userData.thigh.visible=false}
 c.dress=dressed(c.obj,'hem',c.id,false);
 c.jacket=dressed(c.upper,'body',c.id,false)
}
function maskIndex(id,k){
 return ({147:0,139:2,138:1,109:0,150:1})[id]??([0,1,5,7,8].includes(k)?({0:0,1:1,5:1,7:2,8:0})[k]:3)
}
