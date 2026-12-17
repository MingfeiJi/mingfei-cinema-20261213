// 《花过虹桥》 · 画卷、晨市、灯市三组印片色。
// 使用宽度为 1 的亮度掩模选光，多级散射仅取灯笼、阳光、眼神光和水面高光。
#include <metal_stdlib>
using namespace metal;
struct Params {
 int frame,w,h,mode;
 float seconds,cue,gain,director;
 int row;float offset,head,tail;
};
constexpr sampler im(coord::normalized,filter::linear,mip_filter::linear,address::clamp_to_edge);
constexpr sampler clear(coord::normalized,filter::linear,mip_filter::linear,address::clamp_to_zero);
float lum(float3 rgb){return dot(rgb,float3(.2126,.7152,.0722));}
float peak(float3 x){return max(x.r,max(x.g,x.b));}
float ramp(float l,float r,float s){return smoothstep(0.,1.,(s-l)/(r-l));}
float pulse(float k,float a,float b,float c,float d){return ramp(a,b,k)*ramp(d,c,k);}
float noise(float2 x){float3 p=fract(float3(x.xyx)*float3(.1031,.11369,.13787));p+=dot(p,p.yzx+31.32);return fract((p.x+p.y)*p.z);}
float silk(float2 p){
 float2 i=floor(p);float2 f=fract(p);
 f=f*f*(3.-2.*f);
 return mix(mix(noise(i),noise(i+float2(1,0)),f.x),mix(noise(i+float2(0,1)),noise(i+1.),f.x),f.y);
}
float2 pair(float2 a,float h){return float2(cos(h)*a.x+sin(h)*a.y,-sin(h)*a.x+cos(h)*a.y);}
kernel void flare(texture2d<float> orig [[texture(0)]],texture2d<float,access::write> density [[texture(1)]],uint2 p [[thread_position_in_grid]]){
 float2 uv=(float2(p)+.5)/float2(density.get_width(),density.get_height());
 float3 c=orig.sample(im,uv,level(1.)).rgb;
 float k=.77*lum(c)+.23*peak(c);
 float f=smoothstep(.58,.988,k);
 float core=smoothstep(.765,1.,k);
 density.write(float4(c*c*(.51*f+.91*core),core),p);
}
float3 blurFilm(texture2d<float> b,float2 uv,float k){
 float3 sum=float3(0.);
 for(int j=0;j<6;++j){
  float a=1.04719755*(j+.3);
  float2 s=float2(cos(a),sin(a))*.57*exp2(k);
  sum+=b.sample(im,uv+s/float2(b.get_width(),b.get_height()),level(k)).rgb;
 }
 return sum*(1./6.);
}
float3 lightpass(float3 col,float3 ray){return col+(1.-col)*(1.-exp(-ray));}
float3 calligraphy(float3 col,texture2d<float> ink,float2 uv,float2 size,float t,bool promo){
 float breath=promo?1.:pulse(t,.03,.59,2.63,3.14);
 if(breath<=0.)return col;
 float width=promo?.704:.431;
 float x=promo?.5:.708; float y=promo?.135:.462;
 float2 scale=float2(width,width*size.x/size.y*.38671294);
 float2 w=(uv-float2(x,y))/scale+.5;
 float weight=silk(float2(w.x*26.,w.y*24.));
 float st=promo?1.:ramp(.126,.99,t-.63*w.x+.053*weight+.084*w.y);
 // 随着笔锋走过，字面的高光由金色退回象牙白。字形本身保持不变。
 float a=ink.sample(clear,w,level(1.11)).r;
 float shade=ink.sample(clear,w-float2(.002,.012),level(4.62)).r;
 float core=ink.sample(clear,w,level(2.7)).r;
 float blink=promo?.0:exp(-powr(abs(w.x-(t-.392)*1.235+.067*sin(w.y*2.4)),2.)*211.);
 float3 pigment=mix(float3(1.,.854,.586),float3(1.,.957,.841),.55+.42*cos((w.y-.32)*6.+w.x*.27)+.034*weight);
 col*=1.-shade*.593*breath*st;
 col=lightpass(col,core*breath*st*(.143+.777*blink)*float3(1.,.516,.112));
 col=mix(col,pigment,breath*st*a);return col;
}
float3 warmgate(float3 col,float2 uv,float t,float wide){
 float2 q=(uv-float2(.452,.37))*float2(wide,1.);
 float grain=.29*silk(q*14.+float2(.3,0.))+.104*silk(q*143.);
 float d=length(q);
 float time=t-7.;
 float halo=pulse(time,-.492,-.017,.012,.476);
 float ring=(time+.05)*2.7+.39;
 float swell=exp(-abs(ring-d+.187*grain)*8.);
 float s=uv.y-.281-.68*powr(abs(uv.x-.495),2.)+.076*(grain-.136);
 float glints=exp(-abs(s)*22.)*(.46+1.41*powr(noise(floor((q+time*.11)*478.)),22.));
 float3 energy=float3(1.,.619,.24)*(.268+.193*swell+.46*glints)*halo;
 energy+=float3(1.,.852,.589)*(1.87*exp(-3.69*d)+.089*exp(-abs(q.y)*167.))*exp(-abs(time-.002)*11.6);
 return lightpass(col,energy);
}
float3 lyric(float3 c,texture2d<float> titles,float2 pix,constant Params &p){
 if(p.cue<.001)return c;
 bool vertical=(p.mode&1)!=0;
 // 摊主转到侧面时，给鼻尖和嘴唇留白。竖构图用发髻上方，横构图用视线前方。
 float2 anchor=vertical?float2(.478,.804):float2(.5,.907);
 if(p.row==4)anchor=vertical?float2(.441,.148):float2(.793,.828);
 float2 delta=pix-float2(float(p.w)*anchor.x,float(p.h)*anchor.y+p.offset);
 float band=exp(-powr(abs(delta.x)/413.,2.)-powr(abs(delta.y-96.)/192.,2.));
 c*=1.-p.cue*band*.139;
 if(abs(delta.y)>61.||abs(delta.x)>500.)return c;
 float2 tile=float2(512.,128.*float(p.row)+64.);
 float2 co=(delta+tile)/float2(1024.,4096.);
 float a=titles.sample(clear,co,level(0)).r;
 float shadow=.0;float dark=.0;float outer=.0;
 for(int i=0;i<8;i++){
  float theta=float(i)*.785398;
  float2 ray=float2(cos(theta),sin(theta));
  float2 off=1./float2(1024.,4096.);
  dark=max(dark,titles.sample(clear,co-off*ray*1.12,level(0)).r);
  outer+=titles.sample(clear,co-off*ray*5.6,level(0)).r*.125;
  shadow+=titles.sample(clear,co-off*(ray*2.61+float2(.0,2.6)),level(0)).r*.125;
 }
 float d=p.cue;
 c*=1.-min(.792,(shadow*.686+dark*.447+outer*.319)*d);
 return mix(c,float3(1.,.973,.902),a*d);
}
// 十五秒版末尾，按片名的原有笔画显影，保留月亮与虹桥的轮廓。
float3 tag(float3 c,texture2d<float> ink,float2 uv,float ar,bool vertical,float f){
 float life=ramp(305.,320.,f);
 if(life<.001)return c;
 float width=vertical?.799:.447;
 float2 pos=float2(.5,vertical?.572:.545);
 float2 w=(uv-pos)/float2(width,width*ar*.38671294)+.5;
 float drift=silk(w*31.24);
 float front=(f-306.)/16.-w.x+drift*.116-.076*w.y;
 float a=ramp(-.35,.146,front)*life;
 float inked=ink.sample(clear,w,level(vertical?1.115:1.08)).r;
 float core=ink.sample(clear,w,level(2.63)).r;
 float shade=ink.sample(clear,w-float2(.001,.013),level(4.654)).r;
 float glimmer=exp(-abs(front-.024)*11.);
 float spec=exp(-powr(abs((f-322.)/18.-w.x-.084*drift),2.)*75.);
 float2 zone=(w-.5)*float2(1.79,1.071);
 float v=exp(-dot(zone,zone)*2.313);
 c*=1.-(.431*v+.284)*life;
 c*=1.-.69*shade*a;
 c=lightpass(c,float3(1.,.572,.137)*(.31+.727*glimmer+.616*spec)*core*a);
 float3 ivory=mix(float3(1.,.759,.321),float3(1.,.972,.873),ramp(.07,.76,front)*(.84+.129*drift));
 return mix(c,mix(ivory,float3(1.,.987,.919),spec),a*inked);
}
kernel void lacquer(constant Params &p [[buffer(0)]],texture2d<float> src [[texture(0)]],texture2d<float> spec [[texture(1)]],texture2d<float> ink [[texture(2)]],texture2d<float> words [[texture(3)]],texture2d<float,access::write> dry [[texture(4)]],texture2d<float,access::write> result [[texture(5)]],uint2 gid [[thread_position_in_grid]]){
 float2 size=float2(p.w,p.h),pix=float2(gid)+.5,uv=pix/size;
 float ar=size.x/size.y;bool upright=(p.mode&1)!=0;
 float t=p.seconds;
 int j=p.frame;
 float2 xy=uv-.5;
 float2 q=xy*float2(ar,1.);
 float3 orig=src.sample(im,uv,level(0)).rgb;
 float3 fine=src.sample(im,uv,level(1.3)).rgb;
 float3 c=orig+clamp((orig-fine)*.196,float3(-.025),float3(.025))*(.37+.63*smoothstep(.06,.487,lum(orig)));
 float y=lum(c);
 float dark=1.-ramp(.04,.51,y);
 bool canvas=j<168||j>=2076;
 float night=pulse(float(j),1500.,1521.,2075.,2076.);
 bool actor=(j>=338&&j<456)||(j>=581&&j<879)||(j>=950&&j<1009)||(j>=1066&&j<1139)||(j>=1345&&j<1420)||(j>=1760&&j<2076);
 bool river=(j>=168&&j<260)||(j>=1139&&j<1345)||(j>=1420&&j<1486);
 bool lanterns=j>=1546&&j<1760;
 float copper=smoothstep(.04,.278,orig.r-orig.b)*smoothstep(.007,.107,orig.r-orig.g);
 float print=smoothstep(.086,.48,y);
 float strength=mix(1.,.948,.84*copper)*(actor?.987:1.);
 if(lanterns)strength=.979;
 if(canvas)strength=1.016;
 c=mix(float3(y),c,strength);
 // 低亮处留青，木窗与脸部保留暖调。
 float3 base=mix(float3(.007,.023,.036),float3(.007,.011,.026),night);
 c+=base*(1.-smoothstep(.001,.309,y));
 c+=float3(-.029,.004,.018)*dark*(.58+.42*copper)*(1.-night*.79)*smoothstep(.028,.17,y);
 c+=float3(-.019,-.005,.011)*(actor?.81:.48)*copper*print;
 if(canvas)c+=float3(.017,.005,-.014)*print;
 if(river)c+=float3(-.029,.019,.029)*(1.-smoothstep(.214,.612,y));
 if(actor)c+=float3(.001,.011,.006)*exp(-powr(abs(y-.516)*3.8,2.))*copper;
 float mid=clamp(lum(c),0.,1.);
 c+=.031*sin(5.62*(mid-.375))*min(1.,mid*4.)*(1.-.86*ramp(.55,.871,mid));
 float3 haze=blurFilm(spec,uv,2.04)*.078+blurFilm(spec,uv,3.83)*.087+blurFilm(spec,uv,5.47)*.087+blurFilm(spec,uv,6.98)*.043;
 float3 halo=haze*float3(1.14,.932,.724)*(actor?.72:(lanterns?1.094:.927));
 c=lightpass(c,halo);
 float edge=dot(xy*float2(1.02,1.17),xy*float2(1.02,1.17));
 c*=1.-(actor?.144:.11)*smoothstep(.026,.641,edge);
 float film=noise(pix+float(j%59)*float2(37.,17.))-noise(pix.yx-float(j%89)*float2(46.,.77));
 c+=film*.0061*(.462+.538*sqrt(max(0.,1.-abs(y-.51)*1.84)));
 c=mix(orig,c,p.gain);
 if(j>=149&&j<184)c=warmgate(c,uv,t,ar);
 if(j>=1486&&j<=1537){
   float d=length((uv-float2(.501,.56))*float2(ar,1.));
   float tau=t-62.875;
   float spread=exp(-abs(d-.057-.96*tau)*27.)*pulse(tau,-.076,.023,.136,.51);
   c=lightpass(c,float3(.781,.434,.18)*(.144*spread+.101*exp(-abs(tau)*11.7)*exp(-d*4.)));
 }
 if(j>=1212&&j<1239){
   float d=length((uv-float2(.619,.31))*float2(ar,1.));
   c=lightpass(c,float3(1.,.69,.35)*.159*exp(-abs(t-50.989)*10.43)*(.7+1.3*exp(-d*4.)));
 }
 if((p.mode&2)==0&&j<76&&!upright)c=calligraphy(c,ink,uv,size,t,false);
 if((p.mode&4)!=0&&j>=p.head&&j<p.head+77){
  float e=pulse(float(j)-p.head,-2.,12.,59.,76.);
  c=mix(c,calligraphy(c,ink,uv,size,t,true),e);
 }
 float fade=ramp(p.tail-.5,p.tail-19.,float(j))*ramp(p.head-5.2,p.head+4.5,float(j));
 if((p.mode&8)!=0){
  float f=p.head;
  float back=exp(-abs(f-32.8)*.383);
  float2 st=(uv-float2(.516,.422))*float2(ar,1.);
  float trickle=exp(-abs(st.y+.053*st.x)*59.);
  c=lightpass(c,float3(1.,.562,.208)*back*(1.077*exp(-length(st)*5.3)+.24*trickle+.092));
  if(f>=146.&&f<169.)c=warmgate(c,uv,7.+(f-156.)/24.,ar);
  if(f>302.)c=tag(c,ink,uv,ar,upright,f);
  fade=.23+.77*ramp(360.,353.,f);
 }
 if(p.director>.5)fade=1.;
 c=saturate(c);
 dry.write(float4(c*fade,1.),gid);
 float3 voiced=lyric(c,words,pix,p);
 result.write(float4(saturate(voiced)*fade,1.),gid);
}
