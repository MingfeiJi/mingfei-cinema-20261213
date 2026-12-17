float3 world(float3 p,constant Params &u){return p.x*u.bx+p.y*u.by+p.z*u.bz;}
float4 project(float3 p,constant Params &u) {
    float3 r=p-u.eye;
    float z=dot(r,u.dir);
    float2 xy=float2(dot(r,u.right),dot(r,u.up))*u.focal+z*(float2(u.offsetX,u.offsetY)+float2(-2*u.jx,2*u.jy)/u.height);
    return float4(xy*float2(u.height/u.width,1.),.06,z);
}
float4 shadowProject(float3 p,constant Params &u) {
    return float4(dot(u.sx,p)/3.1,dot(u.sy,p)/3.1,.5-dot(u.star,p)/6.3,1.);
}
vertex float4 castShadow(uint id [[vertex_id]],constant Params &u [[buffer(0)]],device const Vertex* mesh [[buffer(1)]]) {
    return shadowProject(world(mesh[id].pos,u),u);
}
struct Surface {
    float4 p [[position]];
    float3 pos,N,P;
    float3 tex;
};
vertex Surface body(uint id [[vertex_id]],constant Params &u [[buffer(0)]],device const Vertex* mesh [[buffer(1)]]) {
    Vertex v=mesh[id];float3 pos=world(v.pos,u);
    return {project(pos,u),pos,world(v.nom,u),v.pos,v.tex.xyz};
}
float3 reflectedSpace(float3 r,constant Params &u) {
    float a=dot(r,u.primary);
    float b=length(u.primary-r*a);
    float3 e=normalize(r*max(.0,a-sqrt(max(0.,1-b*b)))-u.primary);
    float cloud=.61+.16*cos(dot(e,u.north)*43)+.093*sin(dot(e,u.north)*120.);
    float3 planet=mix(float3(.13,.31,.49),float3(.84,.63,.45),cloud);
    float line=dot(r,u.north);
    float3 c=blue*(.008+.085*smoothstep(-.27,.86,dot(r,u.up)));
    if(a>0) {
        c+=planet*cloud*(1-smoothstep(.91,1.05,b))*(.34+max(.0,dot(e,u.star)));
        c+=float3(.6,.87,1)*exp(-48.*abs(b-1.))*.99;
    }
    c+=exp(-abs(line+.11)*34.)*.22*sunwhite;
    c+=exp(-abs(line+.16)*134.)*.39*sunwhite;
    c+=sunwhite*2.4*pow(max(0.,dot(r,u.star)),34.);
    return c;
}
float blurRadius(float3 p,constant Params &u) {
    return min(u.aperture*u.focal*u.height*.5*abs(1/u.focus-1/max(.03,dot(p-u.eye,u.dir))),30.);
}
// Under the sapphire dome the iris is evaluated on a second focal plane.
// The ring of vanes is viewed through the curved surface, not painted on it.
float3 internalOptics(float3 P,float3 N,float3 eye,float3 light,float3 pin,Noise tex,constant Params &u){
    float3 ray=refract(-eye,N,1./1.508);
    float3 trans=float3(dot(ray,u.bx),dot(ray,u.by),dot(ray,u.bz));
    float2 pos=P.xy+max(0.,P.z-.518)*trans.xy/max(.27,-trans.z);
    float r=length(pos);
    float a=atan2(pos.y,pos.x),e=length(P.xy);
    float motor=.57*smoothstep(25.839,26.617,u.time)-.57*smoothstep(28.74,29.57,u.time)+.04*sin(1.04*u.time);
    float opening=max(.006,.069-.098*motor+.004*u.beacon);
    float contact=fract(13.*(a+.7*motor)/(2*PI))-.5;
    float aperture=opening*cos(PI/13.)/cos(contact*2.*PI/13.);
    float bladeAngle=(a+.7*motor+2.6*r+2.4*(r-aperture))*13./(2*PI);
    float idx=floor(bladeAngle);
    float phase=fract(bladeAngle);
    float blade=sin(idx*2*PI/13.+1.11+motor*.72)*.5+.5;
    float seam=exp(-phase*59.)+.68*exp((phase-1.)*47.);
    float insert=smoothstep(aperture-.002,aperture+.001,r);
    float cyan=.5+.5*cos(a*2.0+1.65+motor*1.22);
    float3 iris=mix(float3(.024,.012,.008),float3(.013,.055,.091),cyan);
    float lathe=.91+.09*cos(1610*r);
    float3 vanes=iris*(.1+.85*blade)*lathe*(.39+.56*phase);
    vanes+=float3(.063,.131,.169)*seam*(.08+.61*blade);
    float rings=exp(-abs(r-.119)*1020.)+.67*exp(-abs(r-.114)*1170.)+.29*exp(-abs(r-.097)*630.);
    float radial=pow(.5+.5*cos(176*a+7.6*sin(a*3.)),7.);
    float radialMask=bandshape(r,.102,.132,.003);
    float polished=pow(saturate(dot(eye,normalize(.94*u.bz+.31*cos(a)*u.bx+.31*sin(a)*u.by))),4.);
    float blueRim=exp(-abs(r-aperture)*410.)*(.17+.83*blade);
    float3 ridgeLight=float3(.14,.37,.63)*(seam*.13*polished+.35*blueRim);
    float3 inner=(vanes+ridgeLight+float3(.29,.38,.48)*(rings*.34+radial*radialMask*.073))*insert;
    inner+=amber*(.051*exp(-abs(r-aperture)*733.)+.018*exp(-abs(r-.084)*590.));
    float3 glint=reflect(-eye,N);
    float sparkle=pow(saturate(dot(glint,light)),249.);
    float3 coat=mix(float3(.07,.13,.23),float3(.17,.064,.02),.5+.5*cos(39*e-1.56*a));
    float strip=exp(-abs(dot(N,normalize(u.up+.21*u.right))-.26)*40.);
    float3 spec=coat*(strip*.32+.048)+float3(.33,.58,.96)*sparkle*.54;
    // A fibre bundle and two rings lie behind the entrance pupil.
    float gate=1.-smoothstep(aperture-.004,aperture+.001,r);
    float3 sodium=float3(1.,.514,.167);
    float center=1.-smoothstep(.019,.021,r);
    float outRing=bandshape(r,.026,.029,.00075);
    float thin=bandshape(r,.037,.038,.0004);
    float luma=saturate(.52+.48*cos(a*2.74+.4));
    float3 trim=amber*(.19*exp(-abs(r-.024)*1100.)+.38*thin)*(.14+.91*luma)*(.42+.58*u.light);
    float fibres=.93+.07*cos(614.*pos.x)*cos(614.*pos.y);
    float excitation=max(0.,u.beacon-.012);
    float3 source=(sodium*center*fibres+pin*outRing*.82)*(.24+9.81*excitation);
    source+=float3(1,.33,.081)*(.026+.19*excitation)*exp(-46.*abs(r-.018));
    float halo=exp(-38.*abs(r-.022));
    inner*=.9+.12*nv(tex,P.xy*700.);
    float3 c=(inner+spec)*(.18+.82*u.light)+gate*(trim+source*u.trail);
    c+=insert*(1.-u.trail)*(vanes*.54+ridgeLight*.75);
    c+=pin*(.01+.84*excitation)*halo*u.trail;
    float view=saturate(dot(N,eye));
    return c*(.54+.47*view);
}
fragment half4 hull(Surface h [[stage_in]],constant Params &u [[buffer(0)]],Noise tex [[texture(0)]],depth2d<float> shadow [[texture(1)]]){
    float3 n=normalize(h.N),v=normalize(u.eye-h.pos),l=u.star;
    float3 P=h.P;
    int m=int(round(h.tex.x));float2 uv=h.tex.yz;
    float2 st=P.xy+P.z*float2(.83,.31);
    float gr=nv(tex,st*1388.);
    float3 paint=float3(.021,.026,.035);
    float gloss=.23,metal=.42;
    float3 emission=0;
    float r=length(P.xy);
    float theta=atan2(P.y,P.x);
    float3 reflColor=1.;
    float2 metalUV=float2(theta*(r+.012),r+.26*P.z);
    float groove=nv(tex,metalUV*float2(64.,1740.))-.5;
    float brushed=nv(tex,metalUV*float2(210.,2867.))-.5;
    float patina=nv(tex,st*61.)-.5;
    float polish=1.-smoothstep(.0005,.0025,length(fwidth(P)));
    switch(m){
    case 1:{ // glazed ivory
        paint=float3(.737,.701,.618)*(.968+.073*patina);gloss=.40;metal=.13;
        float seamMask=smoothstep(.456,.493,abs(fract((theta+.12)*24./(2*PI))-.5));
        if(P.z>.439 && r>.287) paint*=1.-.69*seamMask;
        if(P.z>.304&&P.z<.347&&r>.377) {
            float k=fract(theta*8./(2*PI));
            float line=bandshape(k,.18,.435,.005);
            paint=mix(paint,float3(.86,.17,.029),line*bandshape(r,.388,.399,.0009));
            paint*=1.-.91*bandshape(k,.58,.82,.004)*bandshape(r,.388,.404,.001);
        }
        if(P.z>.31&&r>.36&&r<.426&&abs(theta-.27)<.12) paint=float3(.8,.24,.035);
        break;
    }
    case 2:paint=float3(.95,.515,.156);gloss=.17;metal=.9;break;
    case 3:paint=float3(.42,.46,.51);gloss=.23;metal=.79;break;
    case 4:{ // AR-coated concentric lens, caustic and reflected horizon
        paint=float3(.004,.008,.016);metal=.085;gloss=.102;
        emission+=internalOptics(P,n,v,l,float3(1,.326,.052),tex,u);
        float depth=dot(v,n);
        float ridge=.5+.5*cos(197.*r-11*dot(v,u.bx));
        float ridges=.28+.72*pow(ridge,6.);
        float3 hue=mix(float3(.054,.27,.42),float3(.335,.072,.017),.5+.5*cos(7*theta+22*r));
        paint+=hue*ridges*smoothstep(.051,.175,r)*.46;
        emission+=float3(1,.31,.029)*u.beacon*.11*exp(-28*(r-.05));
        emission+=.014*blue*ridges*(1-depth);
        reflColor=float3(.55,.85,1.24);break;
    }
    case 5: {
        float sig=exp(-230.*abs(r-.018))+.24*exp(-170.*abs(r-.024));
        float core=.34+.66*pow(saturate(1-r/.028),.8);
        float filaments=.41+.59*smoothstep(-.3,.41,sin(theta*46.));
        emission=u.trail*float3(1,.431,.104)*(.21+u.beacon*7.9)*(core+.53*sig*filaments);
        break;
    }
    case 6:{
        float2 cells=abs(fract(uv*float2(6,5))-.5);
        float edge=max(cells.x,cells.y);
        float line=smoothstep(.449,.489,edge);
        line=max(line,smoothstep(.78,.87,cells.x+cells.y));
        float fine=abs(fract(uv.x*54)-.5);
        paint=mix(float3(.022,.061,.114)+.022*cos(dot(v,n)*14+float3(3,0,1)),float3(.39,.25,.146),line);
        paint+=.034*smoothstep(.398,.485,fine);
        float2 id=floor(uv*float2(6,5));
        paint*=.89+.22*hash(id);
        paint+=.064*smoothstep(.48,.492,abs(fract(uv.y*10)-.5));
        // Rim light picked up from the planet on the unlit backs of the arrays.
        float reverse=smoothstep(.76,.98,-dot(n,u.bz));
        float foil=.64+.36*hash(id+4.76);
        float wide=smoothstep(.42,.48,abs(uv.x-.5));
        float2 seam=abs(fract(uv*float2(1.,2.))-.5);
        float bus=smoothstep(.458,.484,seam.y);
        float3 rear=float3(.007,.022,.041)*foil+float3(.039,.042,.042)*line;
        rear+=float3(.082,.054,.023)*(bus+wide*.61);
        emission+=reverse*rear*(.27+.73*u.light);
        gloss=.125;metal=.53;reflColor=float3(.44,.72,1.12);
        break;
    }
    case 7:paint=float3(.93,.47,.083);metal=.81;gloss=.25;
        n=normalize(n+.21*float3(flow(tex,st*76),gr-.5));break;
    case 8:paint=float3(.9,.215,.043);gloss=.44;metal=.19;break;
    case 9:paint=float3(.009,.011,.013);metal=.37;break;
    case 10:paint=float3(.35,.063,.012);metal=.36;break;
    case 11:{
        float mark=smoothstep(.34,.467,abs(fract(theta*144/(2*PI))-.5));
        paint=float3(.023)+.27*mark*bandshape(r,.241,.25,.0003);
        float inner=bandshape(r,.215,.221,.0007);
        float notch=step(.18,fract((theta+.13)*12./(2*PI)))*inner;
        paint+=float3(.183,.097,.026)*notch;
        break;
    }
    case 12:{
        // Small rear ports stay legible below the corona, then extinguish fast.
        float value=max(.0,u.beacon-.015);
        emission=u.trail*float3(1.,.49,.131)*(.078+7.48*pow(value,1.53));
        break;
    }
    }
    if(m==2||m==3||m==11||m==0) {
        paint*=1.+.21*groove*polish+.11*brushed*polish+.15*patina;
        gloss+=.042*groove*polish+.03*patina;
        n=normalize(n+polish*(.031*groove+.021*brushed)*(u.bx*cos(theta)+u.by*sin(theta)));
    }
    float4 sm=shadowProject(h.pos+n*.0021,u);
    constexpr sampler comp(coord::normalized,filter::linear,compare_func::less_equal,address::clamp_to_edge);
    float shadowing=0.;
    float2 suv=sm.xy*float2(.5,-.5)+.5;
    float2 dp=float2(.00029,.00016);
    for(int j=0;j<4;j++){
        shadowing+=.25*shadow.sample_compare(comp,suv+dp,sm.z-.00031);
        dp=float2(-dp.y,dp.x);
    }
    float width=length(fwidth(h.pos));float rough=gloss+min(.15,width*.95);
    paint*=mix(.93,1.07,gr);
    float coat=.04+.9*pow(1.-saturate(dot(v,n)),5.);
    float3 f0=mix(float3(.045),paint,metal);
    float3 spec=mix(f0,float3(1.),coat);
    float3 R=reflect(-v,n);
    float3 hvec=normalize(v+l);
    float specL=pow(saturate(dot(n,hvec)),2/(rough*rough))*(.35/(rough*rough));
    float nl=saturate(dot(l,n));
    float occlusion=.89+.11*smoothstep(.2,.5,r);
    float contact=0.;
    if(P.z>.302&&P.z<.51&&r<.49){
        contact+=exp(-abs(r-.355)*94.)*.62*(1.-smoothstep(.33,.37,P.z));
        contact+=exp(-abs(r-.267)*168.)*.52*(1.-smoothstep(.48,.496,P.z));
        contact+=exp(-abs(r-.216)*194.)*.53;
        contact+=exp(-abs(r-.312)*207.)*.21;
        float lampD=length(float2(r-.406,r*(fract(theta*8./(2*PI))-.5)*(2*PI/8)));
        contact+=.81*exp(-abs(lampD-.029)*112.)*(1.-smoothstep(.333,.356,P.z));
    }
    if(r>.48&&abs(P.z)<.23)contact+=.53*exp(-abs(r-.49)*66.);
    occlusion*=clamp(1.-contact,.15,1.);
    float3 skyLight=blue*(.043+.17*saturate(dot(n,u.up)))+.19*sunwhite*saturate(dot(n,normalize(u.primary)));
    float3 color=paint*skyLight;
    color+=reflectedSpace(R,u)*spec*reflColor*mix(.87,.42,rough);
    color*=.139+.735*u.light;
    float rim=pow(1.-saturate(dot(n,v)),2.);
    float edgeLight=pow(saturate(dot(n,normalize(u.up*.49+u.right*.915-u.dir*.097))),3.);
    float3 veil=blue*(.026*edgeLight+.065*rim)+float3(.034,.049,.065)*pow(saturate(dot(R,u.up)+.23),3.);
    float bk=1.-u.light;
    color+=veil*(.15+.68*bk)*(.4+.6*paint);
    color+=float3(.51,.71,1)*bk*(.013*paint+.011*edgeLight);
    color+=sunwhite*shadowing*nl*(paint*(1.1-.57*metal)+spec*specL)*1.63*u.light;
    color+=paint*blue*.085*pow(1-saturate(dot(n,v)),2.);
    // Glancing illumination from the polar curtain and the inner ring.
    // The baffles and edge rails catch it before the dark solar cells do.
    if(u.shot==2 || u.shot==3 || u.shot==5 || u.shot==6){
        float polar=(u.shot==5?1.:.68)*(1.-u.light);
        float3 az=normalize(.8*u.up-.57*u.right-.21*u.dir+.1*u.star);
        float nsky=pow(saturate(dot(n,az)),1.43);
        float shine=pow(saturate(dot(R,az)),18.);
        float3 hue=mix(float3(.32,.62,1.),float3(.28,.87,.76),.63*nsky);
        float edge=pow(1.-saturate(dot(n,v)),3.);
        float rail=(m==2||m==3)?smoothstep(.76,.99,abs(P.x)):0.;
        float3 shineColor=hue*(.074*nsky*(.18+.82*paint)+.095*shine+.035*edge);
        shineColor+=hue*rail*(.025+.071*nsky+.029*saturate(dot(R,u.up)));
        if(m==6){
            float2 grid=abs(fract(uv*float2(6.,5.))-.5);
            float seam=smoothstep(.451,.489,max(grid.x,grid.y));
            shineColor+=hue*.012*seam;
        }
        if(u.shot==2){
            float spot=saturate(dot(n,normalize(-.57*u.right+.74*u.up-.42*u.dir)));
            float3 reflectance=sunwhite*(.022*rail+.051*spot*(.16+paint)+.034*edge*spec);
            color+=reflectance;
        }
        color+=polar*shineColor;
        if(u.shot==5){
            float dist=distance(P,float3(0,0,.57));
            color+=u.trail*amber*u.beacon*.026/(.77+dist*dist);
        }
    }
    color*=occlusion;
    color+=emission+u.trail*amber*(.015+u.beacon)*.052/(.07+5*distance(P,float3(0,0,.57)));
    return half4(half3(color),half(blurRadius(h.pos,u)));
}
// Fractured prisms. Each instance has independent axial ratios, cleavage planes, spin and ice density.
float3 rockPos(Rock r,constant Params &u){
    float3 c=r.pos.xyz;
    c.z=fract((c.z-u.track+150.)/300.)*300.-150.;
    c.y+=.57*sin(.031*c.z+.1*c.x);
    return c;
}
float3 turn(float3 p,float3 a){
    float3 s=sin(a),c=cos(a);
    p.xy=p.xy*c.z+float2(-p.y,p.x)*s.z;
    p.yz=p.yz*c.x+float2(-p.z,p.y)*s.x;
    p.zx=p.zx*c.y+float2(-p.x,p.z)*s.y;
    return p;
}
// Light reaches three ranges in order. Each wavefront follows a note of the signal.
float arrival(float3 p) {
    float d=clamp((p.x-.281*p.z+.37*p.y)*.018,-1.2,1.7);
    float first=.54*(1.-smoothstep(-.93,-.66,d));
    float middle=.51*(1.-smoothstep(-.52,-.17,d));
    return .31*d-first-middle;
}
float dawn(float3 p,constant Params &u){
    if(u.shot!=6)return u.light;
    return smoothstep(-.26,.13,u.wave-arrival(p));
}
float shimmer(float3 p,float seed,constant Params &u){
    float d=arrival(p);
    float returnNote=u.wave-d-.16-(seed-.5)*mix(.82,.3,saturate(-d));
    return exp(-abs(returnNote)*5.6);
}
struct Speck {
    float4 p [[position]];float size [[point_size]];float3 col;float spike;
};
vertex Speck motes(uint i [[vertex_id]],constant Params &u [[buffer(0)]],device const Rock* items [[buffer(1)]]) {
    Rock r=items[i+13500];float3 c=rockPos(r,u);
    float4 p=project(c,u);
    float d=distance(c,u.eye);
    if(p.w<.1||d<.3)return {float4(0,0,-1,1),1.,0,0};
    float rad=r.pos.w*u.focal*u.height*.42/p.w;
    float shine=pow(saturate(cos(r.spin.y+u.time*(.3+r.spin.w*.48))),95.);
    float glow=dawn(c,u);
    float burst=0;
    if(u.shot==6){
        burst=shimmer(c,r.scale.w,u)*smoothstep(.32,.82,fract(71.*r.scale.w));
    }
    float3 col=mix(float3(.35,.75,1),sunwhite,r.scale.w)*(.004+glow*(.062+shine*.63+burst*3.45));
    float size=clamp(rad*2.5,1.75,12.);
    float sharp=max(burst,shine*step(.962,r.scale.w));
    col*=min(1.,pow(rad+.23,1.9))*u.dust*smoothstep(.5,4.2,d);
    float spread=smoothstep(.14,.92,fract(169.3*r.scale.w));
    float lobe=mix(.21,1.,spread);
    return {p,size*(1+sharp*(1.32+2.53*spread)),col*(1.19-.14*spread),sharp*lobe};
}
fragment half4 specks(Speck h [[stage_in]],float2 uv [[point_coord]]){
    float2 p=uv*2-1.;
    float r2=dot(p,p);
    float g=1.21*exp(-r2*(6.+21.*h.spike));
    float3 shape=g;
    // Only the most luminous flecks resolve the six diaphragm shoulders.
    // A broad core carries the energy of all the sub-pixel grains.
    if(h.spike>.12){
        float r=sqrt(r2);
        float a=atan2(p.y,p.x)+.081;
        float blade=pow(abs(cos(a*3.)),31.)*exp(-r*4.6);
        float shaft=exp(-abs(p.y+.081*p.x)*31.-abs(p.x)*3.63);
        float3 fringe=mix(float3(.88,.62,.38),float3(.43,.63,1.),p.x*.5+.5);
        shape+=(.4*exp(-r*6.)+1.36*blade+.54*shaft*fringe)*pow(h.spike,1.9);
    }
    return half4(half3(shape*h.col),0.);
}

