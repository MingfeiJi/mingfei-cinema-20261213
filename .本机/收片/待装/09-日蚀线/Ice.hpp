// Construct closed, irregular convex crystals from supporting half-planes.
// Every face stores the exact same plane equation used for interior ray tracing.
#include <array>
#include <cassert>
std::array<IceShape,ICE_VARIANTS> iceShapes;
inline float planeDistance(float4 plane,float3 p){return simd_dot(plane.xyz,p)-plane.w;}
void growIce(){
    std::mt19937 random(13032);
    auto rnd=[&](){return std::generate_canonical<float,24>(random);};
    int count=0,maximum=0;
    for(IceShape &shape:iceShapes) {
        int i=count++;
        // Plates, short columns, and crystals chipped by impacts.
        int sides=4+(random()%5);
        float skew=.28f+rnd()*.74f;
        float eccentric=(i%3==0?.46f:.112f);
        int n=0;
        auto slice=[&](float3 normal,float h){
            normal=unit(normal);
            assert(n<ICE_PLANES);
            shape.planes[n++]=q(normal.x,normal.y,normal.z,h);
        };
        for(int j=0;j<sides;j++) {
            float theta=2*piC*(j+(rnd()-.5f)*.32f)/sides;
            slice(v(cosf(theta),eccentric*(rnd()-.5f),sinf(theta)),.6f+.23f*rnd());
        }
        slice(v((rnd()-.5f)*skew, 1,(rnd()-.5f)*skew),.43f+.39f*rnd());
        slice(v((rnd()-.5f)*skew,-1,(rnd()-.5f)*skew),.4f+.47f*rnd());
        while(n<ICE_PLANES){
            float theta=rnd()*2*piC;
            float sign=n%2==0?-1.f:1.f;
            float a=n<12?.44f:.27f;
            slice(v(cosf(theta),sign*(.44f+1.1f*rnd()),sinf(theta)),a+.32f*rnd());
        }
        vector<float3> edges[ICE_PLANES];
        for(int f=0;f<n;f++)for(int g=f+1;g<n;g++)for(int h=g+1;h<n;h++){
            auto top=shape.planes[f],left=shape.planes[g],right=shape.planes[h];
            float3 a=crossp(left.xyz,right.xyz),b=crossp(right.xyz,top.xyz),c=crossp(top.xyz,left.xyz);
            float det=simd_dot(top.xyz,a);
            if(std::abs(det)<.00002f)continue;
            float3 p=(a*top.w+b*left.w+c*right.w)/det;
            bool in=true;
            for(int l=0;l<n;l++)if(l!=f&&l!=g&&l!=h&&planeDistance(shape.planes[l],p)>.00001f){in=false;break;}
            if(!in)continue;
            edges[f].push_back(p);edges[g].push_back(p);edges[h].push_back(p);
        }
        int vert=0;
        for(int f=0;f<n;f++){
            auto &face=edges[f];if(face.size()<3)continue;
            float3 center=v(0,0,0);
            for(auto p:face)center+=p;
            center/=float(face.size());
            float3 norm=shape.planes[f].xyz,tx=unit(crossp(norm,fabsf(norm.y)>.89?X:Y)),ty=crossp(norm,tx);
            auto heading=[&](float3 p){return atan2f(simd_dot(p-center,ty),simd_dot(p-center,tx));};
            std::sort(face.begin(),face.end(),[&](float3 a,float3 b){return heading(a)<heading(b);});
            for(int j=1;j+1<face.size();j++){
                for(float3 p:{face[0],face[j],face[j+1]}){
                    assert(vert<ICE_CORNERS);
                    shape.corners[vert++]=q(p.x,p.y,p.z,float(f));
                }
            }
        }
        assert(vert>=12&&vert%3==0);
        shape.count=vert;
        maximum=std::max(maximum,vert);
    }
    fprintf(stderr,"Generated %d ice hulls, up to %d triangles each.\n",count,maximum/3);
}
