// 《一眼汴京》实拍式调色。所有格都来自 Blender，不插值、不扭曲画面。
#include <metal_stdlib>
using namespace metal;
struct Frame {uint index,story,width,height;};
constexpr sampler lens(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear);
float ramp(float a,float b,float t){return smoothstep(0.f,1.f,(t-a)/(b-a));}
float luma(float3 rgb){return dot(rgb,float3(.2126,.7152,.0722));}
float grain(float2 xy){float3 p=fract(float3(xy.xyx)*float3(.1031,.11369,.13787));p+=dot(p,p.yzx+31.32);return fract((p.x+p.y)*p.z);}
float3 screen(float3 a,float3 b){return 1.-(1.-a)*exp(-b);}
float3 spread(texture2d<float> m,float2 p,float k,float limit){
 float3 s=m.sample(lens,p,level(k+(m.get_width()>2400?1.0:0.))).rgb;
 float y=luma(s);float warm=saturate((s.r-s.b)*1.73);
 return powr(max(s,0.),float3(1.46))*ramp(limit-.18,limit+.15,y+.14*warm);
}
kernel void lettering(texture2d<float> image [[texture(0)]],texture2d<float> font1 [[texture(1)]],texture2d<float> font2 [[texture(2)]],texture2d<float,access::write> out [[texture(3)]],constant Frame &p [[buffer(0)]],uint2 g[[thread_position_in_grid]]){
 if(g.x>=p.width||g.y>=p.height)return;
 float2 xy=float2(g)+.5,uv=xy/float2(p.width,p.height);
 float j=float(p.index);
 float3 original=image.sample(lens,uv,level(0)).rgb;
 float3 fine=image.sample(lens,uv,level(1.3)).rgb;
 float lum=luma(original);
 float3 c=original+clamp((original-fine)*.149,float3(-.022),float3(.022))*(.35+.65*ramp(.03,.45,lum));
 float water=step(41.99,j)*step(j,255.1);
 float copper=ramp(.074,.441,original.r-original.b);
 float face= (1.-water)*ramp(252.,324.,j)*ramp(346.,320.,j);
 float closeup= (j<42.?ramp(39.,20.,j):ramp(300.,337.,j));
 float y=luma(c);
 float expd=1.-.034*copper-.035*closeup;
 c=mix(float3(y),c,expd);
 float low=1.-ramp(.006,.369,y);
 float3 slate=mix(float3(.011,.021,.046),float3(.007,.011,.026),water);
 c+=slate*low;
 c+=float3(-.022,.004,.015)*copper*(1.-water)*ramp(.042,.21,y);
 c+=float3(-.012,.006,.026)*(1.-water)*ramp(.651,.253,y)*ramp(.02,.29,y);
 c+=.031*sin(5.62*(y-.375))*min(1.,y*4.)*(1.-.86*ramp(.55,.871,y));
 float3 glow=spread(image,uv,2.25,.65)*.046+spread(image,uv,3.83,.63)*.076+spread(image,uv,5.25,.63)*.076+spread(image,uv,6.79,.57)*.052;
 glow*=float3(1.29,.917,.68)*(.4+water*.74+face*.33);
 c=screen(c,glow);
 float2 axis=p.width>p.height?(uv-float2(.465,.552))*float2(1.7777778,1.):(uv-float2(.499,.487))*float2(1.,1.7777778);
 // 镜头由灯的倒影接到灯本身。只抬亮灯芯与周围的空气，灯和机位保留原来的轨迹。
 float lift=ramp(34.6,41.6,j)*ramp(49.2,42.,j);
 float3 hot=spread(image,uv,6.12,.621)*.193+spread(image,uv,7.4,.432)*.67;
 float d=length(axis);
 float gold=exp(-powr(d*3.37,2.));
 float cross=exp(-powr(abs(axis.y)*36.,1.35)-abs(axis.x)*3.39);
 float air=exp(-powr(d*1.8,2.));
 c=screen(c,lift*(hot*float3(1.15,.801,.53)+float3(1.,.702,.363)*(gold*.271+cross*.124+air*.132)));
 float shade=.111+.18*closeup;
 float edge=dot((uv-.5)*(p.width>p.height?float2(1.3,1.):float2(1.,1.3)),(uv-.5)*(p.width>p.height?float2(1.3,1.):float2(1.,1.3)));
 c*=1.-shade*ramp(.031,.585,edge);
 float stock=grain(xy+float(p.index%59)*float2(37.,17.))-grain(xy.yx-float(p.index%89)*float2(46.,.77));
 c+=stock*.0058;
 out.write(float4(c,1.),g);
}
