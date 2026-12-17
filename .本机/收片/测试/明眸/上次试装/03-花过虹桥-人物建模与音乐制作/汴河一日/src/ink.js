'use strict';
// 汴河一日 · 程序造景工具及绘制管线
const T=THREE, {PI,sin,cos,sqrt,pow,abs,max,min,atan2,floor,ceil,round}=Math, TAU=2*PI;
let seed=7382593;
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
const r=(a,b)=>a+rand()*(b-a),choice=a=>a[floor(rand()*a.length)],sat=x=>min(1,max(0,x)),lerp=(a,b,t)=>a+(b-a)*t,S=(a,b,x)=>{let z=sat((x-a)/(b-a));return z*z*(3-2*z)},V=(x,y,z)=>new T.Vector3(x,y,z);
function tint(c,s){return min(255,round((c>>16)*s))*65536+min(255,round(((c>>8)&255)*s))*256+min(255,round((c&255)*s))}
const renderer=new T.WebGLRenderer({canvas:document.querySelector('#view'),antialias:false,alpha:false,powerPreference:'high-performance',preserveDrawingBuffer:false});
const scene=new T.Scene(),cam=new T.PerspectiveCamera(52,16/9,.085,275), mirrorCam=cam.clone();
const sun=V(-.52,.64,-.92).normalize(),lightCam=new T.OrthographicCamera(-41,41,41,-41,1,190);
lightCam.position.copy(sun).multiplyScalar(96);lightCam.lookAt(0,0,0);lightCam.updateMatrixWorld();
function target(w,h,d=true,samples=0){
 let t=new T.WebGLRenderTarget(w,h,{depthBuffer:true,samples});
 if(d)t.depthTexture=new T.DepthTexture(w,h,T.UnsignedIntType);
 return t
}
const shadow=target(3072,3072),reflection=target(800,450,false),film=target(1280,720,true,4);
const atlas=document.createElement('canvas');atlas.width=2048;atlas.height=2048;
const pen=atlas.getContext('2d');let marks={};
const signs=new T.CanvasTexture(atlas);signs.colorSpace=T.NoColorSpace;signs.anisotropy=4;
function label(txt,bg,fg,vert=false){
 let key=[txt,bg,fg,vert].join('/');
 if(marks[key])return marks[key];
 let i=Object.keys(marks).length,x=i%4*512,y=floor(i/4)*128;
 pen.save();pen.translate(x,y);pen.fillStyle=bg;pen.fillRect(0,0,512,128);
 pen.strokeStyle=fg;pen.lineWidth=2.5;pen.strokeRect(8,8,496,112);pen.lineWidth=1;pen.strokeRect(14,14,484,100);
 pen.font='bold 92px "STKaiti","Kaiti SC","Songti SC",serif';pen.textAlign='center';pen.textBaseline='middle';pen.fillStyle=fg;
 [...txt].forEach((t,n)=>{pen.save();pen.translate(36+440*(n+.5)/txt.length,67);if(vert)pen.rotate(-PI/2);pen.fillText(t,0,0);pen.restore()});
 pen.restore();signs.needsUpdate=true;return marks[key]=[x/2048,1-y/2048];
}
const U={tm:{value:0},sun:{value:sun},lm:{value:new T.Matrix4().multiplyMatrices(lightCam.projectionMatrix,lightCam.matrixWorldInverse)},mapD:{value:shadow.depthTexture},paper:{value:signs},mirror:{value:0},boat:{value:0},refl:{value:reflection.texture},res:{value:new T.Vector2(1280,720)}};
function shader(v,f,more={}){return new T.ShaderMaterial({uniforms:U,vertexShader:v,fragmentShader:f,side:T.DoubleSide,...more})}
const common=`
uniform vec3 sun;
uniform mat4 lm;
uniform sampler2D mapD;
uniform float tm,boat,mirror;
uniform vec2 res;
float hash(vec2 p){vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
float fb(vec2 p){return .58*noise(p)+.28*noise(p*2.12+2.)+.14*noise(p*4.3-4.);}
float sunlit(vec3 pos){
 vec3 uv=(lm*vec4(pos,1.)).xyz*.5+.5;
 float edge=max(abs(uv.x-.5),abs(uv.y-.5));
 if(edge>.498)return .84;
 float a=0.;
 vec2 st=uv.xy*3072.-.5, f=fract(st);
 for(int i=-1;i<=2;i++)for(int j=-1;j<=2;j++){
   vec2 q=vec2(i,j);
   float w=min(1.,2.-abs(q.x-f.x))*min(1.,2.-abs(q.y-f.y));
   a+=w*step(uv.z-.00019,texelFetch(mapD,ivec2(floor(st)+q),0).r);
 }
 return mix(a/9.,.84,smoothstep(.45,.498,edge));
}
vec3 mist(vec3 col,vec3 w){
 vec3 dir=w-cameraPosition;float d=length(dir);dir/=max(.01,d);
 float side=pow(max(0.,dot(dir,sun)),4.);
 float haze=max(0.,d-4.)*(.0102+.00369*side)*mix(1.,.73,smoothstep(5.,24.,cameraPosition.y));
 vec3 fog=mix(vec3(.912,.839,.743),vec3(1.113,.866,.576),side);
 return mix(col,fog,1.-exp(-pow(haze,1.44)))+vec3(.18,.093,.025)*side*min(1.,d/48.);
}
`;
// 一人一列，前四行驱动视线与口形、衣摆、袖口与手势、色彩。后四行是左右肘的四元数和位移。
const gestures = new T.DataTexture(new Float32Array(256*8*4),256,8,T.RGBAFormat,T.FloatType);
gestures.minFilter=gestures.magFilter=T.NearestFilter;gestures.needsUpdate=true;U.gestures={value:gestures};
function poseRow(i,row,a,b,c,d){
 let p=gestures.image.data,j=(i+256*row)*4;
 p[j]=a;p[j+1]=b;p[j+2]=c;p[j+3]=d
}
const eyeParams=`
uniform highp sampler2D gestures;
vec4 features(float type){
 return type<.5?vec4(.374,.219,.107,.065):(type<1.5?vec4(.354,.219,.096,.065):vec4(.38,.204,.084,.035));
}
`;
const vert=eyeParams+`
attribute float who;
attribute vec3 formA;
attribute vec3 formB;
attribute vec4 paint;
attribute vec3 info;
varying vec3 w,N,raw,data;
varying vec4 dye;
uniform float tm;
vec3 spin(vec3 p,vec4 q){
 return p+2.*cross(q.xyz,cross(q.xyz,p)+q.w*p);
}
void main(){
 raw=position;
 vec3 point=position;
 vec3 norm=normal;
 if(info.x==11.&&info.z==1.){
  vec4 e=texelFetch(gestures,ivec2(int(who),0),0);
  point+=formA*e.z+formB*e.w;
  if(info.y==19.||info.y==20.){
   float dx=clamp(e.x*3.,-1.,1.)*.0019;
   float dy=clamp(e.y*3.,-1.,1.)*.00188;
   point.xy+=vec2(dx,dy);
   point.z+=-.34*dx*sign(point.x)-.00037*abs(dy)-.0021*smoothstep(.74,.989,e.z);
  }
  raw=point*7.49;
 }else if(info.x==12.&&info.z>1.5){
  if(info.z==2.){
    vec4 a=texelFetch(gestures,ivec2(int(who),2),0);
    point+=formA*a.x+formB*a.y
    ;
  }else{
    point.x+=(.003+.011*sin(3.3*tm+raw.z*7.))*smoothstep(.8,.21,raw.y);
  }
 }else if(info.x==11.){
  float k=info.y;
  if(k>4.5&&k<16.5){
   vec4 show=texelFetch(gestures,ivec2(int(who),0),0);
   float blink=show.z;
   if(k<13.5){
     float tag=mod(k-5.,3.);
     vec4 eye=features(tag);
     float u=clamp(.5+(abs(point.x)-eye.x)/eye.y*.5,.0,1.);
     float arch=pow(max(0.,sin(3.141592*u)),.76);
     float line=.031+(u-.45)*eye.w-arch*eye.z*.36;
     if(k<10.5){
      point.y=mix(point.y,line,blink*.998);
      point.z+=blink*arch*.011;
     }else point.y-=blink*arch*eye.z*.66;
   }else{
     float fade=1.-smoothstep(.012,.25,abs(point.x));
     if(k==14.)point.y+=.031*show.w*fade;
     if(k==15.)point.y-=.087*show.w*fade;
     if(k==16.){
       float base=-.601+pow(abs(point.x)/.222,2.)*.063;
       point.y+=(.061*clamp((point.y-base)*161.,-1.,1.)-.026)*show.w*fade;
     }
   }
  }
 }else if(info.x==14.){
    vec4 g=texelFetch(gestures,ivec2(int(who),1),0);
    float f=1.-smoothstep(.14,.89,point.y);
    // 左右腿各驱动相应一侧的衣料，脚尖所占的空间从褶线向上过渡。
    float leading=mix(g.x,g.y,smoothstep(-.126,.126,point.x));
    float side=sign(point.z)*smoothstep(.024,.168,abs(point.z));
    float swing=abs(g.x-g.y);
    float extra=mix(.026,.065,smoothstep(.0,.404,swing));
    point.x*=1.+.062*f;
    point.z+=f*(.533*leading+(.56*abs(leading)+extra)*side);
    point.z+=f*(.009*cos(18.*position.x+tm*3.4+who)+.021);
    point.y+=f*(.018+.019*sin(g.x*11.+point.x*2.41))+.89*f*point.z*g.z;
    point.y+=g.w*.028*f*abs(sin(leading*8.));
 }else if(info.x==13.){
    int idx=int(who);
    int lr=determinant(mat3(modelMatrix))<0.?0:1;
    vec4 delta=texelFetch(gestures,ivec2(idx,6+lr),0);
    if(delta.w>.5){
     // 两段连续衣袖沿肘窝混合，掌心落在桨柄或肩挑的实际握点上。
     vec4 q=texelFetch(gestures,ivec2(idx,4+lr),0);
     vec3 E=vec3(.07,-.228,.088);
     float w=smoothstep(-.102,.113,dot(point-E,vec3(.06,-.481,.81)));
     q=normalize(mix(vec4(.0,.0,.0,1.),q,w));
     point=E+spin(point-E,q)+delta.xyz*w;
     norm=spin(norm,q);
    }else{
     vec4 g=texelFetch(gestures,ivec2(idx,2),0);
     float curl=lr==0?g.x:g.y;
     vec2 elbow=vec2(-.249,.047);
     float weight=smoothstep(.081,.371,.01-point.y+point.z*.317);
     float phi=curl*weight;
     mat2 bend=mat2(cos(phi),sin(phi),-sin(phi),cos(phi));
     point.yz=elbow+bend*(point.yz-elbow);
     norm.yz=bend*norm.yz;
    }
 }
 vec4 p=modelMatrix*vec4(point,1.);
 if(info.x==5.){p.x+=.116*sin(tm*1.359+p.z*.785+p.x*.731+p.y*.674);p.z+=.071*cos(tm*1.74+p.x*.67+p.z*.419+p.y*.431);}
 if(info.x==8.){
  float wind=fract(info.y*4.);
  float move=.177*wind*sin(tm*3.61+p.y*2.83+position.x*1.97);
  p.x+=sign(position.x)*move;p.y+=.034*cos(p.z*4.37+tm*2.3)*wind;
 }
 if(info.x==18.)p.x+=.18*(position.z/2.1)*sin(4.086*tm+position.z*3.248+position.y);
 w=p.xyz;dye=paint;data=info;if(info.x>=11.&&info.x<=14.)data.z=who;N=mat3(modelMatrix)*norm;
 gl_Position=projectionMatrix*viewMatrix*p;
}`;
const pigments=shader(vert,common+eyeParams+`
varying vec3 w,N,raw,data;
varying vec4 dye;
uniform sampler2D paper;
void main(){
 if(mirror>.5&&w.y<.0)discard;
 vec3 n=normalize(N),v=normalize(cameraPosition-w);
 if(dot(n,v)<0.)n=-n;
 vec3 al=dye.rgb;float mat=data.x;
 if(mat==7.||mat==8.)al=texture2D(paper,data.yz).rgb;
 float diffuse=dot(n,sun);
 float a=clamp(.3+diffuse*.8,0.,1.);
 float shade=sunlit(w+n*.033);
 float ao=dye.a;
 float grain=0.;
 vec2 pos=vec2(raw.x+raw.z,raw.y+.21*raw.z);
 if(mat==1.){
   vec2 g=data.yz;
   grain=.087*(noise(g*vec2(1.,38.)+.4*noise(g*5.))-.5)+.065*(noise(g*vec2(.6,4.))-.5);
 }else if(mat==2.){
   vec2 g=data.yz;
   float h=fract(g.y*4.8);
   grain=.086*cos(g.x*6.283)+.084*(h-.6)-.086*(1.-smoothstep(0.,.1,h));
   grain+=.064*(hash(floor(g*vec2(1.,4.8)))-.5);
 }else if(mat==3.){
   grain=.14*(fb(pos*2.5)-.5)+.12*(noise(pos*35.)-.5);
 }else if(mat==4.){
   grain=.07*(noise(data.yz*48.)-.5)-.08*pow(abs(cos(29.*data.z)),8.);
 }else if(mat==5.){a=max(a,.44);ao*=1.06;}
 else if(mat==9.){grain=.07*(fb(raw.xz*1.4)-.5)+.065*(noise(raw.xz*47.)-.5);}
 al*=1.+grain;
 vec3 amb=mix(vec3(.475,.542,.646),vec3(.68,.744,.822),.5+.5*n.y);
 vec3 direct=vec3(.831,.62,.339)*a;
 vec3 color=al*(amb+direct*shade)*ao;
 color+=vec3(.08,.045,.025)*max(.0,-n.y)*ao;
 float rim=pow(1.-max(0.,dot(n,v)),3.);
 float spec=pow(max(0.,dot(normalize(v+sun),n)),20.);
 color+=vec3(1.,.77,.48)*shade*(rim*max(0.,diffuse)*.23+spec*(mat==9.?.285:mat==2.?.15:.057));
 if(mat>=11.&&mat<=14.){
  int idx=int(data.z+.5);
  vec4 dyes=texelFetch(gestures,ivec2(idx,3),0);
  bool skin=(data.y==4.);
  float front=clamp(.5+.5*dot(n,normalize(vec3(-.36,.69,.68))),.0,1.);
  float soft=smoothstep(-.43,1.,diffuse);
  vec3 bounce=vec3(.486,.485,.519)+vec3(.373,.384,.41)*front+vec3(.093,.081,.079)*n.y;
  bounce+=vec3(.116,.078,.063)*(.5+.5*dot(v,n));
  if(mat==11.&&data.y>4.5&&data.y<7.5){
   vec4 iris=texelFetch(gestures,ivec2(idx,0),0);
   vec4 e=features(data.y-5.);
   vec2 p=vec2(raw.x-sign(raw.x)*(e.x-.018),raw.y-.053);
   p-=vec2(iris.x*.057,iris.y*.037);
   p.y*=.965;
   float radius=e.z*.979,dist=length(p)/radius;
   vec2 q=p/radius;
   vec3 pupil=mix(vec3(.113,.068,.083),vec3(.635,.302,.132),smoothstep(.48,-.95,q.y));
   pupil*=1.+.114*sin(23.*atan(q.x,q.y));
   pupil=mix(pupil,vec3(.077,.037,.063),max(1.-smoothstep(.477,.631,dist),smoothstep(.78,.977,dist)));
   vec3 white=vec3(1.,.951,.87)*(.976-.259*smoothstep(.052,.116,raw.y)-.152*smoothstep(.61,1.,abs(abs(raw.x)-e.x)/e.y));
   al=mix(pupil,white,smoothstep(.978,1.042,dist));
   al+=vec3(1.13,1.05,.92)*((1.-smoothstep(.118,.224,length(q-vec2(-.283,.307))))+.61*(1.-smoothstep(.066,.11,length(q-vec2(.302,-.314)))));
   al=mix(al,vec3(.15,.071,.071),smoothstep(.5,.979,iris.z));
   bounce=mix(bounce,vec3(1.04,.994,.962),.77);
  }
  if(skin){
   al*=dyes.xyz;
   bounce+=vec3(.077,.053,.035)*pow(1.-max(.0,dot(n,v)),2.);
   if(mat==11.)al*=.774+.226*smoothstep(-1.182,-.873,raw.y);
   else if(mat==12.){
     al*=1.-(idx==147?.071:.24)*smoothstep(.457,.537,raw.y);
     if(idx==147)al*=vec3(1.062,1.111,1.067);
   }
  }
  if(mat>=12.&&data.y>0.5&&data.y<2.5){
    vec2 cloth=vec2(raw.x+raw.z*.74,raw.y+raw.z*.2);
    vec2 uv=mat==14.?vec2(.31*atan(raw.x,raw.z),raw.y):cloth;
    vec2 fine=uv*213.;
    float px=length(fwidth(fine));
    float warp=(cos(fine.x*2.9)+.76*sin(fine.y*3.31))*smoothstep(4.,.21,px);
    float pattern=0.;
    if(dyes.w>.5) {
     vec2 cell=uv*vec2(15.3,13.);
     cell.x+=.5*mod(floor(cell.y),2.);
     vec2 center=fract(cell)-.5;
     float a=atan(center.x,center.y),r=length(center);
     float lobes=cos(a*(dyes.w<1.5?5.:6.));
     pattern=(smoothstep(.051,.012,abs(r-.21-.087*lobes))*.56+smoothstep(.078,.027,r))*(1.-smoothstep(.131,.50,length(fwidth(cell))));
     if(dyes.w>2.5)pattern*=.14;
    }
    al=al*(1.+.032*warp+.036*(noise(uv*67.)-.5))+vec3(.215,.148,.081)*pattern;
    al+=vec3(.056,.041,.027)*rim;
  }
  float shoulder=smoothstep(-.12,.26,raw.y);
  if(mat==12.)bounce*=.82+.18*shoulder;
  if(mat==13.)bounce*=.91+.1*smoothstep(-.4,.0,raw.y);
  if(mat==14.)bounce*=.87+.13*smoothstep(.15,.81,raw.y);
  color=al*(bounce+vec3(.442,.304,.17)*shade*soft);
  color+=vec3(.055,.031,.004)*smoothstep(-.337,.775,diffuse)*smoothstep(.27,.87,n.y+.46)*(.22+rim)*(.56+.44*shade);
  color+=vec3(.97,.759,.49)*rim*(.023+shade*soft*.36);
  if(mat==11.){
   if(data.y==20.)color=al*vec3(1.51,1.52,1.56);
   if(data.y==19.)color=al*.925+vec3(.036,.02,.011)*pow(max(.0,dot(n,normalize(v+vec3(-.37,.36,.38)))),33.);
   if(skin){
    float wrap=smoothstep(-.61,.89,dot(n,normalize(vec3(.56,.5,.63))));
    color=al*(vec3(.783,.759,.774)+.263*front+.074*wrap+vec3(.302,.232,.123)*shade*soft);
    color+=vec3(.133,.081,.04)*rim*soft;
    float jaw=(1.-smoothstep(-.13,.127,raw.y-.059*raw.z))*(1.-smoothstep(.236,.69,raw.z));
    float sideLight=smoothstep(-.83,.12,n.y)*.104;
    color*=1.-jaw*(.227-sideLight);
    color*=1.-.101*(1.-smoothstep(-.89,-.27,n.y));
    float cheek=1.-smoothstep(.056,.239,length(vec2(abs(raw.x)-.309,raw.y-.164)));
    color+=vec3(.018,-.003,-.004)*cheek;
    float fine=1.-smoothstep(.015,.048,length(fwidth(raw)));
    color+=vec3(.012,.011,.009)*(noise(raw.xy*412.+raw.z*39.)-.46)*fine;
   }
   color+=vec3(.088,.056,.036)*pow(max(0.,dot(n,normalize(normalize(vec3(-.37,.61,.79))+v))),47.)*step(.46,al.r);
   if(data.y==17.){
     float fibre=sin(101.*atan(raw.x,raw.z)+raw.y*8.)*.012;
     color+=fibre+vec3(.083,.066,.065)*pow(max(0.,dot(n,normalize(v+vec3(.38,.82,.31)))),13.);
     color+=shade*vec3(.37,.236,.13)*smoothstep(.372,.98,diffuse)*rim;
   }
   if(skin){
     float contour=smoothstep(.47,.96,abs(raw.x))*.19;
     color=mix(color,color*vec3(.932,.829,.766),contour);
   }
  }
 }
 if(mat==15.){
  float wax=.5+.5*dot(n,normalize(vec3(.07,.86,.61)));
  color=al*(vec3(.658,.657,.693)+wax*vec3(.323,.277,.19)+shade*vec3(.359,.212,.138)*max(.23,diffuse));
  color+=vec3(.15,.082,.039)*rim+.058*vec3(1.,.91,.822)*pow(wax,14.);
 }
 if(mat==16.){
  color=al*(vec3(.812,.801,.793)+.179*abs(diffuse))+.032*vec3(.932,.727,.413);
 }
 if(mat==17.){
   float t=smoothstep(.848,.99,data.z);
   float base=pow(abs(cos(data.y*3.14159)),16.);
   float thread=sin(168.*data.y)*cos(88.*data.z)*.027;
   color*=1.+thread-.169*base-.056*t;
   color+=vec3(.069,.037,.023)*(.5+.5*abs(sin(13.*data.z)))*(.40+.60*shade);
 }
 if(mat==8.)color=al*(vec3(.856,.811,.823)+vec3(.284,.201,.097)*shade*max(.27,diffuse));
 if(mat==18.)color=al*(vec3(.847,.809,.742)+vec3(.446,.38,.279)*shade);
 if(mat==6.)color=al*(1.143+.217*diffuse)+vec3(.33,.245,.043)*pow(abs(dot(n,v)),4.);
 if(mat==9.){
   float wet=smoothstep(.48,.62,fb(raw.xz*.63));
   color=mix(color,color*.77+vec3(.092,.109,.13)*rim*(.72+.5*shade),wet);
 }
 if(mat==5.)color+=vec3(.063,.07,.012)*(noise(raw.xz*5.)-.5);
 if(mat==5.){
  vec3 leafLight=vec3(.152,.128,.024)*shade*(1.-max(.0,dot(n,v)));
  leafLight+=vec3(.113,.086,.019)*pow(max(.0,dot(normalize(w-cameraPosition),sun)),4.)*shade;
  color+=leafLight;
  color=mix(color,color*vec3(.861,.979,1.139),.44*(1.-shade));
 }
 color*=.68+.32*smoothstep(-.2,.68,w.y);
 gl_FragColor=vec4(mist(color,w),1.);
}`);
const depthMat=shader(vert,'void main(){gl_FragColor=vec4(1.);}',{colorWrite:false});
for(let m of [pigments,depthMat]){m.defaultAttributeValues.who=[0];m.defaultAttributeValues.formA=[0,0,0];m.defaultAttributeValues.formB=[0,0,0]}
let bucket=null,stack=[],mat=new T.Matrix4();
function frame(x,y,z,turn,fn,rz=0,rx=0,s=1){
 stack.push(mat);let m=new T.Matrix4().makeRotationFromEuler(new T.Euler(rx,turn,rz,'YZX'));m.setPosition(x,y,z);if(s!==1)m.scale(V(s,s,s));mat=mat.clone().multiply(m);fn();mat=stack.pop()
}
function shape(parent,fn,transform=null){
 let old=bucket,save=mat;mat=new T.Matrix4();
 bucket={p:[],n:[],c:[],u:[],idx:[]};fn();let g=new T.BufferGeometry();
 for(let [a,b,l] of [['position','p',3],['normal','n',3],['paint','c',4],['info','u',3]])g.setAttribute(a,new T.Float32BufferAttribute(bucket[b],l));
 g.setIndex(bucket.idx);g.computeBoundingSphere();
 let obj=new T.Mesh(g,pigments);parent.add(obj);
 bucket=old;mat=save;if(transform)transform(obj);return obj
}
function face(P,c,k=0,uv=null,shade=1){
 let B=bucket,j=B.p.length/3,M=mat.elements;
 let ax=P[1][0]-P[0][0],ay=P[1][1]-P[0][1],az=P[1][2]-P[0][2],bx=P[2][0]-P[0][0],by=P[2][1]-P[0][1],bz=P[2][2]-P[0][2];
 let x=ay*bz-az*by,y=az*bx-ax*bz,z=ax*by-ay*bx,inv=1/(sqrt(x*x+y*y+z*z)||1);
 let nx=(M[0]*x+M[4]*y+M[8]*z)*inv,ny=(M[1]*x+M[5]*y+M[9]*z)*inv,nz=(M[2]*x+M[6]*y+M[10]*z)*inv;
 let R=(c>>16)/255,G=((c>>8)&255)/255,b=(c&255)/255;
 for(let i=0;i<P.length;i++){
  let [x,y,z]=P[i];B.p.push(M[0]*x+M[4]*y+M[8]*z+M[12],M[1]*x+M[5]*y+M[9]*z+M[13],M[2]*x+M[6]*y+M[10]*z+M[14]);
  B.n.push(nx,ny,nz);B.c.push(R,G,b,typeof shade==='number'?shade:shade[i]);
  B.u.push(k,uv?uv[i*2]:x+z,uv?uv[i*2+1]:y+.2*z)
 }
 B.idx.push(j,j+1,j+2);if(P.length>3)B.idx.push(j,j+2,j+3)
}
function box(x,y,z,a,b,d,c,k=1,ao=1){
 let X=x+a/2,Y=y+b/2,Z=z+d/2;x-=a/2;y-=b/2;z-=d/2;
 let u=[0,0,a,0,a,b,0,b],v=[0,0,d,0,d,b,0,b],w=a>d?[0,0,a,0,a,d,0,d]:[0,0,0,a,d,a,d,0];
 face([[x,y,z],[X,y,z],[X,Y,z],[x,Y,z]],c,k,u,ao);face([[x,y,Z],[X,y,Z],[X,Y,Z],[x,Y,Z]],c,k,u,ao);
 face([[x,y,z],[x,y,Z],[x,Y,Z],[x,Y,z]],c,k,v,ao);face([[X,y,z],[X,y,Z],[X,Y,Z],[X,Y,z]],c,k,v,ao);
 face([[x,Y,z],[X,Y,z],[X,Y,Z],[x,Y,Z]],c,k,w,ao);
 if(k!==9)face([[x,y,z],[X,y,z],[X,y,Z],[x,y,Z]],c,k,w,ao);
}
function rod(A,B,r1,c,n=6,r2=r1,k=1,caps=true){
 let a=V(...A),b=V(...B),axis=b.clone().sub(a),len=axis.length();if(!len)return;
 axis.normalize();let u=V(0,0,1);if(abs(axis.z)>.96)u=V(0,1,0);u.cross(axis).normalize();let v=axis.clone().cross(u);
 function pt(i,h){let t=TAU*i/n,f=h?r2:r1;return(h?b:a).clone().addScaledVector(u,f*cos(t)).addScaledVector(v,f*sin(t)).toArray()}
 let p=pt(0,0),q=pt(0,1),prev=p,prevQ=q;
 for(let i=1;i<=n;i++){let P=pt(i,0),Q=pt(i,1);
 face([prev,prevQ,Q,P],c,k,[0,0,len,0,len,r1,0,r1]);
 if(caps&&i>1&&i<n){face([p,prev,P],c,k);if(r2>.0001)face([q,prevQ,Q],c,k)}
 prev=P;prevQ=Q}
}
function cyl(x,y,z,a,b,c,n=8,t=a,k=0){rod([x,y,z],[x,y+b,z],a,c,n,t,k)}
function oval(x,y,z,rx,ry,rz,c,n=7,m=4,k=0){
 function p(i,j){let a=TAU*i/n,b=PI*(j/m-.5);return [x+rx*cos(a)*cos(b),y+ry*sin(b),z+rz*sin(a)*cos(b)]}
 for(let j=0;j<m;j++)for(let i=0;i<n;i++){
 let a=p(i,j),b=p(i+1,j),C=p(i+1,j+1),d=p(i,j+1);face(j===0?[a,C,d]:j===m-1?[a,b,C]:[a,b,C,d],c,k,null,.88+.12*j/m)}
}
function board(x,y,z,a,b,txt,bg='#34201a',fg='#ffdc8a',vert=false,wave=false){
 let [u,v]=label(txt,bg,fg,vert),U=u+.25,V=v-.0625;
 if(wave&&vert){
  let pt=(s,t)=>[x+a*(s-.5),y+b*(.5-t),z+.043*sin(t*5.7+s*4.91)];
  let tx=t=>u+.0004+.2492*t;
  for(let j=0;j<15;j++){
   let y=j/15,Y=(j+1)/15;
   face([pt(0,Y),pt(1,Y),pt(1,y),pt(0,y)],0xffffff,8,[tx(Y),V,tx(Y),v,tx(y),v,tx(y),V]);
  }
  return;
 }
 face([[x-a/2,y-b/2,z],[x+a/2,y-b/2,z],[x+a/2,y+b/2,z],[x-a/2,y+b/2,z]],0xffffff,wave?8:7,vert?[U,V,U,v,u,v,u,V]:[u,V,U,V,U,v,u,v]);
}
function group(p){let o=new T.Group();p.add(o);return o}
const town=group(scene),traffic=group(scene);

