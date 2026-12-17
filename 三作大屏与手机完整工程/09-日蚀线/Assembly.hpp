// Machined hardware in the focal plane. Axis convention matches Probe.hpp.
// A socket has a bevel, an annulus and a dark, recessed hexagon.
void socket(float3 p,float3 d,float3 x,float r,int m=Steel){
    lathe(p,d,x,r,-.0007f,r,.0018f,Obsidian,12);
    lathe(p,d,x,r,.0018f,r*.76f,.0024f,m,12);
    lathe(p,d,x,r*.76f,.0024f,r*.44f,.0024f,m,12);
    lathe(p,d,x,r*.49f,.00246f,.0f,.00246f,Obsidian,6);
}
void roundedBar(float3 p,float3 a,float3 b,float3 c,float bevel,int m) {
    // Flat-topped cover with a machined chamfer.
    float3 ca=a-unit(a)*bevel, cb=b-unit(b)*bevel, cc=c-unit(c)*bevel,n=unit(c);
    quad(p-ca-cb+c,p+ca-cb+c,p+ca+cb+c,p-ca+cb+c,m,n,n);
    quad(p-a-b-c,p+a-b-c,p+a+b-c,p-a+b-c,m,-n,-n);
    for(float t:{-1.f,1.f}){
        float3 s=t*unit(b),r=t*unit(a);
        float3 bs=unit(s+n),ar=unit(r+n);
        quad(p-a+t*b+cc,p+a+t*b+cc,p+ca+t*cb+c,p-ca+t*cb+c,m,bs,bs);
        quad(p-a+t*b-c,p+a+t*b-c,p+a+t*b+cc,p-a+t*b+cc,m,s,s);
        quad(p+t*a-b+cc,p+t*a+b+cc,p+t*ca+cb+c,p+t*ca-cb+c,m,ar,ar);
        quad(p+t*a-b-c,p+t*a+b-c,p+t*a+b+cc,p+t*a-b+cc,m,r,r);
    }
}
void lead(float3 a,float3 b,float3 c,float3 d,float radius,int material){
    float3 prev=a;
    for(int i=1;i<=15;i++){
        float t=i/15.f,h=1-t;
        float3 next=(h*h*h)*a+(3*t*h*h)*b+(3*h*t*t)*c+(t*t*t)*d;
        float3 tangent=unit(next-prev);
        lathe(prev,tangent,unit(crossp(tangent,fabsf(tangent.y)>.96?X:Y)),radius,-.001f,radius,simd_length(next-prev)+.001f,material,7);
        prev=next;
    }
}
void optics(){
    // The polished oblate cover continues all the way to the centre.
    for(int i=0;i<46;i++){
        float a=i*piC/92.f,b=(i+1)*piC/92.f;
        float3 l=v(.192*cosf(a),0,.461+.119*sinf(a)),k=v(.192*cosf(b),0,.461+.119*sinf(b));
        float3 ln=unit(v(cosf(a)/.192f,0,sinf(a)/.119f)),kn=unit(v(cosf(b)/.192f,0,sinf(b)/.119f));
        for(int j=0;j<160;j++){
            float u=2*piC*j/160,vv=2*piC*(j+1)/160;
            Vertex A{rz(l,u),rz(ln,u),q(Sapphire,0,0,0)},B{rz(l,vv),rz(ln,vv),q(Sapphire,0,0,0)};
            Vertex C{rz(k,vv),rz(kn,vv),q(Sapphire,0,0,0)},D{rz(k,u),rz(kn,u),q(Sapphire,0,0,0)};
            craft.insert(craft.end(),{A,B,C,A,C,D});
        }
    }
}
void assembly(){
    band(.194,.487,.197,.493,Steel);
    band(.197,.493,.201,.493,Obsidian);
    band(.201,.493,.203,.49,Steel);
    band(.207,.49,.208,.497,Brass);
    band(.208,.497,.212,.498,Steel);
    band(.212,.498,.214,.505,Obsidian);
    band(.255,.506,.257,.508,Obsidian);
    band(.257,.508,.26,.508,Brass);
    band(.26,.508,.264,.506,Steel);
    band(.265,.489,.269,.492,Obsidian);
    band(.269,.492,.273,.49,Brass);
    band(.273,.49,.273,.48,Steel);
    // Vented sectors bolted over the ceramic heat shield.
    for(int i=0;i<12;i++){
        float a=(i+.5f)*piC/6;
        float3 radial=rz(X,a),tan=rz(Y,a);
        float3 o=radial*.344f+Z*.392f;
        roundedBar(o,tan*.055f,Z*.014f,radial*.008f,.003f,Steel);
        roundedBar(o+radial*.008f,tan*.031f,Z*.01f,radial*.002f,.001f,Obsidian);
        for(float side:{-1.f,1.f})socket(o+side*tan*.042f+radial*.008f,radial,tan,.006f);
        for(int j=0;j<6;j++)
            slab(o+radial*.011f+tan*((j-2.5f)*.009f),tan*.001f,Z*.009f,radial*.001f,i==10?Amber:Steel);
    }
    // Positive engagement ridges on the aperture collar.
    for(int i=0;i<80;i++){
        float a=i*piC/40;
        float3 e=rz(X,a),f=rz(Y,a);
        float3 o=e*.343f+Z*.433f;
        roundedBar(o,f*.006f,Z*.0075f,e*.003f,.0014f,i%10?Obsidian:Brass);
    }
    for(int j=0;j<8;j++){
        float a=piC*(j+.5f)/4;
        float3 radial=rz(X,a),tangent=rz(Y,a);
        float3 origin=radial*.406f+Z*.33f;
        // Replace bare lamp cylinders by a recessed glass with a metal guard.
        lathe(origin,Z,X,.031,0,.030,.009,Obsidian,28);
        lathe(origin,Z,X,.030,.009,.024,.014,Steel,28);
        lathe(origin,Z,X,.024,.014,.024,.028,Brass,28);
        lathe(origin,Z,X,.024,.028,.021,.031,Steel,28);
        lathe(origin,Z,X,.021,.031,.017,.031,Obsidian,28);
        lathe(origin,Z,X,.017,.031,.014,.033,Steel,28);
        lathe(origin,Z,X,.014,.033,.012,.035,Running,28);
        lathe(origin,Z,X,.012,.035,0,.038,Running,28);
        for(float s:{-1.f,1.f}){
            socket(origin+tangent*(s*.043f)-radial*.005f,Z,radial,.0065f,Brass);
        }
        float3 e=rz(X,a+.183f),f=rz(Y,a+.183f);
        float3 part=e*.389f+Z*.33f;
        if(j%3==2) {
            roundedBar(part+Z*.001f,e*.022f,f*.019f,Z*.0025f,.001f,Obsidian);
            for(int k=0;k<9;k++){
                float3 at=part+Z*.0038f+(k-4.f)*.0037f*f;
                slab(at,e*.017f,f*(k%3==0?.0011f:.00057f),Z*.0004f,Shell);
            }
        } else if(j%2==0) {
            for(int k=-2;k<=2;k++){
                roundedBar(part+k*.008f*f,e*.017f,f*.0027f,Z*.0016f,.0006f,k==0?Amber:Obsidian);
            }
        } else {
            roundedBar(part,e*.015f,f*.02f,Z*.003f,.0012f,Steel);
            socket(part+Z*.003f,Z,e,.011f);
        }
    }
    // Three insulated feeds run from the electronics shelf to each hinge.
    for(float side:{-1.f,1.f}){
        float3 out=side*X;
        for(float sign:{-1.f,1.f}){
            float3 up=sign*Y;
            float3 h=.84f*out+.282f*up;
            for(float ds:{-1.f,1.f}){
                float3 e=Z*ds;
                lathe(h,e,X,.078,.063,.078,.084,Steel,28);
                lathe(h,e,X,.078,.084,.071,.09,Brass,28);
                lathe(h,e,X,.071,.09,.052,.09,Obsidian,28);
                lathe(h,e,X,.052,.09,.041,.097,Steel,28);
                lathe(h,e,X,.041,.097,0,.097,Obsidian,28);
                socket(h+e*.097f,e,X,.03f,Brass);
                for(int j=0;j<6;j++)socket(h+e*.09f+rz(X,j*piC/3)*.061f,e,Y,.0065f);
            }
            float3 gin=out*.613f+up*.044f;
            strut(out*.587f,out*.602f,.092,Steel,26);
            strut(out*.644f,out*.661f,.092,Obsidian,26);
            strut(out*.664f,out*.673f,.092,Steel,26);
            for(int n=0;n<3;n++){
                float3 a=out*.465f+up*(.16f+n*.018f)+Z*.133f;
                float3 b=out*.657f+up*.078f+Z*(.13f+n*.024f);
                float3 c=out*.621f+up*.336f+Z*(.036f+n*.021f);
                float3 d=h-out*.062f+Z*(.039f-n*.016f);
                lead(a,b,c,d,.0063f,n==0?Wire:n==1?Brass:Obsidian);
                strut(a-out*.017f,a+out*.044f,.009f,Steel);
            }
            strut(gin,h-out*.03f,.027f,Obsidian,12);
        }
    }
    for(int i=0;i<16;i++) {
        float a=piC*i/8;
        float3 e=rz(X,a),t=rz(Y,a);
        float3 base=e*.506f+Z*.123f;
        for(float h:{-.059f,.059f})for(float side:{-1.f,1.f})
            socket(base+Z*h+side*.062f*t+e*.003f,e,t,.005f);
        for(int k=0;k<10;k++){
            float3 x=e*.513f+Z*(-.192f+.019f*k);
            slab(x,t*.077f,e*.0035f,Z*.0025f,i%5?Steel:Obsidian);
        }
        float3 r=rz(X,a+.19635f),b=rz(Y,a+.19635f);
        strut(r*.509f-Z*.263f,r*.509f+Z*.243f,.009,Steel,8);
        for(float z:{-.211f,.175f}) {
            roundedBar(.508f*r+Z*z,b*.021f,Z*.009f,r*.013f,.004f,Brass);
        }
    }
}
