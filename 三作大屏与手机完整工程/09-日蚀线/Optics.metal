// Integrate the shutter, gather a disk of confusion, then scatter light in the lens.
kernel void integrate(Noise src [[texture(0)]],texture2d<float,access::read_write> dst [[texture(1)]],constant Params&u [[buffer(0)]],uint2 p [[thread_position_in_grid]]) {
    if(p.x>=u.width||p.y>=u.height)return;
    float4 s=src.read(p);
    float3 c=s.rgb;
    if(s.a>.71) {
        float2 wh=float2(u.width,u.height);
        float t=hash(float2(p)+u.step*3)*6.28;
        float2 direction=float2(sin(t),cos(t));
        float weight=1.;
        int samples=min(32,int(s.a*2)+9);
        for(int i=0;i<samples;i++){
            direction=float2(-.73737*direction.x-.67549*direction.y,.67549*direction.x-.73737*direction.y);
            float r=s.a*sqrt((i+.5)/samples);
            float4 x=src.sample(linearS,(float2(p)+.5+direction*r)/wh);
            float m=.12+.88*smoothstep(-1.,1.,x.a-r);
            c+=x.rgb*m;weight+=m;
        }
        c/=weight;
    }
    c=clamp(c,0.,45.);
    if(u.step>0)c+=dst.read(p).rgb;
    if(u.step==u.nsteps-1)c*=u.exposure/u.nsteps;
    dst.write(float4(c,1.),p);
}
float3 spread(Noise t,float2 uv,float lod) {
    constexpr sampler mip(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear);
    float2 step=exp2(lod)*.65/float2(t.get_width(),t.get_height());
    float3 a=t.sample(mip,uv+step,level(lod)).rgb+t.sample(mip,uv-step,level(lod)).rgb;
    step.x=-step.x;
    return .25*(a+t.sample(mip,uv+step,level(lod)).rgb+t.sample(mip,uv-step,level(lod)).rgb);
}
float3 film(float3 x) {
    x=max(float3(0),x-.00095);
    float3 curve=(x*(2.51*x+.06))/(x*(2.43*x+.59)+.14);
    float y=dot(curve,float3(.2126,.7152,.0722));
    curve=mix(curve,float3(y),.037);
    return pow(saturate(curve),float3(.4545));
}
kernel void develop(Noise pr [[texture(0)]],texture2d<float,access::write> dst [[texture(1)]],Noise type [[texture(2)]],constant Params&u [[buffer(0)]],uint2 p [[thread_position_in_grid]]) {
    if(p.x>=u.width||p.y>=u.height)return;
    float2 wh=float2(u.width,u.height),uv=(float2(p)+.5)/wh;
    float2 q=ndc(float2(p)+.5,u);
    float vignette=1.-.081*dot(q,q);
    float2 fringe=(uv-.5)*length(uv-.5)*.0016;
    float3 radiance=pr.read(p).rgb;
    radiance.r=pr.sample(linearS,uv+fringe).r;
    radiance.b=pr.sample(linearS,uv-fringe).b;
    float adj=log2(u.width/1920.);
    float3 bloom=spread(pr,uv,max(1.,2.1+adj))*.046+spread(pr,uv,3.86+adj)*.062+spread(pr,uv,5.7+adj)*.105+spread(pr,uv,7.3+adj)*.097;
    float3 col=(radiance*.873+bloom*float3(1.04,1.,1.03))*vignette;
    float sd=dot(u.dir,u.star);
    if(sd>.55) {
        float2 lamp=u.focal*float2(dot(u.star,u.right),dot(u.star,u.up))/sd+float2(u.offsetX,u.offsetY);
        float2 a=q-lamp;
        float l=length(a);
        float visible=smoothstep(-.017,.027,length(cross(u.star,u.primary))-1.);
        float horiz=abs(a.y);
        float3 streak=float3(.51,.64,1.)*(.065*exp(-horiz*127.)+.186*exp(-horiz*630.))*exp(-abs(a.x)*1.65);
        float phi=atan2(a.y,a.x);
        float rays=.33*pow(abs(cos(phi*5+.4)),140.)*exp(-l*4.6);
        float3 ghost=0;
        for(int i=0;i<5;i++) {
            float rad=.04+i*.035;
            float h=length(q+lamp*(.48+i*.32));
            ghost+=(.008*exp(-abs(h-rad)*190)+.009*(1.-smoothstep(rad*.85,rad,h)))*mix(blue,amber,float(i%2));
        }
        col+=visible*(streak+ghost+sunwhite*rays+sunwhite*.012*exp(-l*.96));
    }
    float3 image=film(col*1.25);
    // Reserve a soft shoulder for the scintillation and the last solar crescent.
    image-=.026*smoothstep(.77,1.,image);
    image+=.008*(1.-image);
    float grain=hash(float2(p)+float2(u.frame%137,u.frame%331))-.5;
    image+=grain*(.011+.019*image.g);
    if(u.title>0) {
        float2 st=(q-float2(1.12,-.46))/float2(1.27,.423);
        float alpha=type.sample(linearS,st*float2(1,-1)+.5).r;
        image=mix(image,float3(.96,.882,.748),alpha*u.title);
    }
    dst.write(float4(saturate(image)*u.fade,1),p);
}
