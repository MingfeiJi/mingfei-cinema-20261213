#include <metal_stdlib>
using namespace metal;
struct Params{float t;int frame;};
struct Dot{float4 position [[position]];float size [[point_size]];float3 color;};
float rnd(float p){p=fract(p*.1031f);p*=p+33.33;p*=p+p;return fract(p);}
float2 turn(float2 xy,float a){return float2(cos(a)*xy.x-sin(a)*xy.y,sin(a)*xy.x+cos(a)*xy.y);}
float curve(float a,float b,float t){return smoothstep(0.,1.,(t-a)/(b-a));}
float gate(float t,float a,float b,float c,float d){return curve(a,b,t)*curve(d,c,t);}
vertex Dot ribbon(uint id [[vertex_id]],constant Params &u [[buffer(0)]]){
 Dot o;float t=(u.t-28.05)/4.65;
 float a=rnd(float(id)*.207+26.3),b=rnd(float(id)*.031+71),c=rnd(float(id)*.09+6.),d=rnd(float(id)*.119+8.);
 float g=float(id%5)-2., v=float((id/5)%773)/772.;
 v=mix(v,(floor(v*9.)+.5)/9.,.955*step(.45,b));float band=curve(.12,.48,t),collapse=curve(.26,.85,t),fold=curve(.33,.7,t);
 float drift=b*.6+.2;float dust=(1.-c)*(1.-c)*(1.-c);
 float x=(a-.5)*7.85+.34*(1.-band);
 float twist=1.65*x-8.6*t+1.27*v;
 float r=.44*v+.18+g*.14;
 float3 tape=float3(x, mix(.176*g,(r+.32)*sin(twist)+.41*sin(2.*x+8.*t),band),band*1.32*cos(twist)*r);
 tape+=float3(0.,.17+g*.16,0.)*sin(t*8.)*band;
 float angle=6.283185*a+3.65*t+4.6*v;
 float radius=(.135+.58*pow(v,.81)+.047*g)+.033*sin(angle*3.+5.*t+g*.32);
 float3 spiral=float3(radius*cos(angle),radius*sin(angle),1.82*(v-.45)+.33*cos(angle*2.+4.*t));
 spiral.yz=turn(spiral.yz,.31*(1.-collapse));spiral.xy=turn(spiral.xy,2.3*t);
 float3 p=mix(tape,spiral,fold);
 p+=float3((b-.5)*.53,(d-.5)*1.27,(c-.5)*.44)*(.009+dust*1.37)*(.27+.36*band);
 p.xy=turn(p.xy,band*(.42*sin(2.3+t*5.1)+.07));
 float z=p.z+3.55-.64*band-3.*curve(.44,1.,t);
 float2 xy=2.06*p.xy/max(.012,z);
 xy+=mix(float2(.03,-.08),float2(-.62,-.32),curve(.54,.91,t));
 float open=curve(.045,.28,t);
 float life=curve(.06,.3,z)*curve(.001,.11,t-abs(a-.5)*.17)*curve(.99,.865,t);
 float power=(.085+pow(d,7.)*.91)*(.73+.27*sin(21.*t+6.*b))*(.79+.38*dust);
 float coc=clamp(.06*abs(1.-2.6/max(.08,z))*26.,0.,9.);
 float sz=1.3+max(.2,4.65/max(.12,z))*(.36+.96*c)+coc;
 float3 cold=float3(.29,.72,1.3), hot=float3(1.24,.537,.116);
 float3 hue=mix(hot,cold,smoothstep(.24,.88,v+g*.098+.18*sin(angle*2.)));
 o.color=hue*power*life*(min(1.,z*.6))*(1./(1.+coc*.82))*mix(.38,1.,open);
 o.position=float4(xy*float2(.5625,1.),.5,1.);o.size=clamp(sz,1.,22.);return o;
}
fragment half4 spark(Dot h [[stage_in]],float2 pt [[point_coord]]){
 float2 q=pt*2.-1.;float m=dot(q,q);
 return half4(half3(h.color*max(0.,exp(-m*3.8)-.022)),1.);
}
constexpr sampler lin(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear);
constexpr sampler clear(coord::normalized,address::clamp_to_zero,filter::linear);
float3 letters(float3 bg,texture2d<float> ty,float2 pix,float2 base,float2 y,int mask,float mixa,float slide=0){
 float2 pt=pix-base;pt.y-=slide;
 if(mixa<=0.||pt.y<y.x||pt.y>y.y)return bg;
 float2 uv=pt/float2(1536.,1200.);
 float ink=ty.sample(clear,uv,level(0)).r;
 float shade=ty.sample(clear,uv-float2(.0008,.0022),level(0)).r;
 float3 silk=mask==1?float3(.99,.827,.577):float3(1.,.979,.91);
 if(mask==2)silk=float3(.85,.844,.82);
 return mix(bg*(1.-.5*shade*mixa),silk,mixa*ink);
}
kernel void grade(constant Params &u [[buffer(0)]],texture2d<float> src [[texture(0)]],texture2d<float> fx [[texture(1)]],texture2d<float> art [[texture(2)]],texture2d<float,access::write> out [[texture(3)]],uint2 p [[thread_position_in_grid]]){
 float2 pix=float2(p)+.5,uv=pix/float2(1920.,1080.),q=(uv-.5)*float2(1.7777778,1.);
 float t=u.t,hit=exp(-abs(t-2.)*10.5),paper=exp(-abs(t-17.)*10.7);
 bool city=t>=2.&&t<17.,piano=t>=17.&&t<28.8;
 float2 at=uv;
 float k=hit*.105+paper*.066;
 float pos=dot(q,q);
 at-=k*(uv-.5)*(.9+pos);
 // 乐谱上的三个标记逐个显现，轻微推近并依次把视线引到两行谱。
 bool notePage=u.frame>=640&&u.frame<723;
 float2 note=float2(.361,.296);float inkFocus=0.;
 if(notePage){
   float step23=curve(21.78,22.143,t),step34=curve(22.332,22.73,t);
   float f=curve(20.96,24.53,t);
   float mag=1.526+.147*f;
   float cx=.496+.086*step23-.056*step34;
   float move=curve(21.33333,21.68,t)*(1.-curve(23.73,24.1,t));
   at=mix(uv,float2((uv.x-.5)/mag+cx,uv.y/mag+.2015),move);
   note=mix(mix(note,float2(.766,.309),step23),float2(.441,.526),step34);
   inkFocus=gate(t,21.26,21.43,23.09,23.83);
 }
 float3 col=src.sample(lin,at,level(k*28.)).rgb;
 if(notePage){
  float2 dist=(at-note)*float2(1.778,1.);
  float glint=exp(-dot(dist,dist)*69.);
  col*=1.-inkFocus*.143*(1.-glint)*(.4+.6*curve(.13,.78,length(dist)));
  col=mix(col,1.-(1.-col)*float3(.71,.84,.99),glint*inkFocus*.65);
 }
 if(k>.001){
  float3 m=0;
  for(int a=1;a<=7;a++)m+=src.sample(lin,at+(uv-.5)*k*float(a)/7.,level(k*18.)).rgb;
  col=(col+m)*.125;
 }
 if(city){
  col=(col-.428)*float3(1.059,1.077,1.083)+.437;
  col+=float3(-.01,.018,.032)*(1.-smoothstep(.05,.47,col.r));
  col+=.065*max(float3(0),src.sample(lin,at,level(5.)).rgb-.5);
  col*=1.-.112*pos;
  if(t>=8.732&&t<10.5){col=mix(col,float3(dot(col,float3(.255,.641,.104))),.08);col+=float3(-.011,.014,.029);}
 }else if(!piano){col=(col-.26)*1.045+.256;col*=1.-.065*pos;}
 float3 aurora=0.;
 if(t>=28.05&&t<32.7){
  float3 ink=fx.sample(lin,uv,level(0)).rgb;
  float3 bloom=fx.sample(lin,uv,level(2.)).rgb*.76+fx.sample(lin,uv,level(4.)).rgb*.67+fx.sample(lin,uv,level(6.)).rgb*.9+fx.sample(lin,uv,level(8.)).rgb*.43;
  float enter=curve(28.1,28.66,t-.14*length(q));if(t>=28.8)enter=1.;
  float spin=curve(30.5,31.98,t);
  float weight=enter*curve(32.53,32.0,t);
  float2 s=q+float2(.307,-.16)*spin;
  float3 black=float3(.006,.014,.034)+float3(.022,.079,.10)*exp(-dot(s,s)*4.);
  float3 fire=float3(1.,.48,.12)*exp(-abs(t-32.)*4.)*(.13+.85*exp(-length(s)*4.)+2.4*exp(-length(s)*21.)+.4*exp(-abs(s.y)*260.-abs(s.x)*3.));
  float3 light=1.-exp(-(3.5*ink+4.3*bloom+1.72*fire));
  col=mix(col,black,weight);col=1.-(1.-col)*(1.-light);
 }
 col+=float3(1.,.837,.61)*hit*(.24+.88*exp(-3.*pos));
 col+=float3(.96,.94,.85)*paper*.48;
 float g=gate(t,2.22,2.9,5.18,5.8);
 if(g>0.){
  col*=1.-.66*g*curve(.41,.92,uv.y)*curve(.73,.26,uv.x);
  col=letters(col,art,pix,float2(114,745),float2(7,79),1,g,18*(1-g));
  col=letters(col,art,pix,float2(114,745),float2(80,220),0,g,26*(1-g));
 }
 float shot=gate(t,8.732,8.96,10.24,10.49);
 if(shot>0.){col*=1.-.51*shot*curve(.69,.91,uv.y)*curve(.43,.06,uv.x);col=letters(col,art,pix,float2(111,-51),float2(950,1068),1,shot,8.*(1.-shot));}
 float v=gate(t,14.55,15.,16.54,16.94);
 if(v>0.){col*=1.-.66*v*curve(.56,.92,uv.y);col=letters(col,art,pix,float2(192,532),float2(259,398),0,v,12.*(1.-v));}
 float l=gate(t,32.48,32.95,35.21,35.95);
 if(l>0.){col*=1.-.6*l*curve(.54,.93,uv.y)*curve(.58,.13,uv.x);col=letters(col,art,pix,float2(112,284),float2(430,668),0,l,14.*(1.-l));}
 float end=gate(t,53.64,54.92,58.25,58.96);
 if(end>0.){
   col*=1.-.63*end*curve(.64,.97,uv.y);
   float2 p2=pix-float2(1440.,805.);
   col=letters(col,art,p2+float2(768.,805.),float2(0),float2(704,850),0,end,18*(1-end));
   col=letters(col,art,p2+float2(768.,805.),float2(0),float2(850,939),1,end,18*(1-end));
   col=letters(col,art,pix,float2(192,-123),float2(1081,1198),2,end*.84);
 }
 col*=curve(59.,58.22,t);out.write(float4(saturate(col),1.),p);
}
