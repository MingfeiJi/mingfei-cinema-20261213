// 双次实拍的无损片层合成。眼部取自口型修订前的同一角度，嘴部保留改过内壁的渲染。
// 两次都用原生三维摄影机。区域外直接复制原采样，不重投影或做缩放。
#include <iostream>
#include <cmath>
#include <fstream>
#include <vector>
#include <cstdio>
#include <algorithm>
#include <cstdlib>
using namespace std;
double curve(double a,double b,double v){double x=clamp((v-a)/(b-a),0.,1.);return x*x*(3.-2.*x);}
int main(int ac,char**av){
 if(ac<6)return 10;
 int w=atoi(av[1]),h=atoi(av[2]),len=atoi(av[3]);
 FILE* raw=fdopen(atoi(av[4]),"rb"); ifstream pos(av[5]);
 if(!raw||!pos.good())return 11;
 const int n=w*h*3;
 vector<unsigned char> plate(n,0),render(n,0);
 for(int i=0;i<len;i++){
  double l,t,r,b,eyes;
  if(!(pos>>l>>t>>r>>b>>eyes))return 14;
  if(fread(plate.data(),1,n,raw)!=n||fread(render.data(),1,n,stdin)!=n)return 16;
  double dx=(r-l)*w,dy=(b-t)*h;
  double y1=eyes*h+.35*(t-eyes)*h,y2=eyes*h+.83*(t-eyes)*h;
  if(!(t>eyes && dx>0 && dy>0))return 19;
  for(int y=max(0,int(y1));y<min(h,int(b*h+dy*1.14)+1);y++){
   double f=curve(y1,y2,y+.5)*curve(b*h+1.14*dy,b*h+.534*dy,y+.5);
   for(int x=max(0,int(l*w-.475*dx));x<min(w,int(r*w+.475*dx)+1);x++){
    double val=f*curve(l*w-.475*dx,l*w-.175*dx,x+.5)*curve(r*w+.475*dx,r*w+.175*dx,x+.5);
    int j=(y*w+x)*3;
    for(int c=0;c<3;c++,j++){
     plate[j]=(unsigned char)lround((1.-val)*plate[j]+val*render[j]);
    }
   }
  }
  if(fwrite(plate.data(),1,n,stdout)!=n)return 18;
 }
 fclose(raw);fflush(stdout);return 0;
}
