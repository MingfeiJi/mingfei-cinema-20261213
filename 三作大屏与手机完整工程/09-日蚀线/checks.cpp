#include "Film.hpp"
#include <cassert>
int main(){
    // Keep the missing reply and preserve distinct durations in every take.
    assert(signalAmp(26.96f)<.016f);
    for(float onset:{1.35f,7.35f,14.35f,20.35f,28.85f,33.35f,41.35f,49.35f}){
        assert(signalAmp(onset+.02f)>.8f&&signalAmp(onset+.49f)>.8f);
        assert(signalAmp(onset+.22f)<.25f&&signalAmp(onset+.69f)<.25f);
        assert(signalAmp(onset+1.83f)>.62f);
    }
    for(int ns:{8,12,14,28}){
        int xbits=0,ybits=0;
        float previous=-1;
        for(int i=0;i<ns;i++){
            Params p=camera(840,i,ns,1920,816,1.,0.);
            int x=(int)((p.jx+.5f)*ns),y=(int)((p.jy+.5f)*ns);
            assert(0<=x&&x<ns&&0<=y&&y<ns);
            xbits|=1<<x;ybits|=1<<y;
            assert(previous<p.time);
            previous=p.time;
        }
        assert(xbits==((1<<ns)-1)&&ybits==xbits);
    }
    float minShift=1.,maxShift=0.;
    int moves=0;
    for (int f=0;f<1344;f++){
        auto make=[&](float speed,float tilt){return camera(f,0,1,1920,816,speed,tilt*piC/180);};
        auto master=make(1,0),fast=make(1.35,0),warm=make(1,6);
        for(auto other:{fast,warm}) {
            assert(other.shot==master.shot && other.frame==master.frame && other.time==master.time);
            assert(master.time>=cuts[master.shot] && master.time<cuts[master.shot+1]);
            assert(!simd_length(master.bx-other.bx)&&!simd_length(master.by-other.by)&&!simd_length(master.bz-other.bz));
            assert(master.ice==other.ice&&master.dust==other.dust&&master.track==other.track);
            assert(master.light==other.light&&master.wave==other.wave&&master.beacon==other.beacon);
            assert(!simd_length(master.answer-other.answer));
            assert(master.title==other.title&&master.trail==other.trail&&master.fade==other.fade);
        }
        assert(!simd_length(master.eye-warm.eye)&&!simd_length(master.right-warm.right));
        assert(!simd_length(master.primary-warm.primary)&&!simd_length(master.moon-warm.moon));
        float dot=simd_dot(master.star,warm.star);
        assert(fabs(acosf(dot)*180/piC-6.)<.001);
        if(simd_length(master.eye-fast.eye)>.00001)moves++;
        float a=master.phase, d=a+.35*sinf(a*piC)/piC;
        minShift=std::min(minShift,d-a);maxShift=std::max(maxShift,d-a);
        assert(d>=0&&d<=1);
    }
    printf("1344 frames | cuts, pose, ice, pulses and titles unchanged | +6 degree tilt verified | camera moved in %d frames | max dolly delta %.3f\n",moves,maxShift);
}
