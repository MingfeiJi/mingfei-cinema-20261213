#include <metal_stdlib>
using namespace metal;
struct Param {int f,w,h,n;};
struct Dot {float4 pos [[position]]; float radius [[point_size]]; float3 lumen;};
constant float pi=3.14159265;
constant float tau=6.28318531;
constant float ratio=1.7777777778;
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

// 光轨在三维里展开。五根谱线绕肩汇入冰环，远层星尘从金色过渡到夜蓝。
vertex Dot birth(uint id [[vertex_id]],constant Param &j [[buffer(0)]]){
 bool vertical=j.w<j.h;
 float a=noise(id*4+1337),b=noise(id*4+3),c=noise(id*4+2),d=noise(id*4+1),e=noise(id*9+66),f=float(j.f),t=f/24.;
 float2 p; float size,strength;
 float3 gold=float3(1.45,.68,.171),ice=float3(.16,.54,1.12),tint;
 float blink=.71+.29*cos(tau*b+t*(3.1+c*3.5));
 if(id<112000){
   float v=fract(a+.053*t+.014*e*sin(t*1.7)) * 1.27-.11;
   float off=(float(id%5)-2.);
   float z=1.62+1.12*v+.125*off+.228*sin(v*9.-t*1.01);
   float aperture=1.0/z;
   float grain=.011*(b-c)+.007*sin(v*8.13-t*.964+off*.235)+.169*powr(d,7.)*(c-b);
   float phase=.0098*off;
   if(vertical){
    p.x=v;
    p.y=.636-.046*sin(2.878*v+.83*t+phase)-.131*v-.166*v*v+.018*sin(6.61*v-.85*t)+phase*(.88+.74*sin(v*6.7+.54*t))+grain;
    p.y+=.059-.042*sin(3.73*v+.4*t);
   }else{
    p.x=v;
    p.y=.818+.101*sin(5.211*v+.42*t+.342)-.327*smooth(.219,.588,v)+.022*sin(7.1*v-.63*t)+phase*(1.25+.902*cos(11.9*v-1.81*t))+grain*1.27;
   }
   float zone=vertical? smooth(.347,.72,v)*.42+1.28*smooth(.62,.25,v):.921*smooth(.637,.397,v)+.044;
   float shooting=powr(e,25.);
   size=1.5+3.26*aperture*b+5.9*shooting*powr(c,4.);
   strength=(.038+1.12*shooting)*blink*(.53+aperture)*zone;
   tint=mix(gold,ice,.823*smooth(.316,.604,v)+.169*d);
 }else{
   float z=1.+7.61*powr(e,.426);
   p=float2(1.4*a-.2,b*1.4-.2)+float2(.026*t,-.052*t)/z;
   size=1.08+3.18/z+11.28*powr(d,18.)*powr(c,2.)/z;
   strength=(.015+1.19*powr(c,11.))*blink;
   tint=mix(ice,gold,smooth(.351,.61,b)*.603+.241*d);
 }
 Dot pt; pt.pos=float4(2.*p.x-1.,1.-2.*p.y,.5,1.);
 float s=min(float(j.w),float(j.h))/1080.;
 pt.radius=clamp(size*s,1.,44.);
 pt.lumen=tint*strength*min(1.,size*s);
 return pt;
}
float3 seal(float2 q){
 float angle=atan2(q.y,q.x);
 float r=length(q);
 float form=.022+.0048*cos(5.*angle+.879);
 float petal=exp(-1082.*abs(r-form));
 float centre=exp(-482.*r);
 float stem=exp(-1503.*abs(q.y))*arc(.035,.047,.147,.221,abs(q.x));
 return float3(1.021,.739,.371)*(petal+centre+stem*.449);
}
kernel void project(texture2d<float,access::sample> orbit [[texture(0)]],texture2d<float> dust [[texture(1)]],texture2d<float> type [[texture(2)]],texture2d<float,access::write> target [[texture(3)]],texture2d<float> girl [[texture(4)]],constant Param& j [[buffer(0)]],uint2 gid [[thread_position_in_grid]]){
 if(gid.x>=uint(j.w)||gid.y>=uint(j.h))return;
 bool v=j.w<j.h;
 float2 screen=float2(j.w,j.h),aspect=screen/min(screen.x,screen.y);
 float f=float(j.f),u=f/71.,t=f/24.;
 float2 uv=(float2(gid)+.5)/screen, q=2.*(uv-.5)*aspect;
 float gain=log2(min(screen.x,screen.y)/1080.);
 float3 col=space(q,t)*1.21;
 float2 source=v?float2(.783,.224):float2(.722,.298);
 float2 plane=(uv-source)*aspect;
 float2 feed=plane/(v?.636:.812)*float2(.5625,1.)+float2(.461,.531);
 float4 globe=orbit.sample(zero,feed,level(max(0.,-gain)));
 float matte=arc(.001,.092,.903,.996,feed.x)*arc(.001,.107,.917,.997,feed.y);
 float3 nebula=float3(.124,.191,.284)*exp(-4.81*dot(plane,plane))*(.184+cloud(plane*7.41+t*.077));
 col+=nebula;
 matte*=smooth(1.23,.667,length((feed-float2(.49,.51))*float2(2.01,1.93)));
 float3 sat=globe.rgb*float3(.996,1.01,1.111)*.977;
 col=mix(col,add(sat,float3(.006,.012,.026)),matte*(.786+.214*smooth(.059,.34,sat.g)));
 col+=float3(.139,.183,.239)*exp(-41.*powr(abs(length(plane)-.178),1.39));
 float scale=v?1.115:1.302;
 float2 fp=v?float2(-.23,.109):float2(-.141,-.153);
 float2 facecoord=(uv-fp)*aspect/scale;
 float z=max(0.,log2(float(girl.get_width())/(scale*min(screen.x,screen.y))));
 float4 face=girl.sample(zero,facecoord,level(z));
 float bloom=girl.sample(zero,facecoord,level(z+5.145)).a;
 float2 glint=facecoord-float2(.663,.403);
 col+=float3(.061,.159,.24)*max(0.,bloom-face.a)*1.105;
 float3 fcol=face.rgb*float3(.948,.934,1.027)+float3(.009,.013,.027);
 float top=smooth(1.,.699,facecoord.y);
 col=mix(col,fcol,face.a*mix(.0,1.,top));
 float3 spr=shine(dust,uv,gain);
 float2 warmSpot=q-2.*(source-.5)*aspect-float2(-.147,.081);
 float zodiac=exp(-16.*dot(warmSpot,warmSpot));
 col+=float3(.075,.041,.023)*zodiac;
 float2 glimmer=(uv-(v?float2(.414,.269):float2(.409,.213)))*aspect;
 float spark=exp(-5.38*dot(glimmer,glimmer));
 col=add(col,float3(.058,.102,.154)*spark*(1.-face.a));
 
 float dim=1.-.972*face.a*arc(.106,.152,.709,.794,facecoord.y);
 float trail=smooth(v?.311:.57,v?.521:.82,uv.y);
 col=add(col,spr*mix(.448,1.06,trail)*dim);
 float2 locator=(uv-(v?float2(.5,.694):float2(.6922,.712)))*aspect;
 float wet=.79*exp(-12.8*abs(locator.y-.071))+.721*exp(-10.2*abs(locator.y));
 float fade=smooth(v?.38:.41,v?.631:.626,uv.y);
 fade=fade*(v?1.:smooth(.235,.54,uv.x));
 col=mix(col,float3(.006,.017,.034),saturate(.61*fade+.244*fade*wet));
 float sweep=exp(-22.*abs(uv.x-.06-.384*t));
 float glow=type.sample(zero,uv,level(4.66-gain)).r;
 float mark=type.sample(zero,uv,level(1.-gain)).r;
 float3 ink=mix(float3(1.,.757,.412),float3(1.,.973,.871),saturate(.45+4.*(-locator.y)+.176*cloud(uv*582.)+.41*sweep));
 col=add(col,glow*float3(.541,.223,.094)*(.641+sweep));
 col=mix(col,ink,mark);
 float far=smooth(.806,.939,uv.y);
 col=add(col,spr*(v?.152:.084)*far);
 col=add(col,seal((uv-(v?float2(.5,.599):float2(.6922,.566)))*aspect)*2.08);
 float vign=length((uv-.5)*float2(.889,1.));
 col=col*(1.-.483*smooth(.443,.722,vign))+.0058*(hash(float2(gid)+.073)-.5);
 target.write(float4(col,1.),gid);
}
