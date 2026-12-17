// The messenger. All dimensions in metres, optical axis +Z.
enum {Obsidian,Shell,Brass,Steel,Sapphire,Spark,Cell,Foil,Amber,Vent,Wire,Ticks,Running};
vector<Vertex> craft;
void quad(float3 a,float3 b,float3 c,float3 d,int m,float3 n,float3 o,float U=1,float V=1) {
    Vertex A{a,n,q(m,0,0,0)}, B{b,o,q(m,U,0,0)},C{c,o,q(m,U,V,0)},D{d,n,q(m,0,V,0)};
    craft.insert(craft.end(),{A,B,C,A,C,D});
}
void slab(float3 p,float3 a,float3 b,float3 c,int m) {
    for(int i=0;i<3;i++){
        for(float s:{-1.f,1.f}){
            float3 x=p+s*c,n=unit(c)*s;
            quad(x-a-b,x+a-b,x+a+b,x-a+b,m,n,n);
        }
        float3 j=a;a=b;b=c;c=j;
    }
}
void lathe(float3 o,float3 z,float3 x,float r,float h,float R,float H,int m,int count=72,float start=0,float arc=2*piC) {
    auto y=crossp(z,x);
    auto t=[&](float a){return x*cosf(a)+y*sinf(a);};
    for(int i=0;i<count;i++) {
        float3 l=t(start+arc*i/count),k=t(start+arc*(i+1)/count);
        float3 n=unit(l*(H-h)-z*(R-r)),N=unit(k*(H-h)-z*(R-r));
        if(count<24)n=N=unit(n+N);
        quad(o+z*h+l*r,o+z*h+k*r,o+z*H+k*R,o+z*H+l*R,m,n,N);
    }
}
void band(float r,float h,float R,float H,int m,int count=144){lathe(v(0,0,0),Z,X,r,h,R,H,m,count);}
void strut(float3 a,float3 b,float r,int m,int count=8){
    float3 d=unit(b-a),x=unit(crossp(d,fabs(d.y)<.9?Y:X));
    float l=simd_length(b-a);
    lathe(a,d,x,r,0,r,l,m,count);
    lathe(a,d,x,r,l,0,l,m,count);
    lathe(a,d,x,0,0,r,0,m,count);
}
#include "Assembly.hpp"
void probe() {
    // Ceramic spine, thermal blanket, radiator, thruster and rotating aperture.
    band(.001,-.52,.34,-.52,Obsidian);band(.34,-.52,.48,-.38,Foil,16);
    band(.48,-.38,.48,.23,Foil,16);band(.48,.23,.424,.33,Shell);
    band(.424,.33,.354,.33,Shell);band(.354,.33,.34,.365,Steel);
    band(.34,.365,.34,.44,Obsidian);band(.34,.44,.311,.475,Shell);
    band(.311,.475,.283,.475,Shell);band(.283,.475,.283,.48,Brass);
    band(.283,.48,.269,.48,Brass);band(.269,.48,.264,.49,Steel);
    band(.264,.49,.264,.506,Obsidian);band(.264,.506,.213,.506,Ticks);
    band(.213,.506,.213,.49,Steel);band(.214,.49,.19,.49,Brass);
    band(.19,.49,.19,.462,Obsidian);band(.19,.462,.16,.462,Obsidian);
    optics();
    band(.22,-.72,.14,-.49,Steel);band(.22,-.72,.204,-.72,Brass);band(.14,-.51,.204,-.72,Obsidian);
    band(.036,-.53,.126,-.53,Running);
    band(.036,-.53,0,-.53,Spark);
    for(float h:{-.389f,-.236f,.023f,.208f,.37f,.417f}) {
        float r=h>.3?.345:.5;
        band(r-.04,h-.009,r,h-.009,Obsidian);band(r,h-.009,r,h+.009,h>0?Brass:Steel);
        band(r,h+.009,r-.04,h+.009,Steel);
    }
    for(int i=0;i<48;i++){
        float a=piC*i/24;
        float3 e=rz(X,a),f=rz(Y,a);
        slab(e*.236f+Z*.507f,e*(i%4?.005f:.013f),f*.0016f,Z*.0007f,i%4?Steel:Shell);
        if(i%2==0){
            float3 b=e*.305f+Z*.475f;
            socket(b,Z,e,.0065f);
        }
        if(i%3==0) {
            float3 b=e*.496f;
            slab(b-Z*.104f,f*.088f,e*.014f,Z*.106f,Vent);
            slab(b+Z*.115f,f*.087f,e*.012f,Z*.076f,Shell);
            slab(b+Z*.115f+e*.014f,f*.048f,e*.003f,Z*.012f,i%6?Obsidian:Amber);
            slab(b-Z*.302f,f*.074f,e*.008f,Z*.048f,Steel);
            strut(b-Z*.376f,b+Z*.224f,.009,Steel);
            if(i%6==0){
                float3 w=e*.373f-Z*.476f;
                strut(w,w-Z*.056f,.052,Obsidian);
                strut(w-Z*.056f,w-Z*.06f,.038,Running);
                strut(w-Z*.06f,w-Z*.064f,.021,Wire);
            }
        }

        if(i%6==0)lathe(v(0,0,0),Z,X,.492,.239,.422,.334,i==18?Wire:Shell,14,a+.014,piC/4-.028);
    }
    // Antennas with two-stage sleeves, coiled shielded wire.
    for(float s:{-1.f,1.f}){
        float3 root=Y*s*.46f-Z*.29f, axis=unit(Y*s-X*.29f-Z*.31f);
        strut(root,root+axis*.21f,.049,Steel);
        strut(root+axis*.2f,root+axis*.44f,.021,Brass);
        strut(root+axis*.44f,root+axis*.82f,.007,Steel);
        strut(root+axis*.82f,root+axis*.85f,.012,Running);
        for(int i=0;i<28;i++){
            auto point=[&](float a){return v(.38*s+.36*s*a,.44f-.24f*a+.04*sin(a*2*piC),-.34+.3*a);};
            strut(point(i/28.f),point((i+1)/28.f),.012,Wire,5);
        }
        auto A=X*s;
        strut(A*.41f,A*.87f,.056,Steel);
        strut(A*.6f,A*.69f,.086,Brass);
        for(float t:{-1.f,1.f}) {
            auto B=Y*t;
            float3 base=A*.68f+B*.04f;
            strut(base,A*.99f+B*.24f,.038,Obsidian);
            strut(base,A*.93f+B*.46f,.021,Steel);
            strut(A*.84f+B*.282f-Z*.079f,A*.84f+B*.282f+Z*.079f,.074,Brass);
            float3 ex=unit(A+B*.175f-Z*.22f),ey=unit(crossp(Z,ex))*s*t;
            float3 ez=unit(crossp(ex,ey))*s*t;
            for(int j=0;j<3;j++){
                float3 center=A*.89f+B*.305f+ex*(.292f+j*.602f);
                float L=.248f-j*.018f;
                slab(center,ex*.287f,ey*L,ez*.014f,Brass);
                for(float z:{-1.f,1.f}){
                    float3 face=center+ez*(.015f*z);
                    quad(face-ex*.275f-ey*(L-.012f),face+ex*.275f-ey*(L-.012f),face+ex*.275f+ey*(L-.012f),face-ex*.275f+ey*(L-.012f),Cell,ez*z,ez*z);
                    strut(center-ex*.315f+ey*L*z,center+ex*.305f+ey*L*z,.009,Steel,6);
                    slab(center+ex*.298f+ey*L*z*.74f,ex*.021f,ey*.046f,ez*.024f,Obsidian);
                }
            }
            float3 tip=A*.89f+B*.305f+ex*1.80f;
            strut(tip-ey*.21f,tip+ey*.21f,.014,Brass);
            strut(tip+ey*.18f,tip+ey*.23f,.022,Running);
        }
    }
    assembly();
}
vector<Rock> rocks;
// Annulus in the probe's co-moving frame, with a narrow cleared flight corridor.
void field() {
    std::mt19937 gen(77109);
    auto rnd=[&](){return std::generate_canonical<float,24>(gen);};
    for(int i=0;i<94000;i++) {
        float s=rnd(),a=rnd()*2*piC;
        float x=(rnd()-.5f)*172,y=(rnd()-.5f)*12-4,z=rnd()*300;
        if(i<1800){x=(rnd()-.5f)*55;y=(rnd()-.5f)*20-4;}
        if(i%7==0)y+=rnd()*37-13;
        float r=i<1800?.18+1.35*powf(s,5):i<13500?.064+.46*powf(s,4):.012+.127*powf(s,3);
        if(fabs(y)<1.65+r && fabs(x)<3+r)y-=(3.2f+r)*(y>0?-1:1);
        // Fixed offsets keep the flight corridor clear at the onset of dawn.
        if(i==501)y-=2.76f;
        if(i==11174){x-=1.52f;y+=.97f;}
        if(i==178)y-=2.35f;
        if(i==8759)y-=1.42f;
        if(i==233){y+=.21f;x-=.11f;r*=.84f;}
        if(i==377)r*=.76f;
        rocks.push_back({q(x,y,z,r),q(.34+rnd()*.87,.4+rnd()*.63,.55+rnd()*.8,rnd()),q(a,rnd()*6,rnd()*6,rnd()*2-1)});
    }
}