// Diffraction from the brightest shards. The glints move with the crystals.
vertex Speck flares(uint i [[vertex_id]],constant Params &u [[buffer(0)]],device const Rock* items [[buffer(1)]]) {
    Rock r=items[i];
    float3 c=rockPos(r,u);
    float seed=r.scale.w;
    float dist=distance(c,u.eye);
    if(dist<4.4||dot(c-u.eye,u.dir)<.1||length(c)<3.1)return {float4(0,0,-1,1),1.,0,0};
    float3 anchor=c+normalize(u.eye-c)*r.pos.w*u.ice*1.19;
    float4 p=project(anchor,u);
    float peak=shimmer(c,seed,u);
    float bright=pow(saturate(cos(r.spin.x*6.31+u.time*(.51+r.spin.w*.39))),74.);
    float power=bright*.17*step(.41,seed);
    float gate=smoothstep(.38,.96,fract(50.1*seed));
    if(u.shot==6) {
        float rolling=peak;
        float echo=exp(-abs(u.time-37.72-.041*length(c)-1.46*seed)*5.7);
        power+=gate*(1.49*rolling+.51*echo+bright*.56);
    }
    power*=dawn(c,u)*smoothstep(4.4,9.,dist);
    float apparent=r.pos.w*u.ice*u.focal*u.height/max(2.,p.w);
    float size=clamp(apparent*.9,2.,u.height*.079)*(.53+power*1.27);
    float3 tint=mix(float3(.51,.84,1),float3(1.,.74,.35),fract(71.*seed));
    if(power<.009||size<.71)return {float4(0,0,-1,1),1.,0,0};
    return {p,size,tint*power*min(1.,apparent*.18),seed};
}
fragment half4 glints(Speck h [[stage_in]],float2 uv [[point_coord]]){
    float2 p=uv*2-1;
    float r=length(p);
    float a=atan2(p.y,p.x);
    float l=9.*exp(-r*r*598.)+.81*exp(-r*9.)
        +2.1*pow(abs(cos(a*3+h.spike*.26)),54.)*exp(-r*5.1)
        +.39*exp(-abs(p.y)*112.-abs(p.x)*2.3);
    return half4(half3(h.col*l),0.);
}
