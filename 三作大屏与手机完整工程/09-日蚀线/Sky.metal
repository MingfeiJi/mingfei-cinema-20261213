// Linear scene-referred radiance. Distant bodies use one planetary radius as unit.
constant float PI=3.14159265359;
constant float3 amber=float3(1,.53,.20),sunwhite=float3(1,.82,.61),blue=float3(.27,.61,1);
constant float3 black=float3(.00026,.00064,.00132);
constant sampler repeatS(coord::normalized,address::repeat,filter::linear);
constant sampler linearS(coord::normalized,address::clamp_to_edge,filter::linear);
float hash(float2 p){
    float3 h=fract(p.xyx*float3(.1031,.1030,.0973));
    h+=dot(h,h.yzx+33.33);
    return fract((h.x+h.y)*h.z);
}
float2 hash2(float2 p){
    float3 h=fract(p.xyx*float3(.1031,.1030,.0973));
    h+=dot(h,h.yzx+33.33);
    return fract((h.xx+h.yz)*h.zy);
}
kernel void noiseGrid(texture2d<float,access::write> dest [[texture(0)]],uint2 p [[thread_position_in_grid]]) {
    dest.write(float4(hash2(float2(p)),hash2(float2(p)+170)),p);
}
#define Noise texture2d<float>
float2 nn(Noise n,float2 p){return n.sample(repeatS,(p+.5)/1024.).xy;}
float nv(Noise n,float2 p){return nn(n,p).x;}
float fbm(Noise n,float2 p,int steps=5){
    float a=.5,t=0;
    for(int i=0;i<steps;i++){
        t+=a*nv(n,p);
        p=float2(p.x*1.73+p.y*1.12,p.y*1.73-p.x*1.12)+1.5;
        a*=.52;
    }return t;
}
float2 flow(Noise n,float2 p){
    return nn(n,p)*.53+nn(n,p*2.08)*.265+nn(n,p*4.22)*.13+nn(n,p*8.51)*.075-.5;
}
float bandshape(float x,float a,float b,float e){return smoothstep(a-e,a+e,x)*(1-smoothstep(b-e,b+e,x));}
// At grazing angles the radial footprint spans many narrow bands. Integrate
// their variance into a smooth floor before undersampling becomes visible.
float bandNoise(Noise n,float r,float freq,float aa,float row) {
    float g=nv(n,float2(freq*r,row))-.5;
    return g*(1.-smoothstep(.24,1.22,aa*freq));
}
float ringProfile(Noise n,float x,float aa){
    float b=.15*bandshape(x,1.18,1.402,.036+aa)+.44*bandshape(x,1.37,1.598,.009+aa)
           +.86*bandshape(x,1.61,1.997,.005+aa)+.61*bandshape(x,2.053,2.32,.004+aa)
           +.16*bandshape(x,2.336,2.46,.012+aa)+.47*bandshape(x,2.47,2.482,.0016+aa)
           +.053*bandshape(x,2.5,2.70,.092+aa);
    b*=1.-.86*bandshape(x,1.854,1.872,.001+aa)-.99*bandshape(x,2.216,2.232,.001+aa);
    b*=1.-.71*bandshape(x,1.72,1.729,.001+aa);
    float density=.689+.46*bandNoise(n,x,55.,aa,3.)+.36*bandNoise(n,x,244.,aa,11.);
    density+=.33*bandNoise(n,x,677.,aa,4.)+.24*bandNoise(n,x,1391.,aa,27.);
    float wake=.17*bandshape(x,1.779,1.816,.01+aa);
    return saturate((b+wake)*density);
}
float2 swirl(float2 p,float2 centre,float2 radii,float spin) {
    float2 q=(p-centre)/radii;
    float theta=spin*exp(-dot(q,q)*1.15);
    float2 d=float2(cos(theta)*q.x-sin(theta)*q.y,sin(theta)*q.x+cos(theta)*q.y);
    return centre+d*radii;
}
// Differential rotation shears each latitude. Eddies stretch with the shear.
// Two layers share a velocity field, but the high cloud has a shallower shadow.
float3 jets(Noise tex,float2 uv,float t,float3 n,float3 east,float3 north,float3 light){
    float2 centre=float2(.092+.006*sin(.08*t),.404);
    float2 p=uv;
    p.x+=.0031*t+.012*sin(77*p.y+.003*t);
    p.y+=.008*sin(p.x*11.+p.y*4.)+.004*cos(p.x*21.-p.y*7.);
    p+=float2(.007,.003)*flow(tex,p*float2(32,47.));
    float2 largeEye=float2(-.19,.108);
    float2 southEye=float2(.232,-.352);
    float2 hurricane=float2(.148,.061);
    float2 p0=p;
    p=swirl(p,centre,hurricane,5.74+t*.006);
    p=swirl(p,largeEye,float2(.263,.114),-4.76);
    p=swirl(p,southEye,float2(.121,.073),4.21);
    p=swirl(p,centre+float2(.161,-.058),float2(.054,.035),-2.37);
    p=swirl(p,largeEye+float2(-.24,-.019),float2(.081,.051),2.07);
    p=swirl(p,largeEye+float2(.23,.092),float2(.059,.047),2.5);
    p=swirl(p,float2(.27,.613),float2(.181,.073),-2.71);
    float2 w=flow(tex,p*float2(21.,36.));
    float2 q=p+w*float2(.038,.027);
    q+=flow(tex,q*float2(43,92))*float2(.024,.017);
    q+=flow(tex,q*float2(186.,279.))*float2(.0047,.004);
    float2 loft=q+float2(.0013*t,0.);
    float high=fbm(tex,loft*float2(78.,141.),5);
    float plume=fbm(tex,q*float2(29.,97.),5);
    float ridge=fbm(tex,q*float2(19.,340.),5);
    float lat=q.y+.004*(plume-.5)+.0017*(ridge-.5);
    float rust=nv(tex,float2(18.,24*lat))*.44+nv(tex,float2(37.,8.*lat))*.39+.25*plume;
    float band=nv(tex,float2(4,30.*lat))*.27+nv(tex,float2(9,132.*lat))*.23+.27*plume+.32*ridge;
    float lattice=pow(saturate(.91-abs(sin(31.82*lat-.4))),2.);
    float3 low=mix(float3(.047,.094,.151),float3(.405,.172,.074),smoothstep(.37,.67,rust));
    float3 highColor=mix(float3(.69,.642,.495),float3(.92,.766,.564),smoothstep(.36,.72,rust));
    float3 col=mix(low,highColor,smoothstep(.336,.71,band+.047*lattice));
    float r=length((p0-centre)/hurricane)+.072*(plume-.5);
    float jr=length((p0-largeEye)/float2(.263,.114))+.099*(plume-.5);
    float gyre=exp(-r*r*1.37),red=exp(-jr*jr*1.76);
    float rim=exp(-abs(r-.32)*17.)+.41*exp(-abs(jr-.49)*22.);
    float veils=fbm(tex,q*float2(146.,370.),4);
    col=mix(col,float3(.75,.365,.11)*(.47+.69*veils+.24*plume),gyre*.64+red*.73);
    col+=float3(.27,.24,.21)*rim*(.47+plume);
    col*=1.-.58*(1.-smoothstep(.147,.31,r));
    col=mix(col,float3(.26,.415,.55),.62*smoothstep(.59,1.12,abs(uv.y)));
    // Use height derivatives in the sphere's tangent plane, with a small
    // geometric scale to keep the gas soft except at the terminator.
    float3 dx=dfdx(n),dy=dfdy(n);
    float height=(.33*high+.52*band+.15*plume);
    float3 ax=cross(dy,n),ay=cross(n,dx);
    float det=dot(dx,ax);
    float3 slope=(dfdx(height)*ax+dfdy(height)*ay)*sign(det)/max(1.e-9,abs(det));
    float fold=clamp(dot(light,slope)*.0011,-.36,.39);
    float edgeShade=1.-fold*smoothstep(-.06,.11,dot(n,light));
    float detail=.814+.22*plume+.19*veils+.26*(high-.55);
    col*=detail*edgeShade;
    // Sheared cirrus filaments cast long shadows into the lower bands.
    // Attenuate the finest component as the camera pulls out to the full disc.
    float2 upper=p0+flow(tex,p0*float2(21.,33.))*float2(.022,.014);
    float2 tape=(.55*upper+.45*q)*float2(48.,291.);
    tape+=2.2*flow(tex,tape*.61);
    float filament=fbm(tex,tape,4);
    float reads=1.-smoothstep(.34,1.74,length(fwidth(tape)));
    float2 tilt=float2(dot(east,light),dot(north,light));
    float2 pen=tape+tilt*float2(.12,.44);
    float cast=smoothstep(.36,.72,fbm(tex,pen,3));
    float gap=filament-.5;
    float billow=smoothstep(.4,.72,filament);
    float cover=.4+.6*reads;
    col*=clamp(1.+(.35*gap+.24*(billow-cast)-.054)*cover,.69,1.21);
    col=mix(col,highColor,.18*smoothstep(.54,.78,high));
    float top=smoothstep(.54,.78,filament)*(.16+.31*gyre+.23*red);
    col=mix(col,float3(.926,.84,.7),cover*top);
    return col;
}
float3 nightGlow(Noise tex,float2 uv,float mu,float lt,float time) {
    // A curtain suspended over the magnetic latitudes, foreshortened near the horizon.
    float2 a=float2(uv.x+time*.006,uv.y);
    float lane=.465+.092*sin(2.71*a.x+.34)+.018*sin(a.x*9.81)
               +.068*(fbm(tex,float2(a.x*8.7,time*.008),4)-.5);
    float h=a.y-lane;
    float rays=fbm(tex,float2(a.x*86.+h*8.,time*.15),4);
    float cell=pow(saturate(.5+.5*sin(41.*a.x+5*rays+time*.16)),1.8);
    float strength=(.27+.5*cell+.44*pow(rays,2.))*smoothstep(.14,.41,mu);
    float tail=exp(-abs(h)*(h>0?19.:141.));
    float3 band=mix(float3(.049,.36,.295),float3(.154,.071,.34),smoothstep(.016,.08,h));
    float3 color=band*(tail*.079+.065*exp(-abs(h)*131.))*strength;
    return color*(1.-smoothstep(-.54,-.093,lt));
}
float3 stars(float2 p,float s){
    float2 id=floor(p),d=fract(p)-.5;
    float2 r=hash2(id);
    d+=.72*(r-.5);
    float l=dot(d,d);
    float st=pow(hash(53+id),15.);
    return mix(float3(.6,.8,1),float3(1,.79,.51),r.x)*(exp(-l*1800/(.48+r.y))*2.3+exp(-l*135)*.047)*st*st*st*s;
}
float3 sky(Noise tex,float3 ray,constant Params &u){
    float2 xy=float2(atan2(ray.x,(u.shot==3||u.shot==6)?ray.z:-ray.z),asin(ray.y));
    float2 p=xy+1.12;
    p.x+=4.8*min(u.shot,7);
    float2 g=float2(p.x,p.y*1.6+p.x*.68);
    float dust=fbm(tex,g*2.84,6),haze=fbm(tex,g*12.3,6),veil=fbm(tex,g*43.,4);
    float3 gas=mix(float3(.012,.03,.055),float3(.055,.031,.015),smoothstep(.39,.72,dust));
    float v=max(0.,dust*.74+haze*.46-.35);
    float3 color=black+gas*v*v*(.18+veil*1.08)+float3(.001,.002,.003)*haze;
    color+=stars(xy*38.,1.)+stars(xy*87.,.19)+stars(xy*147.,v*.23);
    return color;
}
// Small, cratered shepherd moon. Trace its surface around the projected light
// direction; the two crater bands have different diameters and eccentricities.
float craterBand(float2 v,float2 light,float AA) {
    float2 tile=floor(v),o=fract(v);
    float h=0.;
    for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++) {
        float2 k=float2(i,j);
        float2 offset=hash2(tile+k);
        float2 d=o-k-.16-.68*offset;
        float r=.085+.31*pow(hash(tile+k+7.75),2.);
        float l=length(d*float2(1.,.95))/r;
        float facing=dot(normalize(d+1.e-5),light);
        float rim=exp(-((l-1.)*(l-1.))/((.078+AA)*(.078+AA)));
        float bowl=1.-smoothstep(.42,.91,l);
        float slope=exp(-((l-.83)*(l-.83))/((.113+AA)*(.113+AA)));
        h+=(rim*.24-.24*bowl-.73*slope*facing)/(1.+4.*AA);
    }
    return h;
}
float3 lunar(Noise tex,float3 n,float3 dir,constant Params &u){
    float z=dot(n,-dir);
    float3 axis=normalize(cross(dir,u.up));
    float3 vertical=normalize(cross(axis,dir));
    float2 proj=float2(dot(n,axis),dot(n,vertical));
    float2 uv=proj+.34*proj*pow(1.-z,2.)+float2(.017*u.time,1.595);
    float2 light=float2(dot(u.star,axis),dot(u.star,vertical));
    float a=max(.001,2.38/(u.moonRadius*u.focal*u.height));
    float crust=fbm(tex,uv*4.7,6);
    float basins=craterBand(uv*3.61,light,a*2.4)+.63*craterBand(uv*10.84,light,a*7.);
    float bump=.43*(nv(tex,uv*46.)-.5);
    float3 color=mix(float3(.084,.081,.068),float3(.55,.48,.38),smoothstep(.23,.84,crust));
    float direct=dot(n,u.star);
    color*=1.+.56*basins+bump*.34;
    float3 bounce=blue*(.0036+.011*pow(1.-z,2.));
    float wrap=pow(saturate(direct*.96+.015),.73);
    float3 c=color*(sunwhite*wrap+bounce*(.67+crust));
    c+=.28*exp(-12.*z)*sunwhite*saturate(direct+.34);
    c+=float3(.0012,.002,.0028);
    return c;
}
// A distant glint is a bundle of sunlight hitting the near side of the ring.
// Distances live on the ring plane so parallax and occultation stay coherent.
float3 response(Noise tex,float2 point,float2 target,float weight,float footprint) {
    float2 a=target.x*float2(sin(target.y),cos(target.y));
    float2 delta=point-a;
    float radius=dot(delta,delta);
    if(radius>.36||weight<.002)return 0.;
    float2 coord=float2(dot(delta,normalize(a)),dot(delta,normalize(float2(-a.y,a.x))));
    float x=coord.x,y=coord.y;
    float particulate=nv(tex,coord*float2(89.,61.));
    float scatter=exp(-x*x*204.-y*y*12.)*(.065+.49*pow(particulate,3.));
    float flare=exp(-1130.*x*x-78.*y*y)*(.25+.95*particulate);
    float peak=exp(-radius/(.000244+footprint*footprint*.54));
    float halo=exp(-sqrt(radius)*23.);
    float wakes=exp(-abs(x)*64.-abs(y)*5.6);
    float3 color=float3(1.,.52,.172)*(scatter*1.5+flare*1.22+wakes*1.1+halo*5.7);
    color+=float3(1.,.87,.69)*peak*21.;
    return weight*color;
}
float3 distant(Noise tex,float3 ray,constant Params &u) {
    float3 D=u.primary,N=u.north,L=u.star;
    float3 C=normalize(D),east=normalize(cross(N,C));
    float P=dot(ray,D),b=length(D-ray*P),d=P-sqrt(max(0.,1-b*b));
    float edge=b-1,aa=1.6/(u.focal*u.height)*length(D);
    float incident=length(cross(L,D))-1;
    float sunDist=length(ray-L);
    float3 col=black;
    if(b>=1-aa||P<0) {
        col=sky(tex,ray,u);
        float a=sunDist/u.sunRadius;
        col+=sunwhite*18*(1-smoothstep(.92,1.025,a));
        col+=float3(1,.57,.22)*(1.11/(.31+a*a*.086)+.194*exp(-a*.12))*smoothstep(-.025,.011,incident);
    }
    if(b<1+aa && P>0) {
        float3 n=normalize(ray*d-D);
        float mu=saturate(-dot(n,ray)),lt=dot(n,L);
        float lat=asin(clamp(dot(n,N),-1.,1.));
        float lon=atan2(dot(n,east),dot(n,cross(N,east)));
        float3 albedo=jets(tex,float2(lon,lat),u.time,n,east,N,L);
        float sunH=dot(N,L);
        float hit=-dot(n,N)/(sunH+.00001);
        float shadow=hit>0 ? 1.-.87*ringProfile(tex,length(n+L*hit),.007+min(.042,hit*.012)) : 1.;
        float3 direct=albedo*sunwhite*pow(saturate((lt+.032)*.968),.74)*shadow;
        float3 bounce=float3(.002,.005,.012)*(.47+albedo)*(.4+.75*saturate(1.-abs(lat*1.45)));
        float3 surface=direct+bounce;
        surface+=nightGlow(tex,float2(lon,lat),mu,lt,u.time);
        surface+=float3(.001,.003,.007)*saturate(-lt)*(.45+.46*albedo);
        float dusk=exp(-abs(lt)*11.);
        float3 air=mix(float3(.18,.42,.74),float3(1,.43,.16),dusk);
        float haze=pow(1-mu,3.5)*smoothstep(-.28,.46,lt);
        surface=mix(surface,air*1.26,haze*.81);
        surface+=.12*albedo*blue*pow(1-mu,3.);
        col=mix(surface,col,smoothstep(1-aa,1+aa,b));
    } else d=999;
    float lightOnLimb=dot(L,normalize(ray*P-D));
    float scatter=pow(max(0.,dot(L,ray)),72.);
    float3 atmosphere=mix(float3(.21,.53,.94),float3(1,.48,.17),smoothstep(.18,.94,scatter));
    if(P>0) {
        float dens=exp(-abs(edge)*191.)*.84+.165*exp(-abs(edge)*40);
        col+=atmosphere*dens*( .068+1.77*smoothstep(-.21,.7,lightOnLimb)+scatter*(.29+4.2*smoothstep(-.09,.012,incident)));
    }
    // Exact ring / sphere visibility and the moving umbra cast on the annulus.
    float den=dot(ray,N),t=dot(D,N)/den;
    if(t>0&&t<d){
        float3 p=ray*t-D;
        float r=length(p);
        if(r<2.86&&r>1.1){
            float sub=min(.019,t/(u.height*u.focal*abs(den)));
            float tau=ringProfile(tex,r,sub);
            float cover=(1-exp(-tau*1.53/(.26+abs(den))));
            float shadow=(dot(p,L)<0)?smoothstep(.95,1.06,length(cross(p,L))):1.;
            float radial=dot(p,east);
            float tangent=dot(p,cross(east,N));
            float cutoff=1.-smoothstep(.72,2.8,sub*460.);
            float grit=.968+cutoff*(nv(tex,float2(radial,tangent)*249.)-.5)*.12;
            float inner=1.-smoothstep(1.45,1.87,r);
            float outer=smoothstep(2.06,2.27,r);
            float frost=nv(tex,float2(r*22.,1));
            float3 ref=mix(float3(.21,.18,.16),float3(.90,.8,.64),saturate(.68*tau+.5*frost));
            ref=mix(ref,float3(.39,.47,.51)*(.43+.52*tau),.74*inner);
            ref=mix(ref,float3(.84,.74,.59)*(.39+.68*tau),outer*.49);
            // The ice mantle grows denser towards the orbit's middle rows.
            // Soft spoke shadows rotate with the local orbital speed. No grid
            // or painted stroke is attached to the screen.
            float2 loc=float2(radial,tangent);
            float spin=u.time*.0087/pow(r,1.5);
            float2 moving=float2(radial*cos(spin)+tangent*sin(spin),tangent*cos(spin)-radial*sin(spin));
            float2 unitArc=moving/r;
            float ribbon=bandshape(r,1.56,1.951,.055+sub);
            float spoke=fbm(tex,unitArc*24.+r*1.7,4);
            float groove=(.92+.16*nv(tex,float2(r*16.1,15.)))*(1.-.31*ribbon*smoothstep(.56,.89,spoke));
            float mid=exp(-abs(r-1.73)*14.)+.45*exp(-abs(r-2.18)*11.);
            float3 specIce=mix(float3(.82,.72,.61),float3(.70,.8,.88),.9*mid);
            ref=mix(ref,specIce*(.42+.72*tau),.54*ribbon+.44*outer);
            float3 cr=ref*(.33+.66*tau)*grit*groove*(shadow*sunwhite*(.67+1.22*scatter)+.042*blue);
            float edge=exp(-abs(r-2.)*88.)+exp(-abs(r-2.055)*89.)+exp(-abs(r-1.721)*148.);
            cr+=sunwhite*(.07+.17*scatter)*edge*shadow;
            // Distant clumps over the sunward annulus; the bright tip follows
            // the exact penumbra instead of appearing as a graphic overlay.
            float shadowEdge=exp(-abs(length(cross(p,L))-1.)*18.)*step(dot(p,L),0.);
            cr+=sunwhite*.095*shadowEdge*tau*shadow;
            // Atmospheric extinction on the edge-on view inside the umbra.
            if(u.shot>=3 && u.shot<=6)
                cr*=.031+.969*smoothstep(-.075,.052,incident);
            if(u.shot==8) {
                float3 answer=response(tex,loc,float2(2.153,2.26),u.answer.x,sub);
                answer+=response(tex,loc,float2(2.153,2.71),u.answer.y,sub);
                answer+=response(tex,loc,float2(2.153,-3.056),u.answer.z*1.37,sub);
                cr+=answer*shadow;
            }
            col=mix(col,cr,cover);
        }
    }
    float dm=dot(u.moon,ray);float3 nm=(dm*ray-u.moon)/u.moonRadius;
    if(dot(nm,nm)<1&&dm<d){
        nm-=ray*sqrt(1-dot(nm,nm));
        col=lunar(tex,nm,ray,u);
    }
    return col;
}
struct SkyOut{float4 position [[position]];};
vertex SkyOut horizon(uint id [[vertex_id]]){
    return {float4(id==1?3.:-1.,id==2?3.:-1.,.9999999,1.)};
}
float2 ndc(float2 uv,constant Params &u){
    return (uv*2-float2(u.width,u.height))*float2(1.,-1.)/u.height;
}
fragment half4 cosmos(SkyOut in [[stage_in]],constant Params &u [[buffer(0)]],Noise tex [[texture(0)]]){
    float2 p=ndc(in.position.xy+float2(u.jx,u.jy),u)-float2(u.offsetX,u.offsetY);
    float3 ray=normalize(u.dir*u.focal+p.x*u.right+p.y*u.up);
    float coc=u.aperture*u.focal/u.focus*u.height*.5;
    return half4(half3(distant(tex,ray,u)),half(min(coc,24.)));
}
