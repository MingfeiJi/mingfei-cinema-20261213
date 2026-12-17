// 两次原生动画渲染使用同一台摄影机，按修改过的真实顶点的世界投影拼接。
// 不挪像素、不插帧，动作区域内只用新灯光采样。只在没有几何变化的外围柔和交接。
#include <png.h>
#include <algorithm>
#include <vector>
#include <iostream>
#include <cstdlib>
#include <cstdio>
#include <cmath>
#include <cassert>
using namespace std;
using Bytes=vector<unsigned char>;
int w,h;
Bytes read(const char* source) {
 auto file=fopen(source,"rb");assert(file);
 auto p=png_create_read_struct(PNG_LIBPNG_VER_STRING,NULL,NULL,NULL);assert(p);
 auto m=png_create_info_struct(p);assert(m);
 if(setjmp(png_jmpbuf(p)))exit(81);
 png_init_io(p,file);png_read_info(p,m);
 assert(png_get_image_width(p,m)==w && png_get_image_height(p,m)==h);
 assert(png_get_bit_depth(p,m)==8);
 if(png_get_color_type(p,m)==PNG_COLOR_TYPE_RGBA)png_set_strip_alpha(p);
 png_read_update_info(p,m);assert(png_get_rowbytes(p,m)==w*3);
 Bytes image(w*h*3);
 for(int y=0;y<h;y++)png_read_row(p,&image[y*w*3],NULL);
 png_read_end(p,m);png_destroy_read_struct(&p,&m,NULL);
 fclose(file);
 return image;
}
void save(const char* name,Bytes& data){
 auto f=fopen(name,"wb");assert(f);
 auto p=png_create_write_struct(PNG_LIBPNG_VER_STRING,NULL,NULL,NULL);assert(p);auto m=png_create_info_struct(p);assert(m);
 if(setjmp(png_jmpbuf(p)))exit(82);
 png_init_io(p,f);png_set_IHDR(p,m,w,h,8,PNG_COLOR_TYPE_RGB,PNG_INTERLACE_NONE,PNG_COMPRESSION_TYPE_BASE,PNG_FILTER_TYPE_BASE);
 png_set_sRGB(p,m,PNG_sRGB_INTENT_PERCEPTUAL);
 png_set_compression_level(p,2);png_set_filter(p,0,PNG_FILTER_SUB|PNG_FILTER_UP|PNG_FILTER_PAETH);
 png_write_info(p,m);
 for(int y=0;y<h;y++)png_write_row(p,data.data()+y*w*3);
 png_write_end(p,m);png_destroy_write_struct(&p,&m);fclose(f);
}
double edge(double x,int f){if(f<=0||x>=f)return 1.;double u=clamp(x/f,0.,1.);return u*u*(3.-2.*u);}
int main(int argc,char** argv){
 assert(argc==14);w=atoi(argv[4]);h=atoi(argv[5]);
 int l=atoi(argv[6]),t=atoi(argv[7]),r=atoi(argv[8]),b=atoi(argv[9]);
 int f0=atoi(argv[10]),f1=atoi(argv[11]),f2=atoi(argv[12]),f3=atoi(argv[13]);
 assert(w>0&&h>0&&l>=0&&r<=w&&t>=0&&b<=h&&r>l&&b>t);
 auto bottom=read(argv[1]),top=read(argv[2]);
 double peak=0,roll=0,diff=0,n=0,nf=0;
 int dark=0,big=0;
 for(int y=t;y<b;y++){
  double v=edge(y+.5-t,f1)*edge(b-y-.5,f3);
  for(int x=l;x<r;x++){
   double alpha=v*edge(x+.5-l,f0)*edge(r-x-.5,f2);
   int i=(y*w+x)*3;
   if(max({top[i],top[i+1],top[i+2]})<2&&max({bottom[i],bottom[i+1],bottom[i+2]})>77)dark++;
   for(int j=0;j<3;j++,i++){
    int a=bottom[i],d=top[i],q=abs(a-d);
    if(alpha<.5 && alpha>.02){nf++;roll+=q;if(q>35)big++;}
    if(alpha>=.999){diff+=q;n++;peak=max(peak,double(q));}
    bottom[i]=uint8_t(lround(a+alpha*(d-a)));
   }
  }
 }
 cout<<n<<" "<<peak<<" "<<diff/max(1.,n)<<" "<<roll/max(1.,nf)<<" "<<dark<<" "<<big/max(1.,nf)<<endl;
 assert(dark<5 && roll/max(1.,nf)<11 && big/max(1.,nf)<.045);
 save(argv[3],bottom);
 return 0;
}
