#pragma once
struct Params {
    float3 eye,right,up,dir,bx,by,bz;
    float3 primary,north,star,sx,sy,moon,answer;
    float width,height,focal,focus,aperture,exposure,phase,time;
    float offsetX,offsetY,roll,track,ice,beacon,wave,light;
    float sunRadius,moonRadius,dust,trail,fade,title,jx,jy;
    int shot,frame,step,nsteps;
};
struct Vertex {float3 pos,nom;float4 tex;};
struct Rock {float4 pos,scale,spin;};
#define ICE_PLANES 14
#define ICE_CORNERS 132
#define ICE_VARIANTS 384
struct IceShape {
    float4 planes[ICE_PLANES],corners[ICE_CORNERS];
    int count;
    int spare[3];
};
