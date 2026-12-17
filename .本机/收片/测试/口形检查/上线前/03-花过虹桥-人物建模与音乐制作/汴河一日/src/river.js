'use strict';
// 天光、层峦、水面反射及墨线
const sky=new T.Mesh(new T.SphereGeometry(207,40,24),shader(`
varying vec3 ray;
void main(){ray=position;gl_Position=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.);}
`,common+`
varying vec3 ray;
void main(){
 vec3 d=normalize(ray);
 float h=d.y+.00089*cameraPosition.y;
 vec3 low=normalize(vec3(sun.x,.255,sun.z));
 float sunD=length(d-low);
 vec2 bearing=normalize(d.xz);
 vec2 st=d.xz/max(.159,h+.146)*vec2(3.18,4.483)+vec2(tm*.003,.013*tm);
 st=vec2(.967*st.x-.256*st.y,.256*st.x+.967*st.y);
 st+=vec2(.861,.647)*fb(st*.771+3.491);
 float nuage=.724*fb(st)+.276*fb(st*vec2(.861,1.193)+.431);
 vec3 c=mix(vec3(1.013,.847,.643),vec3(.351,.583,.707),smoothstep(-.053,.564,h));
 float puffs=smoothstep(.248,.711,nuage)*smoothstep(.082,.3,h);
 c=mix(c,vec3(1.,.911,.773)+vec3(.081,.068,.047)*sin(6.47*nuage),puffs*.553);
 c+=vec3(.393,.217,.067)*exp(-2.833*sunD)+vec3(.514,.387,.213)*exp(-15.*sunD);
 c+=.554*(1.-smoothstep(.024,.028,sunD));
 // 远汀、烟岚和云带由视线方向生成，可完整回望。
 float sunAir=exp(-2.8*sunD);
 float wash=fb(bearing*vec2(7.,11.)+vec2(2.,h*63.)-tm*.002);
 float ridge=fb(bearing*14.+vec2(.73,3.6));
 for(int i=0;i<5;i++){
 float j=float(i);
 vec2 path=bearing*(3.08+j*.052)+vec2(.935*j,1.72*j);
 float y=.216-j*.0321-.132*fb(path)-.041*fb(path*4.09+1.47)-.022*fb(path*14.1+.64);
 y+=.013*(ridge-.5)-.018*sunAir;
 float depth=smoothstep(y-.059-.029*wash,y-.001,h);
 float op=(1.-smoothstep(y-.002,y+.002,h))*(.282+.064*j)*depth;
 vec3 rock=mix(vec3(.616,.688,.687),vec3(.175,.368,.395),j/4.)+vec3(.283,.17,.063)*sunAir;
 rock+=vec3(.081,.073,.062)*(fb(bearing*53.+vec2(h*13.7,j*7.))-.5);
 c=mix(c,rock,op);
 float cloud=.21*(1.-smoothstep(.0,.034,abs(h-y+.041*wash+.016)))*smoothstep(.36,.66,wash)*(.66+.09*j);
 c=mix(c,vec3(1.,.921,.806),cloud);
 }
 c+=vec3(.056,.051,.036)*wash*exp(-abs(h)*12.);
 vec3 high=max(vec3(.0),c-.838);
 c=min(vec3(.838),c)+.169*(1.-exp(-high*5.98));
 c+=vec3(.088,.059,.021)*exp(-9.*sunD);
 gl_FragColor=vec4(c,1.);
}`,{depthWrite:false}));
sky.frustumCulled=false;sky.renderOrder=2;scene.add(sky);
const river=new T.Mesh(new T.PlaneGeometry(37,356),shader(`
varying vec3 w;
void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}
`,common+`
uniform sampler2D refl;
varying vec3 w;
float ripples(vec2 p){
 float h=noise(p*vec2(.92,3.6)+vec2(.15,1.03)*tm);
 h+=.52*noise(p*vec2(2.26,7.36)-vec2(1.72,1.06)*tm);
 h+=.31*noise(p*vec2(5.3,15.3)+vec2(.45,3.3)*tm);
 return h;
}
void main(){
 vec2 p=w.xz;float t=tm;
 vec3 ray=cameraPosition-w;
 float dist=length(ray);vec3 v=ray/dist;
 vec2 uv=gl_FragCoord.xy/res;
 float light=sunlit(w);
 float h=ripples(p);
 vec2 drop=(p*1.37);
 float id=hash(floor(drop));
 float life=fract(t*.97+id*10.);
 vec2 center=vec2(.311+.45*id,.293+.413*fract(id*30.1));
 float radius=length(fract(drop)-center);
 float ring=sin((radius-life*.28)*157.)*exp(-abs(radius-life*.28)*73.)*(1.-life)*step(.6,id);
 vec2 slope=vec2(h-ripples(p+vec2(.075,0)),h-ripples(p+vec2(0,.052)));
 slope+=ring*.37; float flow=p.y-boat;
 float aft=flow+7.6;
 float bow=abs(p.x)-min(1.93,1.+max(0.,aft)*.28);
 float vwave=abs(p.x)-1.62-max(0.,aft)*.185;
 float line=abs(sin(vwave*5.72+1.96*h+.36*t));
 float wake=exp(-abs(vwave)*1.27)*smoothstep(-.4,3.,aft)*line;
 float foam=exp(-abs(bow+.3*h-.22)*6.)*smoothstep(-.6,1.,aft)*(1.-smoothstep(12.,19.,aft));
 float twirl=(1.-smoothstep(1.4,3.1,abs(p.x)))*smoothstep(6.,9.,flow);
 float wash=(wake+twirl*.8)*(1.-smoothstep(8.,26.,flow));
 float strip=smoothstep(.742,1.48,h+wash*.46);
 slope.y+=.27*wake*sign(vwave);
 vec2 dv=slope*vec2(.076,.146)*(.6+wash)*mix(1.,.45,smoothstep(20.,60.,dist));
 vec3 mirrorC=texture2D(refl,clamp(uv+dv,.002,.998)).rgb;
 vec3 n=normalize(vec3(slope.x*.7,1.,slope.y*.55));
 float spec=pow(max(0.,dot(n,normalize(v+normalize(vec3(sun.x,.41,sun.z))))),174.);
 float fresnel=pow(1.-max(0.,dot(v,n)),2.);
 vec3 body=mix(vec3(.061,.15,.182),vec3(.113,.38,.391),light)+vec3(.103,.105,.052)*noise(p*.24);
 float silk=pow(max(0.,dot(normalize(vec3(-v.x,.0,-v.z)),normalize(vec3(sun.x,0.,sun.z)))),6.);
 vec3 b=mix(body,mirrorC*vec3(.937,.978,.982),.392+.417*fresnel);
 b+=light*silk*vec3(.226,.142,.037)*(.768+slope.y);
 b+=vec3(1.,.84,.55)*(spec*.867+.028*strip+pow(strip,9.)*.147)*light;
 b+=vec3(.79,.844,.727)*(strip*wash*.49+foam*(.39+.44*strip))*(.56+.44*light);
 b+=vec3(.745,.782,.61)*max(.0,ring)*.66*light; b*=.73+.27*smoothstep(.12,.98,max(abs(p.x)-1.54,abs(flow)-7.1));
 float gap=length(w.xz-cameraPosition.xz);
 vec3 glare=vec3(1.,.824,.51)*pow(max(.0,spec),.43)*(.133+.32*strip)*silk*light;
 b+=glare;
 b=min(vec3(.796),b)+.217*(1.-exp(-4.833*max(vec3(0.),b-.796)));
 gl_FragColor=vec4(mist(b,w),1.);
}`));
river.rotation.x=-PI/2;river.renderOrder=1;scene.add(river);
const screen=new T.Scene(),eye2D=new T.OrthographicCamera(-1,1,1,-1,0,1);
Object.assign(U,{origin:{value:cam.position},inverseVP:{value:new T.Matrix4()},vp:{value:new T.Matrix4()},shadowPV:U.lm,time:U.tm,film:{value:film.texture},depth:{value:film.depthTexture},sunpos:{value:new T.Vector3()},fade:{value:1},irisFocus:{value:0}});
const pass=new T.Mesh(new T.PlaneGeometry(2,2),shader(`
varying vec2 q;void main(){q=uv;gl_Position=vec4(position.xy,0.,1.);}
`,`
uniform sampler2D film,depth,mapD;
uniform mat4 vp,inverseVP,shadowPV;
uniform vec3 origin;
uniform float time;
uniform float fade;
uniform float irisFocus;
uniform vec2 res;
uniform vec3 sunpos;
varying vec2 q;
float co(vec2 p){return .085/(1.000309-texture2D(depth,p).r);}
float grain(vec2 p){return fract(52.982*fract(.06711056*p.x+.00583715*p.y));}
float noise2(vec2 p){
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(grain(i),grain(i+vec2(1.,0.)),f.x),mix(grain(i+vec2(.0,1.)),grain(i+1.),f.x),f.y);
}
float fb2(vec2 p){return .546*noise2(p)+.29*noise2(p*2.1+4.)+.164*noise2(p*4.7-1.);}
// 水洼中反射沿街行人及檐影。只在岸街石板的实际高度求交。
vec3 wetStreet(vec3 color,vec3 point,vec3 v,vec3 eye){
 vec2 p=point.xz;
 float speck=fb2(p*vec2(.533,.936)+.163)+.105*(noise2(p*5.2)-.5);
 float sheet=smoothstep(.523,.607,speck);
 float varnish=smoothstep(.329,.689,speck);
 if(sheet+varnish<.01)return color;
 vec3 dir=reflect(v,vec3(.0,1.,.0));
 vec3 tint=mix(vec3(.481,.564,.618),vec3(.981,.793,.578),pow(max(.0,dot(dir,normalize(vec3(-.52,.29,-.92)))),5.));
 vec2 drop=(p*1.215);
 float seed=grain(floor(drop));
 float life=fract(time*.944+seed*8.);
 float radius=length(fract(drop)-.5);
 float ring=sin((radius-life*.246)*146.)*exp(-abs(radius-life*.246)*66.)*(1.-life)*step(.728,seed);
 float distortion=noise2(p*19.)-.5;
 dir+=.012*vec3(distortion,ring,.018*distortion);
 float stepLen=.081;
 float delta=0.;
 vec3 mirror=tint;
 vec4 p0=vp*vec4(point,1.);
 vec4 change=vp*vec4(dir,0.);
 for(int j=0;j<17;j++){
   delta+=stepLen;
   stepLen*=1.205;
   vec4 next=p0+change*delta;
   vec2 nd=next.xy/next.w*.5+.5;
   if(nd.x<.002||nd.x>.998||nd.y<.002||nd.y>.998)break;
   float edge=next.w-co(nd);
   if(edge>.002&&edge<stepLen*2.33+.099){
    // 接触处沿反射线回溯，避免色带。
    float u=delta-stepLen,v=delta;
    for(int i=0;i<3;i++){
     float t=.5*(u+v);
     vec4 hit=p0+change*t;
     vec2 samplePoint=hit.xy/hit.w*.5+.5;
     if(hit.w>co(samplePoint)){v=t;nd=samplePoint;}else u=t;
    }
    vec3 pixel=texture2D(film,nd).rgb;
    mirror=mix(tint,pixel,.91);
    break;
   }
 }
 float strength=(.107*varnish+.204*sheet)*(.61+.39*pow(1.-abs(v.y),2.));
 return mix(color*(1.-.106*varnish),mirror,strength)+vec3(.239,.186,.109)*sheet*ring;
}
vec3 diffuseAir(vec3 color,vec3 w,vec3 viewDir,float dist){
 float lum=pow(max(.0,dot(viewDir,normalize(vec3(-.52,.302,-.92)))),5.);
 if(lum<.042)return color;
 float lengthRay=min(dist,61.);
 vec4 a=shadowPV*vec4(origin,1.);
 vec4 b=shadowPV*vec4(viewDir*lengthRay,0.);
 float lit=.0,count=.0;
 float j=grain(gl_FragCoord.xy);
 for(int i=0;i<17;i++){
  float t=(float(i)+j)/17.;
  vec3 pos=.5*(a.xyz+t*b.xyz)+.5;
  if(pos.x<.0||pos.y<.0||pos.x>=1.||pos.y>=1.)continue;
  float sun=step(pos.z-.00039,texture2D(mapD,pos.xy).x);
  float weight=exp(-.079*max(.0,origin.y+t*lengthRay*viewDir.y));
  count+=weight;lit+=sun*weight;
 }
 float fog=(1.-exp(-.043*lengthRay))*lum*(lit/17.);
 vec3 warm=vec3(1.,.711,.349);
 return color*(1.-.11*fog)+.32*warm*fog;
}

void main(){
 vec2 d=1./res;
 vec3 color=texture2D(film,q).rgb;
 float z=co(q);
 if(irisFocus>.0){
  // 大光圈只用于花摊的特写。颜色累积时剔除焦内的异层像素，避免人物边缘渗色。
  float size=min(.018,abs(1.-irisFocus/max(.01,z))*.024);
  float defocus=smoothstep(.00071,.0042,size);
  if(defocus>.0){
   vec3 sum=color*color;
   float total=1.;
   for(int i=0;i<42;i++){
    float a=2.399963*float(i)+.133*floor(2.*q.x);
    vec2 uv=q+vec2(sin(a)*res.y/res.x,cos(a))*sqrt((float(i)+.5)/42.)*size;
    float dis=co(uv);
    float w=z>irisFocus? smoothstep(irisFocus*.97,irisFocus*1.14,dis):1.;
    vec3 tc=texture2D(film,uv).rgb;
    w*=.74+.53*dot(tc,tc);
    sum+=tc*tc*w;total+=w;
   }
   color=mix(color,sqrt(sum/total),defocus);
  }
  color+=vec3(.033,.022,.014);
 }
 float occ=0.,stroke=0.;
 vec3 glow=vec3(0.);
 for(int i=0;i<8;i++){
 float a=float(i)*.785398;
 vec2 p=vec2(cos(a),sin(a))*d;
 float dz=1.-co(q+p*1.18)/z;
 stroke+=smoothstep(.016,.09,dz);
 float v=1.-co(q+p*5.1)/z;
 occ+=smoothstep(.003,.023,v)*(1.-smoothstep(.035,.18,v));
 vec3 s=texture2D(film,q+p*9.4).rgb;
 glow+=s*smoothstep(.65,.97,dot(s,vec3(.3,.58,.12)));
 }
 vec4 hit=inverseVP*vec4(q*2.-1.,texture2D(depth,q).x*2.-1.,1.);
 vec3 world=hit.xyz/hit.w;
 vec3 ray=world-origin;
 float travel=length(ray);
 vec3 viewDir=ray/travel;
 if(abs(world.y-1.657)<.013&&abs(world.x)>17.605&&abs(world.x)<24.851&&travel<22.&&origin.y>1.67)
    color=wetStreet(color,world,viewDir,origin);
 color=diffuseAir(color,world,viewDir,travel);
 color*=1.-(irisFocus>.0?.31:1.)*(.029*stroke+.033*occ)*(1.-smoothstep(26.,72.,z));
 color+=glow*.0081;
 vec2 dd=(q-sunpos.xy)*vec2(res.x/res.y,1.);
 color+=vec3(.212,.105,.031)*exp(-5.4*length(dd))*sunpos.z;
 float grade=dot(color,vec3(.246,.694,.06));
 vec3 shadow=vec3(-.003,.018,.027)*(1.-smoothstep(.128,.56,grade));
 vec3 sunbeam=vec3(.037,.009,-.022)*smoothstep(.428,.89,grade);
 color=(color-.435)*1.121+.435+shadow+sunbeam;
 color=min(color,vec3(.886))+.138*(1.-exp(-7.4*max(color-.886,vec3(.0))));
 color=mix(vec3(dot(color,vec3(.272,.611,.117))),color,1.037);
 color=mix(vec3(.065,.086,.10),color,.964);
 color+=.016*(grain(gl_FragCoord.xy)-.5);
 color+=.008*(noise2(gl_FragCoord.xy*vec2(.51,.149))-.5);
 color*=1.-.32*dot(q-.5,q-.5);
 gl_FragColor=vec4(color*fade,1.);
}`,{depthTest:false,depthWrite:false}));screen.add(pass);
const motes=new T.BufferGeometry();
{
 let coords=[],save=seed;
 for(let i=0;i<1370;i++)coords.push(r(-25,25),r(.4,14),r(-32,32));
 motes.setAttribute('position',new T.Float32BufferAttribute(coords,3));seed=save;
}
let pollen=new T.Points(motes,shader(`
uniform float tm;
varying float a;
void main(){
 vec3 p=position;
 p.y=mod(position.y-.31*tm,14.);
 p.x+=2.3*sin(tm*.3+p.z)+.61*tm-9.;
 p.z+=.59*sin(tm*1.74+p.y);
 vec4 mv=viewMatrix*vec4(p,1.);
 a=.72*(1.-smoothstep(4.,29.,-mv.z))*smoothstep(.8,2.3,-mv.z)*(.76+.24*sin(tm*2.5+p.x));
 gl_Position=projectionMatrix*mv;
 gl_PointSize=clamp(46./max(1.,-mv.z),.9,7.);
}`,`
varying float a;
void main(){
 float r=distance(gl_PointCoord,vec2(.5));if(r>.5)discard;
 gl_FragColor=vec4(1.,.854,.57,a*smoothstep(.5,.18,r));
}`,{transparent:true,depthWrite:false}));
scene.add(pollen);
const flip=new T.Matrix4().makeScale(1,-1,1);
mirrorCam.matrixAutoUpdate=mirrorCam.matrixWorldAutoUpdate=false;
function adjust(w,h,hd=false){
 renderer.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();U.res.value.set(w,h);
 reflection.setSize(round(w*(hd?.65:.42)),round(h*(hd?.65:.42)));film.setSize(w,h);
}
function paintWorld(t){
 equip(true);U.tm.value=t;cam.updateMatrixWorld();
 U.vp.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
 U.inverseVP.value.copy(U.vp.value).invert();
 let sp=V(-.52,.255,-.92).multiplyScalar(100).add(cam.position).project(cam);
 U.sunpos.value.set(.5+.5*sp.x,.5+.5*sp.y,sp.z>1?0:1);
 pollen.visible=sky.visible=river.visible=false;scene.overrideMaterial=depthMat;
 renderer.setRenderTarget(shadow);renderer.render(scene,lightCam);scene.overrideMaterial=null;
 sky.visible=true;
 mirrorCam.projectionMatrix.copy(cam.projectionMatrix);mirrorCam.matrixWorld.multiplyMatrices(flip,cam.matrixWorld);mirrorCam.matrixWorldInverse.copy(mirrorCam.matrixWorld).invert();
 U.mirror.value=1;renderer.setRenderTarget(reflection);renderer.render(scene,mirrorCam);
 equip(false);pollen.visible=river.visible=true;U.mirror.value=0;renderer.setRenderTarget(film);renderer.render(scene,cam);
 renderer.setRenderTarget(null);renderer.render(screen,eye2D)
}

