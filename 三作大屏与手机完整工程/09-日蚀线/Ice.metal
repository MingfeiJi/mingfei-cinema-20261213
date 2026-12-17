// Ice shares one world-space camera and illumination with the ship. Coordinates
// for ray/plane intersections are local to each crystal, measured in ice radii.
struct Prism {
    float4 p [[position]];
    float3 pos;
    float3 at;
    float3 center [[flat]];
    float3 scale [[flat]];
    float3 spin [[flat]];
    float seed [[flat]];
    float rad [[flat]];
    uint index [[flat]];
    uint face [[flat]];
};
float3 iceSpin(Rock r,constant Params &u){
    return r.spin.xyz+u.time*r.spin.w*float3(.11,.057,.194);
}
float3 unturn(float3 p,float3 a){
    float3 s=sin(a),c=cos(a);
    p.zx=p.zx*c.y-float2(-p.x,p.z)*s.y;
    p.yz=p.yz*c.x-float2(-p.z,p.y)*s.x;
    p.xy=p.xy*c.z-float2(-p.y,p.x)*s.z;
    return p;
}
vertex Prism frost(uint id [[vertex_id]],uint i [[instance_id]],constant Params &u [[buffer(0)]],
                    device const Rock* items [[buffer(1)]],device const IceShape *models [[buffer(2)]]) {
    Rock r=items[i];
    uint k=i%ICE_VARIANTS;
    if(id>=uint(models[k].count))return {float4(0,0,-1,1)};
    float3 c=rockPos(r,u);
    float4 cp=project(c,u);
    float rad=r.pos.w*u.ice;
    if(cp.w<-.5||rad<.0006||length(c)<rad+1.4||
       any(abs(cp.xy)>float2(cp.w+rad*u.focal*3.)))return {float4(0,0,-1,1)};
    float4 src=models[k].corners[id];
    float3 a=iceSpin(r,u);
    float s=r.scale.w;
    float3 stretch=r.scale.xyz*float3(.71+.53*fract(s*8.337),.82+1.13*fract(s*37.34),.77+.48*fract(s*16.37));
    if(i%6==0)stretch*=float3(1.41,.32,1.22);
    if(i%9==2)stretch*=float3(.61,1.37,.89);
    float3 p=c+turn(src.xyz*stretch,a)*rad;
    return {project(p,u),p,src.xyz,c,stretch,a,s,rad,k,uint(src.w)};
}
// For a closed polytope the nearest boundary from inside is the smallest
// non-negative distance to a plane with positive directional derivative.
float4 iceExit(float3 p,float3 dir,device const IceShape &model,thread uint &side){
    float hit=1000.;
    uint next=0;
    for(uint j=0;j<ICE_PLANES;j++){
        float4 plane=model.planes[j];
        float den=dot(plane.xyz,dir);
        float t=(plane.w-dot(plane.xyz,p))/max(den,1.e-6);
        if(j!=side&&den>1.e-5&&t>=-.0003&&t<hit){hit=max(.0,t);next=j;}
    }
    side=next;
    return float4(model.planes[next].xyz,min(hit,4.));
}
float3 iceSky(float3 dir,float3 p,Noise bg,constant Params &u) {
    float f=dot(dir,u.dir);
    float2 uv=float2(dot(dir,u.right),dot(dir,u.up))*u.focal/max(.012,f)+float2(u.offsetX,u.offsetY);
    uv=uv*float2(.5*u.height/u.width,-.5)+.5;
    float fw=1.-smoothstep(.43,.50,max(abs(uv.x-.5),abs(uv.y-.5)));
    float3 seen=reflectedSpace(dir,u);
    if(f>.6&&fw>.0)seen=mix(seen,bg.sample(linearS,uv).rgb,fw*.79);
    // Shadow of the instrument remains local to the flight corridor.
    float sun=dot(dir,u.star);
    float d=length(p-dir*dot(p,dir));
    float vessel=(dot(dir,p)<0.)?(1.-smoothstep(.43,.52,d)):0.;
    seen+=sunwhite*(1.55*pow(saturate(sun),212.)+4.1*pow(saturate(sun),2070.));
    return mix(seen,float3(.015,.023,.029)+amber*.28*u.beacon,vessel);
}
float frontLight(float3 p,constant Params &u) {
    float r=length(cross(p,u.star));
    return (dot(u.star,p)<0.)?smoothstep(.335,.72,r):1.;
}
float cracks(Noise tex,float3 x,float seed,float detail) {
    float2 q=x.xy+x.z*float2(.54,.25)+seed*36;
    q+=.045*flow(tex,q*6.51);
    float grain=nv(tex,q*121.);
    float2 v=nn(tex,q*6.);
    float fault=abs(dot(x,float3(.39,.814,.168))+.13*v.y-.061+(seed-.5)*.84);
    float fissure=exp(-fault*51.)*(.34+.59*grain);
    float cleavage=abs(fract(2.1*x.z+1.87*x.y+.34*v.x+seed*3.)-.5);
    float seams=exp(-cleavage*131.)*(.25+.81*grain);
    float bubbles=smoothstep(.79,.98,grain)*.44;
    float iceDust=smoothstep(.32,.91,fbm(tex,q*22,4));
    return detail*(fissure+.68*seams+bubbles)+iceDust*.19;
}
fragment half4 crystal(Prism h [[stage_in]],constant Params &u [[buffer(0)]],
                       device const IceShape* models [[buffer(1)]],Noise tex [[texture(0)]],Noise bg [[texture(2)]]) {
    device const IceShape& model=models[h.index];
    float3 p=h.at,v=normalize(u.eye-h.pos),l=u.star;
    uint side=h.face;
    float3 n=normalize(turn(model.planes[side].xyz/h.scale,h.spin));
    float2 tp=h.at.xy+.351*h.at.z+h.seed;
    float3 diff=float3(flow(tex,tp*8.),nv(tex,tp*6.)-.5);
    float speck=nv(tex,tp*53.)-.5;
    n=normalize(n+.074*diff+.003*speck);
    if(dot(n,v)<0)n=-n;
    float3 r=reflect(-v,n);
    float seed=h.seed;
    float diameter=h.rad*u.focal*u.height/max(1.,distance(u.eye,h.center));
    float detail=smoothstep(4.,46.,diameter);
    float nv1=saturate(dot(n,v)),nl=dot(n,l);
    float glint=saturate(dot(r,l));
    float ref=.021+.978*pow(1.-nv1,5.);
    float3 sky=iceSky(r,h.pos,bg,u);
    float edge=0.;
    float3 attenuation=float3(1.);
    float3 trans=refract(-v,n,.76336);
    float3 spectral=float3(.97,.48,.24)*(.67+.86*seed);
    float len=0.,internal=0.;
    float3 through=0.;
    float crack=cracks(tex,p,seed,detail);
    if(diameter>3.) {
        float minD=5.;
        float3 chamfer=n;
        for(uint a=0;a<ICE_PLANES;a++) {
            float4 plane=model.planes[a];
            if(a!=side&&plane.w-dot(plane.xyz,p)<minD){
                minD=plane.w-dot(plane.xyz,p);
                chamfer=plane.xyz;
            }
        }
        edge=exp(-max(0.,minD)*min(104.,diameter*1.69));
        // The physical bevel is thin; its brightness depends on the adjacent
        // face, rather than on a uniform outline around every polygon.
        float3 n2=normalize(turn(chamfer/h.scale,h.spin));
        float3 rounded=normalize(n+n2*edge*.74);
        float lock=dot(reflect(-v,rounded),l);
        float glow=pow(saturate(lock),82.)*3.1;
        sky=mix(sky,iceSky(reflect(-v,rounded),h.pos,bg,u)+sunwhite*glow,edge);
        edge*=.073+pow(saturate(dot(n2,l)),5.)*1.47+glow+crack*.56;
        for(int bounce=0;bounce<4;bounce++) {
            float3 rd=unturn(trans,h.spin)/h.scale;
            float4 hit=iceExit(p,rd,model,side);
            p+=hit.w*rd;
            len+=hit.w;
            float3 cut=normalize(turn(hit.xyz/h.scale,h.spin));
            attenuation*=exp(-spectral*hit.w);
            float3 route=refract(trans,-cut,1.31);
            if(dot(route,route)>.5) {
                float fresnel=.018+.982*pow(1.-saturate(dot(route,cut)),5.);
                float3 f=iceSky(route,h.pos,bg,u);
                if(detail>.23) {
                    float3 dispersion=normalize(cut+float3(.017,.014,.02))*.009;
                    f.r=mix(f.r,iceSky(normalize(route+dispersion),h.pos,bg,u).r,detail);
                    f.b=mix(f.b,iceSky(normalize(route-dispersion),h.pos,bg,u).b,detail);
                }
                through+=attenuation*f*(1.-fresnel);
                if(bounce==0)crack+=.38*cracks(tex,p,seed,detail);
                break;
            }
            // Total internal reflection. A small rough fraction scatters out.
            through+=.052*attenuation*iceSky(cut,h.pos,bg,u);
            internal+=1.;
            trans=reflect(trans,cut);
        }
    }else{
        float3 d=normalize(h.pos-h.center);
        len=.22+saturate(dot(d,v));
        float3 bent=normalize(trans+.4*(n-d));
        through=exp(-spectral*len)*iceSky(bent,h.pos,bg,u);
    }
    float rim=pow(1.-nv1,2.);
    float wrap=pow(saturate(-nl),2.);
    float back=pow(saturate(dot(-v,l)),7.);
    float scatter=1.-exp(-len*.85);
    float sun=dawn(h.center,u)*frontLight(h.pos,u);
    float3 tint=mix(float3(.18,.51,.72),float3(.61,.81,.88),seed);
    float3 inner=tint*scatter*(.012+.043*wrap+.035*back+.077*crack);
    float3 micro=crack*(.034*tint+.27*sunwhite*(saturate(nl)+.48*wrap));
    float3 color=mix(through*.76,sky,ref)+inner+micro;
    color+=tint*(.007+.17*edge+.060*rim)*(.42+.39*back+.19*seed);
    color+=tint*(.0046*internal)+tint*(.013+.134*crack)*saturate(nl);
    color*=.106+.894*sun;
    // Keep broad facets dark enough to separate the fine glint from the transmitted ray.
    float brdf=(.32*pow(glint,38.)+1.31*pow(glint,140.)+10.*pow(glint,1510.));
    color+=sun*sunwhite*brdf*(.5+.44*detail);
    color+=.009*blue*(edge+rim)+u.beacon*amber*.19/(.6+dot(h.pos,h.pos));
    if(u.shot==5){
        float3 northSky=float3(.13,.57,.65);
        float f=saturate(dot(n,normalize(u.up-.4*u.right)));
        float scatter= (.0026+.024*edge+.011*rim+.023*crack)*(.23+.77*f);
        color+=northSky*scatter;
    }
    if(u.shot==6){
        float flash=shimmer(h.center,seed,u);
        color+=flash*(.039+.29*edge+.42*rim+.21*crack)*mix(blue,sunwhite,seed);
    }
    // Thin internal faults. The closest fragment catches a brief reflection of
    // the probe's third pulse before everything passes into the shadow cone.
    if(detail>.21){
        float3 q=h.at;
        float2 fractureUV=float2(q.x+.46*q.y+.23*q.z,q.z-.42*q.y)+seed*8.7;
        float frostfield=fbm(tex,fractureUV*12.,5);
        float2 facet=flow(tex,fractureUV*5.);
        float scratch=exp(-58.*abs(fract(1.92*fractureUV.x+facet.x*.17+.029*frostfield)-.5));
        float branch=exp(-86.*abs(fract(4.2*fractureUV.y-facet.y*.64+.15*frostfield)-.5));
        float m=smoothstep(.38,.66,frostfield);
        float refi=pow(saturate(dot(normalize(n+.073*float3(facet,.0)),l)),9.);
        float strata=.17*scratch+.083*branch+.064*smoothstep(.59,.75,frostfield);
        color+=detail*(.27+.7*m)*sun*tint*(.19+refi+.37*rim)*strata;
        if(h.index==233&&u.shot==2&&diameter>93.){
            float pulse=exp(-abs(u.time-16.026)*6.1);
            float2 off=float2(dot(h.pos-h.center,u.right),dot(h.pos-h.center,u.up))/h.rad;
            float2 a=off-float2(-.04+.38*(u.time-16.),.047);
            float raylet=pow(saturate(dot(normalize(reflect(-v,n)),normalize(h.center))),6.);
            float d=length(a);
            float3 arc=exp(-abs(float3(d)-float3(.179,.159,.138)) * 29.);
            color+=sun*float3(.29,.61,.89)*detail*(m*.092+.19*strata+.098*rim);
            color+=sun*pulse*(amber*(2.6*exp(-d*19.)+8.*exp(-d*d*1950.)+.035*raylet)+arc*.12);
        }
    }
    return half4(half3(color),half(blurRadius(h.pos,u)));
}
