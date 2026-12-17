#include <metal_stdlib>
using namespace metal;
struct Frame {uint index,story,width,height;};
constexpr sampler lens(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear);
constexpr sampler empty(coord::normalized,address::clamp_to_zero,filter::linear,mip_filter::linear);
constant float pi=3.14159265359;
float rand2(float2 u){float3 q=fract(float3(u.xyx)*float3(.1099,.1131,.0999));q+=dot(q,q.yzx+36.65);return fract((q.x+q.y)*q.z);}
float ramp(float a,float b,float v){return smoothstep(0.,1.,(v-a)/(b-a));}
float lit(float2 p,float rad){return exp(-dot(p,p)/max(.000000001,rad*rad));}
float3 ink(float3 paper,float3 c){return 1.-(1.-paper)*exp(-max(0.,c));}
float line(float px,float blur){return exp(-abs(px)/blur);}
float2 rotate(float2 q,float a){return float2(q.x*cos(a)-q.y*sin(a),q.x*sin(a)+q.y*cos(a));}
float flower(float2 pt,float phase){
 float2 q=rotate(pt,.086*sin(phase*1.192)+.11);
 float th=atan2(q.y,q.x);
 float len=length(q);
 float r=.025-.0058*sin(5.*th)+.0009*cos(10.*th);
 float shade=line(len-r,.00138)+line(len-.812*r,.00071)*.252;
 float dot=lit(q,.00332);
 float p=.0;
 for(int i=0;i<5;i++){
  float2 tip=rotate(q,float(i)*1.256637);
  p+=line(tip.x+.036*sin(1.2*phase)*tip.y,.00045)*ramp(-.016,-.011,tip.y)*ramp(-.002,-.008,tip.y)*.357+lit(tip-float2(.0,-.0134),.00167);
 }
 return shade+dot+p;
}
kernel void lettering(texture2d<float> image [[texture(0)]],texture2d<float> headline [[texture(1)]],texture2d<float> line2 [[texture(2)]],texture2d<float,access::write> out [[texture(3)]],constant Frame &p [[buffer(0)]],uint2 g [[thread_position_in_grid]]){
 if(g.x>=p.width||g.y>=p.height)return;
 bool warm=p.story==1;
 float2 xy=float2(g)+.5,uv=xy/float2(p.width,p.height);
 float sec=float(p.index)/24.,progress=float(p.index)/71.;
 float2 ratio=float2(1.,1.77777778);
 float2 q=(uv-.5)*ratio;
 float4 raw=image.sample(lens,uv,level(0));
 float3 base=raw.rgb;
 float3 bloom=max(0.,image.sample(lens,uv,level(5.66)).rgb-.559);
 base=ink(base,bloom*(warm?.129:.138));
 float support=ramp(warm?.455:.505,warm?.762:.705,uv.y);
 float3 dye=warm?float3(.051,.012,.018):float3(.006,.014,.034);
 float3 depth=warm?float3(.104,.027,.022):float3(.016,.031,.077);
 float vign=length((uv-.5)*float2(.926,1.13));
 float3 stock=base*mix(1.021,.721,ramp(.408,.711,vign));
 float swatch=sin(17.*q.x+sec*.762)*sin(9.8*q.y-sec*.55);
 stock=mix(stock,dye+depth*(.13+.047*swatch)*(.89+.38*cos(q.x*8.-.8*sec)),min(1.,.876*support+.093*ramp(.779,.961,uv.y)));
 // 金线中的一点光由正中向两侧跑开，花纹在转过灯影时浮现。
 float2 motif=(uv-float2(.497,warm?.611:.603))*ratio;
 float ax=abs(motif.x);
 float wave=.00062*sin(23.*motif.x-sec*2.)*ramp(.052,.25,ax);
 float k=ramp(-.083,.893,sec);
 float ext=.046+.326*k;
 float gate=ramp(.038,.059,ax)*ramp(ext+.021,ext-.063,ax);
 float streak=(line(motif.y-wave,.00064)*.627+line(motif.y+.0037-wave,.00035)*.209)*gate;
 float torch=lit(float2(ax-abs(ext-.031),motif.y-wave),.0046)*(1.-.866*k);
 float3 gold=float3(1.24,.734,.281);
 float ornament=flower(motif,sec)*(.76+.26*sin(1.26*sec))+streak+torch*2.4;
 float flare=lit(motif,.085)*.081+lit(float2(ax-.044*min(7.37,3.5*sec),motif.y),.031)*.166*(1.-.616*progress);
 stock=ink(stock,gold*(ornament+flare)*ramp(-.285,.189,sec)*1.48);
 float down=.0145*powr(saturate(1.-sec/.695),3.);
 float2 mainUV=uv-float2(0.,down);
 float2 subUV=uv-float2(0.,down*1.66);
 float h=headline.sample(empty,mainUV,level(.968)).r;
 float sm=headline.sample(empty,mainUV,level(3.741)).r;
 float sparkle=exp(-32.6*abs(uv.x-(-.123+sec*.482-.126*(uv.y-.687))));
 float2 d=(uv-float2(.497,.69))*ratio;
 float grain=rand2(floor(xy*.474+.1))*.095;
 float3 rich=mix(float3(1.,.672,.326),float3(1.,.975,.892),saturate(.686-3.64*d.y+grain+sparkle*.578));
 float show=ramp(-.294,.425,sec-.277*uv.x);
 stock=stock*(1.-.329*headline.sample(empty,mainUV-float2(.0016,.0025),level(2.53)).r*show);
 stock=ink(stock,float3(.489,.167,.053)*sm*(.526+sparkle)*show);
 stock=mix(stock,rich,h*show);
 float second=line2.sample(empty,subUV,level(.94)).r;
 float glint=line2.sample(empty,subUV,level(3.2)).r;
 float alpha=ramp(.13,.917,sec);
 stock=ink(stock,float3(.457,.197,.093)*glint*.423*alpha);
 stock=mix(stock,mix(float3(.977,.774,.511),float3(1.,.91,.715),.46+.4*sparkle),alpha*second);
 // 深处散开的灯影，避开眼睛和中心题字。
 float2 tr=uv*float2(16.,27.);
 float gl=.0;
 for(int i=0;i<3;i++){
  float2 cell=tr*float(i+1)+float2(float(i)*9.24+.123*sin(sec+.426*float(i)),(.321+.18*float(i))*sec);
  float h1=rand2(floor(cell));
  float2 delta=fract(cell)-float2(.201+.66*h1,.19+.52*rand2(floor(cell)+11.92));
  float val=lit(delta,.027+.176*powr(h1,27.))*powr(h1,12.)*.57;
  gl+=val*(.679+.388*cos(17.*h1+sec*3.49));
 }
 float avoid=ramp(.767,.872,uv.y)*.376+ramp(.36,.496,abs(q.x))*ramp(.39,.614,uv.y)*.544;
 stock=ink(stock,gl*avoid*(warm?float3(1.,.63,.199):float3(.59,.78,1.)));
 stock+=.0046*(rand2(xy)-.5);
 out.write(float4(stock,1.),g);
}
