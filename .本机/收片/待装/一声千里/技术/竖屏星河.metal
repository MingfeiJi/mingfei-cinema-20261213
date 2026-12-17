#include <metal_stdlib>
using namespace metal;
struct Param {int f,w,h,n;};
struct Dot {float4 pos [[position]]; float radius [[point_size]]; float3 lumen;};
constant float pi=3.14159265;
constant float tau=6.28318531;
constant float ratio=.5625;
constexpr sampler cg(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear);
constexpr sampler zero(coord::normalized,address::clamp_to_zero,filter::linear,mip_filter::linear);
float smooth(float a,float b,float x){return smoothstep(0.,1.,(x-a)/(b-a));}
float arc(float a,float b,float c,float d,float x){return smooth(a,b,x)*smooth(d,c,x);}
float2 turn(float2 p,float a){float s=sin(a),c=cos(a);return float2(c*p.x-s*p.y,c*p.y+s*p.x);}
float2 gate(float2 p){return (p-.5)*float2(2.*ratio,2.);}
float2 coord(float2 p){return p*float2(.5/ratio,.5)+.5;}
float noise(uint n){n^=n>>16;n*=0x7feb352du;n^=n>>15;n*=0x846ca68bu;n^=n>>16;return float(n)*2.3283064365386963e-10;}
float hash(float2 p){float3 p3=fract(float3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
float cloud(float2 p){float2 i=floor(p),u=fract(p);u=u*u*(3.-2.*u);return mix(mix(hash(i),hash(i+float2(1,0)),u.x),mix(hash(i+float2(0,1)),hash(i+1.),u.x),u.y);}
float3 add(float3 src,float3 c){return 1.-(1.-src)*exp(-max(c,0.));}
float3 radial(float2 q,float gain){
 float r2=dot(q,q);
 float disc=.62*exp(-17.*r2)+.234*exp(-3.*r2);
 float axis=exp(-abs(q.y)*256.-abs(q.x)*3.8);
 return gain*(disc*float3(1.,.54,.19)+axis*float3(1.,.76,.36)*.92+float3(1.4,.99,.55)*exp(-115.*r2));
}
vertex Dot birth(uint id [[vertex_id]],constant Param &j [[buffer(0)]]){
 float a=noise(id*4),b=noise(id*4+1),c=noise(id*4+2),d=noise(id*4+3),e=noise(id*9+3),f=float(j.f),seconds=f/24.;
 float2 p=float2(0.);float z=1.,diameter=1.,vis=1.;
 float3 tint=float3(1.);
 float glint=.73+.27*sin(tau*(a+e*2.)+seconds*(5.+11.*c));
 if(j.f<847){
   // 琴谱的直线先各自卷曲，再汇进同一个光圈。深度参与透视、虚焦与隐现。
   float u=(f-329.)/109.,g=float(id%5)-2.;
   float x=(a-.5)*1.204;
   float dust=powr(c,4.);
   float warp=smooth(.117,.454,u+.135*x);
   float orbit=smooth(.366,.767,u);
   float rush=smooth(.64,.988,u);
   float strands=mix(b,(floor(b*16.)+.5)/16.,.956*step(.38,d));
   float angle=tau*2.4*u-5.6*x+strands*1.815+.093*g;
   float height=-.015+.026875*g;
   float waves=(.326+.26*strands+.042*g)*sin(angle)+.313*sin(u*8.4+x*1.83)+.133*g;
   float3 band=float3(x,mix(height,waves,warp),warp*cos(angle)*(.43+strands));
   band.xy=turn(band.xy,-.75*warp);
   float phi=tau*a+4.92*u+strands*1.91;
   float r=.16+.672*powr(strands,.9)+.067*g+.128*sin(phi*2.+4.*u+strands)*smooth(.85,.61,u);
   float3 ellipse=float3(.538*r*cos(phi),.538*r*sin(phi),1.18*(strands-.49)+.29*sin(2.*phi+u*6.));
   ellipse.yz=turn(ellipse.yz,smooth(.83,.57,u)*.68);
   ellipse.xy=turn(ellipse.xy,-3.12*u);
   float3 v=mix(band,ellipse,orbit);
   float scatter=mix(.005,.123,warp);
   v+=float3(e-.5,c-.65,d-.5)*(dust*2.08+.047)*scatter;
   v.xy=turn(v.xy,warp*(.166*sin(6.7*u)-.062));
   z=3.17+v.z-.45*warp-2.98*rush;
   p=v.xy*(3.17/max(.001,z))+gate(float2(.316,.548))*smooth(.70,.90,u);
   float soft=min(7.,abs(1.-2.97/max(.1,z))*.96);
   diameter=1.48+(2.46+3.15*b)/max(.18,z)+soft*1.2+4.*powr(e,199.)*smooth(.15,.665,u);
   float core=.052+.646*powr(d,8.);
   float3 amber=float3(1.44,.58,.136),cyan=float3(.326,.693,1.18);
   float cold=smooth(.225,.915,strands+.092*g+.24*sin(phi*1.54+u*.6)+.25*orbit)*smooth(.122,.542,u);
   tint=mix(amber,cyan,cold);
   float start=smooth(-.05,.154,u-(1.-a)*.069-.013*g);
   float thin=mix(.166,1.73,smooth(.081,.312,u));
   vis=core*start*thin*glint*smooth(1.017,.837,u)*smooth(.145,.45,z)/(1.+soft*1.05);
   vis*=mix(.5,1.22,warp)*mix(.943,1.21,dust);
 }else{
   // 一片落水的花瓣化成五重金线，绕开中间的题字。
   float u=(f-847.)/89.;
   float petal=float(id%5)*tau*.2;
   float theta=tau*a+.184*u+petal*.003;
   float shimmer=powr(d,9.);
   float grain=(c-b)*(.016+.275*powr(e,6.));
   float phi=theta*5.+.46+sin(2.*theta+.12*u)*.138;
   float radius=.987+.236*cos(phi)+.053*sin(4.*theta+1.7*u)+.044*(b-.5)+grain+.02*(float(id%5)-2.);
   radius+=.33*(1.-smooth(.0,.393,u))-.054*u;
   float sx=.385*radius*cos(theta);
   float sy=.648*radius*sin(theta);
   p=turn(float2(sx,sy),-.135+.037*u);
   p+=float2(-.021+.013*sin(9.*theta+u*1.7),-.038);
   if(id%7==0){
    float angle=tau*b;
    p=turn(float2(.78*cos(angle),1.11*sin(angle)),.15)*powr(a,.342)*(1.+u*.178);
   }
   float rim=length(p*float2(2.32,1.44));
   tint=mix(float3(.176,.44,.82),float3(1.29,.608,.192),smooth(-.82,.49,sin(2.*theta+u*.34)));
   vis=(.092+1.39*shimmer)*glint*(.36+.56*(.5+.5*sin(3.*theta+u*3.51)))*smooth(.38,.93,rim);
   vis*=smooth(.0,.18,u)+.213*exp(-u*8.);
   diameter=1.2+2.6*e+8.*powr(c,22.)*powr(d,3.);
 }
 Dot out;
 out.pos=float4(p.x/ratio,-p.y,.5,1.);
 float scale=float(j.h)/1824.;
 out.radius=clamp(diameter*scale,1.,52.);
 out.lumen=tint*vis*min(1.,diameter*scale);
 return out;
}
fragment half4 beam(Dot ray [[stage_in]],float2 uv [[point_coord]]){
 float2 p=2.*uv-1.;
 float k=dot(p,p);
 float value=max(0.,exp(-4.125*k)-.016);
 return half4(half3(value*ray.lumen),1.);
}
float3 shine(texture2d<float> flare,float2 uv,float scale){
 float3 fine=flare.sample(cg,uv,level(0)).rgb;
 float3 soft=flare.sample(cg,uv,level(scale+2.24)).rgb;
 float3 bloom=flare.sample(cg,uv,level(scale+4.33)).rgb;
 float3 haze=flare.sample(cg,uv,level(scale+6.716)).rgb;
 return fine*2.64+soft*1.021+bloom*.676+haze*.63;
}
float3 space(float2 q,float time){
 float2 moved=turn(q,time*.021);
 float vein=.432*cloud(moved*2.6+float2(3.1,-.2*time))+.21*cloud(moved*6.2+7.)+.09*cloud(moved*12.18+16.);
 float band=exp(-2.6*abs(q.y+.466*q.x+vein-.366));
 float3 fog=float3(.024,.073,.146)*vein*band;
 float3 base=mix(float3(.011,.022,.047),float3(.013,.034,.064),saturate(.707-.66*q.y));
 return base+fog;
}
float3 endcard(float3 col,texture2d<float> glyph,float2 uv,float2 q,float f,float bias){
 float t=(f-847.)/24.;
 float n=cloud(uv*292.);
 float lit=smooth(-.031,.291,t-(uv.x-.279)*.692);
 float rail=smooth(-.173,.533,t-(uv.x-.355)*.914);
 float edge=exp(-abs(uv.x-.15-.425*t)*23.);
 float3 champagne=float3(1.,.829,.444),ivory=float3(1.,.968,.849);
 float3 ink=mix(champagne,ivory,saturate(rail*.834+edge*.623+.096*n));
 float2 at=uv;
 bool credit=uv.y>.602;
 if(!credit)at=(uv-float2(.5,.49))*(.995-.018*smooth(0.,4.,t))+float2(.5,.49);
 float a=glyph.sample(zero,at,level(max(0.,1.-bias))).r;
 float glow=glyph.sample(zero,at,level(3.51)).r;
 float3 fine=float3(.915,.814,.64);
 if(uv.y>.526){lit=smooth(.217,.732,t);ink=fine;}
 if(credit){lit=smooth(.115,.456,t);ink=float3(.852,.852,.806);}
 col*=1.-.531*exp(-2.71*dot(q*float2(1.53,1.48),q*float2(1.53,1.48)));
 col*=1.-.58*glow*lit;
 col=add(col,float3(.66,.28,.058)*glow*(.66+edge*2.)*lit*(1.-float(credit)));
 col=mix(col,ink,a*lit);
 float2 dotpos=float2(.482,.356);
 float2 b=gate(uv)-gate(dotpos);
 float angle=atan2(b.y,b.x);
 float r=length(b);
 float rose=.027+.009*cos(5.*angle-1.52);
 float em=exp(-abs(rose-r)*404.)+.71*exp(-r*101.);
 float lines=exp(-abs(b.y)*1230.)*smooth(.045,.06,abs(b.x))*smooth(.234,.084,abs(b.x));
 col=add(col,.937*lit*champagne*(em+.43*lines));
 return col*smooth(936.,923.,f);
}
kernel void project(constant Param&j [[buffer(0)]],texture2d<float> src [[texture(0)]],texture2d<float> dust [[texture(1)]],texture2d<float> glyph [[texture(2)]],texture2d<float,access::write> dst [[texture(3)]],uint2 p [[thread_position_in_grid]]){
 float2 uv=(float2(p)+.5)/float2(j.w,j.h),q=gate(uv);
 float f=float(j.f),t=f/24.,bias=log2(float(j.h)/1920.);
 bool noClip=(f>=356.&&f<420.)||f>=847.;
 float3 col=float3(0.);
 if(!noClip){
   float2 at=uv;
   float impulse=.071*exp(-abs(f-450.)*.49)+.092*exp(-abs(f-576.)*.263)+.017*exp(-abs(f-510.)*.378);
   at-=impulse*(at-.5);
   col=src.sample(cg,at,level(0.)).rgb;
   if(impulse>.001){
    float3 blur=0.;
    for(int k=1;k<=6;k++)blur+=src.sample(cg,at+(uv-.5)*float(k)/6.*impulse,level(.36)).rgb;
    col=mix(col,blur/6.,.62);
   }
 }
 if(f>=142.&&f<=166.){
   // 一盏灯映亮纸，保留原镜歌曲收尾。
   float u=arc(145.,156.,156.,166.,f);
   float k=.865*smooth(148.,156.,f);
   if(f>=156.)col=mix(col,float3(.989,.974,.907),.85*smooth(163.,155.,f));
   else col=mix(col,float3(.989,.974,.907),k*.948);
   col=add(col,radial(q-float2(.104,-.226),u*1.01));
 }
 if(j.n>0){
   float3 particles=shine(dust,uv,bias);
   if(f<847.){
    float3 night=space(q,t-14.);
    float contact=arc(395.,415.,417.,430.,f);
    float2 center=gate(float2(.316,.548));
    float2 off=q-center;
    float disk=.042+.273*smooth(403.,429.,f);
    float3 close=radial(off,1.22*contact)+float3(.57,.32,.121)*exp(-26.*abs(length(off)-disk))*contact;
    night=add(night,close);
    if(f<356.)col=mix(col,night,smooth(332.,355.,f+2.*q.x));
    else if(f>=420.)col=mix(night,col,smooth(418.,432.,f));
    else col=night;
    col=add(col,particles);
   }else{
    col=add(space(q,t-35.)*.826,particles);
    float halo=.441*exp(-.246*(f-847.));
    col=add(col,radial(q-float2(.138,.061),halo));
    col=endcard(col,glyph,uv,q,f,bias);
   }
 }
 if(f>=493.&&f<510.)col=col*float3(.96,1.,1.064);
 if(f>=683.&&f<708.){
   float u=smooth(691.,699.,f);
   float2 a=gate(float2(.678,.502)),z=gate(float2(.609,.380));
   float2 pupil=mix(a,z,u)+float2(-.135*sin(pi*u),0.);
   float small=arc(689.,695.,696.,702.,f),peak=arc(690.,695.,696.,707.,f);
   float d=length(q-pupil);
   float ring=exp(-57.*abs(d-(.038+.193*u)));
   col=add(col,radial(q-pupil,small*1.26)+peak*float3(.407,.225,.136)*(.21*ring+1.19*exp(-.876*d*d)));
 }
 if(f>=837.&&f<847.){
   float life=smooth(838.,848.,f);
   float2 origin=q-float2(-.076,-.006);
   float fall=smooth(.144,.723,length(origin));
   col*=1.-life*(.286+.505*fall);
   col=add(col,radial(origin,life*.704));
 }
 float grain=(hash(float2(p)+float2(11.*f,13.*f))-.5)*.0057;
 dst.write(float4(saturate(col+grain),1.),p);
}
