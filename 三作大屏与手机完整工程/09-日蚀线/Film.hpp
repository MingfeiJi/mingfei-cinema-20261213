#include <simd/simd.h>
#include <vector>
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <random>
using std::vector;
using float3=simd_float3;
using float4=simd_float4;
#include "Scene.h"
constexpr float piC=3.141592654f;
inline float3 v(float x,float y,float z){return {x,y,z};}
inline float4 q(float x,float y,float z,float w){return {x,y,z,w};}
inline float3 unit(float3 a){return simd_normalize(a);}
inline float3 crossp(float3 a,float3 b){return simd_cross(a,b);}
inline float lerp(float x,float y,float a){return x+(y-x)*a;}
inline float sat(float x){return std::min(1.f,std::max(x,0.f));}
inline float ease(float a){a=sat(a);return a*a*(3-2*a);}
inline float ramp(float a,float b,float x){return ease((x-a)/(b-a));}
inline float3 rz(float3 a,float r){return v(a.x*cos(r)-a.y*sin(r),a.x*sin(r)+a.y*cos(r),a.z);}
inline float3 ry(float3 a,float r){return v(a.x*cos(r)+a.z*sin(r),a.y,a.z*cos(r)-a.x*sin(r));}
inline float3 rx(float3 a,float r){return v(a.x,a.y*cos(r)-a.z*sin(r),a.y*sin(r)+a.z*cos(r));}
constexpr float cuts[]={0,5.5,11.5,17.5,23,27.5,32,40,46,56};
const float3 X={1,0,0},Y={0,1,0},Z={0,0,1};
// Two short contacts, then a sustained third note. During the eclipse the
// relay runs out of charge after the second contact. At the end three separate
// populations of ring particles reproduce the temporal signature.
inline float3 accents(float t,float onset,bool broken=false) {
    auto note=[&](float at,bool sustained=false){
        float s=t-(onset+at);
        return ramp(-.033f,.013f,s)*expf(-std::max(0.f,s-(sustained?.112f:.0f))*(sustained?3.45f:7.73f));
    };
    return v(note(0),note(.47f),broken?0.f:note(1.61f,true));
}
inline float signalAmp(float t) {
    float3 val={};
    for(float onset:{1.35f,7.35f,14.35f,20.35f,25.35f,28.85f,33.35f,41.35f,49.35f})
        val+=accents(t,onset,onset==25.35f);
    return .015f+val.x+val.y+val.z;
}
Params camera(int frame,int sub,int ns,int width,int height,float speed,float tilt) {
    Params u={};u.frame=frame;u.width=width;u.height=height;u.step=sub;u.nsteps=ns;
    float time=(frame+.5f+(.52f*((sub+.5f)/ns-.5f)))/24;
    int k=0;while(k<8 && time>=cuts[k+1])++k;
    const float a=(time-cuts[k])/(cuts[k+1]-cuts[k]);
    // Dolly speed changes the path timing only. Cuts, orbital clock and sound cues stay fixed.
    // Shots VIII and IX share one physical reversal. Let camera velocity
    // settle at the closest approach and accelerate out from rest.
    auto turnAround=[&](float s){
        if(k==7 && s>.88f){
            float u=(s-.88f)/.12f;
            return s+.12f*u*u*(1.f-u);
        }
        if(k==8 && s<.248f){
            // Bring speed up over a short exponential ramp. Repay the small
            // time offset across the far end of the move, once the ship is tiny.
            float lag=.0096f*(1.f-expf(-s/.0096f));
            return s-lag*(1.f-ramp(.083f,.248f,s));
        }
        return s;
    };
    const float d=turnAround(a+(speed-1)*sinf(a*piC)/piC);
    auto dolly=[&](float x,float y){return lerp(x,y,d);};
    auto anim=[&](float x,float y){return lerp(x,y,k==7 ? turnAround(a) : a);};
    u.time=time;u.shot=k;u.beacon=signalAmp(time);u.answer=accents(time,49.35f);
    u.light=1-ramp(20.7,22.03,time)+ramp(33.58,34.54,time);
    u.trail=1-ramp(25.98,26.63,time)+ramp(28.77,28.9,time);
    u.wave=(time-34.62f);
    u.track=(time-3)*4.2f;
    u.fade=ramp(0,1.25,time)*ramp(55.94,53.8,time);
    u.title=ramp(49.4,51.6,time)*ramp(55.3,53.8,time);
    if(ns>1){
        // Stratified film gate, decorrelated from shutter order for off-axis pans.
        auto step=[&](float target){
            int n=std::max(1,int(roundf(ns*target)));
            auto coprime=[&](int x,int y){while(y){int z=x%y;x=y;y=z;}return x==1;};
            while(!coprime(n,ns))++n;
            return n;
        };
        int sx=step(.382f),sy=step(.213f);
        int ix=(sub*sx+ns/4)%ns,iy=(sub*sy+ns/2)%ns;
        // Fixed Latin hypercubes minimise simultaneous near-collisions in
        // (x,y), (x,time) and (y,time). A simple stride sent eight samples
        // down the same diagonal, aliasing small wires and the planet's rings.
        if(ns==8){
            static constexpr int x[]={3,6,0,4,2,7,5,1},y[]={7,3,6,1,4,0,5,2};
            ix=x[sub];iy=y[sub];
        }
        if(ns==12){
            static constexpr int x[]={7,0,9,3,5,10,1,6,11,4,8,2},y[]={2,10,8,0,9,5,3,6,1,4,11,7};
            ix=x[sub];iy=y[sub];
        }
        if(ns==14){
            static constexpr int x[]={12,2,4,0,8,3,6,9,5,13,10,1,11,7},y[]={2,5,13,8,4,10,7,0,3,12,9,1,6,11};
            ix=x[sub];iy=y[sub];
        }
        if(ns==28){
            static constexpr int x[]={18,24,7,13,16,20,11,6,25,3,9,21,15,2,26,8,23,0,4,19,12,5,17,1,10,22,14,27},y[]={25,7,15,0,4,8,12,23,17,27,20,2,9,16,26,1,22,11,5,19,24,10,14,21,6,13,18,3};
            ix=x[sub];iy=y[sub];
        }
        u.jx=(ix+.5f)/ns-.5f;u.jy=(iy+.5f)/ns-.5f;
    }
    float distance=8,angle=0,elev=0,bank=0,yaw=0,pitch=0,roll=0;
    float dx=0,dy=0,fov=.32,aperture=.008,focusOffset=0;
    float px=-1,py=-.5,pz=1.6,axis=-.25,open=.1;
    float lx=.6,ly=.5,lz=.75,limb=0,az=0,mx=1.1,my=.45,mr=.045;
    float exposure=1,dust=1,ice=1;
    u.sunRadius=.014;u.phase=a;
    switch(k) {
    case 0: // A small light trapped in an eye
        distance=dolly(1.36,2.13);angle=dolly(.82,.32);elev=dolly(.16,-.15);bank=dolly(-.38,-.14);
        fov=.202;dx=dolly(.86,-.27);dy=dolly(.14,-.08);focusOffset=-.56;
        aperture=.013;lx=-.84;ly=.44;lz=dolly(-.25,.26);px=1.72;py=1.1;pz=1.75;
        exposure=.57;ice=0;dust=0;
        break;
    case 1: // Above the cloud decks
        distance=dolly(8.6,15);angle=dolly(.28,.92);elev=dolly(.31,.13);
        bank=dolly(-.12,.11);roll=anim(-.22,.15);pitch=-.04;
        fov=.262;dx=dolly(-.48,.48);dy=dolly(-.02,.2);
        px=dolly(-1.32,-1.07);py=dolly(-1.82,-1.51);pz=1.79;axis=.34;open=.14;
        lx=-.65;ly=.84;lz=.42;mx=.72;my=.64;mr=.033;
        aperture=.017;ice=.49;exposure=.8;
        break;
    case 2: // Below the ring
        distance=dolly(33,20);angle=dolly(-.75,-1.38);elev=dolly(-.13,-.24);
        roll=anim(.36,.68);pitch=.14;bank=dolly(-.36,-.14);
        fov=.265;dx=dolly(-.89,.55);dy=dolly(-.48,-.09);
        px=dolly(1.04,1.27);py=.62;pz=2.58;axis=-.34;open=-.14;
        lx=-.92;ly=.16;lz=-.64;mx=-1.2;my=.6;mr=.068;
        ice=.60;aperture=.032;dust=1.17;exposure=.8;
        break;
    case 3: // Last diamond
        distance=dolly(11,20);angle=dolly(2.38,2.94);elev=dolly(.23,.05);
        bank=dolly(-.22,.08);pitch=.06;roll=anim(.08,-.42);
        fov=.37;dx=dolly(.42,-.28);dy=dolly(.1,-.23);
        px=dolly(1.35,1.1);py=dolly(-.75,-.54);pz=2.03;axis=.28;open=.09;
        limb=anim(.114,-.045);az=2.72;mx=-1.37;my=.68;mr=.035;
        aperture=.036;u.sunRadius=.018;dust=.95;ice=.75;
        break;
    case 4: // The last two clicks
        distance=dolly(2.75,2.25);angle=dolly(-1.05,-.22);elev=dolly(.32,.06);
        bank=dolly(.29,-.08);pitch=.0;roll=anim(-.16,.02);
        fov=.238;dx=dolly(-.64,.1);dy=dolly(-.28,.06);focusOffset=-.54;aperture=.018;exposure=1.15;
        px=-1.34;py=-.82;pz=1.85;limb=-.12f;az=.38;dust=.3;ice=.35;
        break;
    case 5: // Dark side
        distance=dolly(16,23);angle=dolly(.72,.47);elev=dolly(.12,.18);
        bank=dolly(.12,-.12);roll=anim(-.29,-.19);dx=dolly(.28,.02);dy=dolly(-.16,-.03);
        fov=.29;px=-.86;py=-.8;pz=2.03;axis=-.15;open=.066;
        limb=anim(-.12,-.05);az=.54;mx=1.52;my=.34;mr=.018;
        aperture=.045;dust=.76;exposure=.94;ice=.51;
        break;
    case 6: // Dawn runs through the ice
        distance=dolly(24,11);angle=dolly(3.22,2.64);elev=dolly(.22,.11);
        bank=dolly(.14,-.07);pitch=.02;roll=anim(-.19,.42);
        fov=.376;dx=dolly(.02,.62);dy=dolly(-.17,.13);
        px=dolly(-1.41,-1.74);py=dolly(-.69,-1.06);pz=2;axis=-.16;open=.052;
        limb=anim(-.049,.148);az=.57;mx=1.12;my=.56;mr=.021;
        aperture=.034;u.sunRadius=.016;ice=.88;dust=1.72;
        break;
    case 7: // Return to the eye
        distance=dolly(11.4,5.65);angle=dolly(-.92,-.14);elev=dolly(.12,.33);bank=dolly(.22,-.24);
        roll=anim(.17,-.26);yaw=anim(.15,-.06);pitch=-.09;fov=.242;
        dx=dolly(.64,-.38);dy=dolly(.18,-.11);
        px=dolly(1.27,1.54);py=dolly(-1.32,-.94);pz=2.23;axis=-.42;open=.11;
        lx=.86;ly=.54;lz=.21;aperture=.028;dust=1.1;ice=.52;exposure=.85;
        mx=-.98;my=.56;mr=.07;
        break;
    case 8: { // Continue through the previous frame into the pullback
        float pull=1.-powf(1.-d,4.7f), glide=ramp(0,.17,d);
        distance=5.65*expf(8.8*(1-powf(1-d,2.5f))*(.36+.64*glide));angle=dolly(-.14,-.29);elev=.33;roll=-.26;bank=-.24;pitch=-.09;yaw=-.06;
        fov=.242+.103*ramp(0,.36,d);dx=dolly(-.38,-.64);dy=dolly(-.11,.04);
        px=lerp(1.54,-.64,pull);py=lerp(-.94,.04,pull);pz=lerp(2.23,5.54,pull);
        axis=lerp(-.42,-.34,pull);open=lerp(.11,.32,pull);lx=.86;ly=lerp(.54,.45,pull);lz=lerp(.21,.08,pull);
        mx=lerp(-.98,.39,pull);my=.56+.15*sinf(pull*piC);mr=lerp(.07,.035,pull);
        ice=.52*ramp(.16,.028,a);dust=1.1*ramp(.16,.028,a);
        aperture=lerp(.028,.006,glide);exposure=lerp(.85,.99,pull);
        break;}
    }
    float3 origin=ry(rx(Z,-elev),angle);u.eye=origin*distance;u.dir=-origin;
    float3 h=unit(crossp(Y,origin)),w=unit(crossp(origin,h));
    u.right=h*cosf(bank)+w*sinf(bank);u.up=w*cosf(bank)-h*sinf(bank);
    auto turn=[&](float3 p){return ry(rx(rz(p,roll),pitch),yaw);};
    u.bx=turn(X);u.by=turn(Y);u.bz=turn(Z);
    u.offsetX=dx;u.offsetY=dy;u.focal=1/fov;u.focus=distance+focusOffset;
    if(k==2) {
        // Exchange focus with the passing foreground crystal, then resolve the craft.
        float near=ramp(.51,.681,d)*ramp(.976,.844,d);
        float focus=lerp(7.35,5.71,ramp(.589,1.,d));
        u.focus=1.f/lerp(1.f/u.focus,1.f/focus,near);
        aperture+=.003f*near;
    }
    u.aperture=aperture;u.exposure=exposure;u.ice=ice;u.dust=dust;
    auto view=[&](float x,float y){return unit(u.dir+fov*((x-dx)*u.right+(y-dy)*u.up));};
    float3 forward=view(px,py);
    float3 R=unit(crossp(forward,u.up)),U=crossp(R,forward);
    u.primary=forward*pz;
    u.north=unit(R*sinf(axis)+U*cosf(axis)-forward*open);
    if(k>=3&&k<=6) {
        float sep=asinf(1/pz)+limb;
        u.star=forward*cosf(sep)+(R*cosf(az)+U*sinf(az))*sinf(sep);
    }else u.star=unit(lx*u.right+ly*u.up-lz*u.dir);
    float3 lightUp=unit(u.up-u.star*simd_dot(u.star,u.up));
    u.star=unit(u.star*cosf(tilt)+lightUp*sinf(tilt));
    u.sx=unit(crossp(u.star,Y));u.sy=crossp(u.star,u.sx);
    u.moon=view(mx,my)*1.19f;u.moonRadius=mr;
    return u;
}
