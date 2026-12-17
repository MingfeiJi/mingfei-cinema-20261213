// 《第三声从哪儿来》帧内标注。输入与输出均为 1080 × 1920、直通的 RGBA 帧。
// 右眼、鼻下和下颌的位置直接读取 Blender 摄影机逐帧投影出的坐标。
#import <AppKit/AppKit.h>
#import <CoreText/CoreText.h>
#import <ImageIO/ImageIO.h>
#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <string>
#include <cmath>
#include <vector>
#include <sstream>
#include <unistd.h>
using namespace std;
static const int W=1080,H=1920;
static const int warm=0xfff5dc,light=0xffce84,deep=0x0c1317,tea=0x461f12;
static NSString *Min=@"STSongti-SC-Bold",*Cn=@"PingFangSC-Medium",*Thin=@"PingFangSC-Regular",*No=@"AvenirNext-Medium";
static CGColorSpaceRef cs;static CGContextRef c;static CGImageRef plate;
static vector<uint8_t> pix(W*H*4);
struct Word{int a,b;string x;};
static vector<Word> words;
static double points[114][3][2],wave[225];
static float ease(float v){v=clamp(v,0.f,1.f);return v*v*(3-2*v);}
static float go(float f,float a,float b){return ease((f-a)/(b-a));}
static float gate(float f,float a,float b,float i=4,float o=4){return go(f,a,a+i)*(1-go(f,b-o,b));}
static auto color(int col,double a=1) {
 CGFloat rgba[4]={double(col>>16)/255.,double((col>>8)&255)/255.,double(col&255)/255.,clamp(a,0.,1.)};
 return CGColorCreate(cs,rgba);
}
static void fill(double x,double y,double w,double h,int col,double a=1.) {
 auto t=color(col,a);CGContextSetFillColorWithColor(c,t);CGColorRelease(t);
 CGContextFillRect(c,CGRectMake(x,H-y-h,w,h));
}
static void stroke(int col,double a,double width=1.5){
 auto t=color(col,a);CGContextSetStrokeColorWithColor(c,t);CGColorRelease(t);
 CGContextSetLineWidth(c,width);CGContextSetLineCap(c,kCGLineCapRound);
}
static void line(double x,double y,double xx,double yy,int col=light,double a=1,double width=1.5){
 stroke(col,a,width);CGContextMoveToPoint(c,x,H-y);CGContextAddLineToPoint(c,xx,H-yy);CGContextStrokePath(c);
}
static void circle(double x,double y,double r,int col=warm,double a=1,double width=0){
 CGRect b=CGRectMake(x-r,H-y-r,r*2,r*2);
 if(width>0){stroke(col,a,width);CGContextStrokeEllipseInRect(c,b);}
 else{auto t=color(col,a);CGContextSetFillColorWithColor(c,t);CGColorRelease(t);CGContextFillEllipseInRect(c,b);}
}
static void glyphShade(float blur,float opacity,float y=0,int col=0x120a0a) {
 auto t=color(col,opacity);CGContextSetShadowWithColor(c,CGSizeMake(0,-y),blur,t);CGColorRelease(t);
}
static void gr(float a,float b,float start,float end,int tone=0x040b11){
 auto x=color(tone,start),y=color(tone,end);
 auto g=CGGradientCreateWithColors(cs,(__bridge CFArrayRef)@[(__bridge id)x,(__bridge id)y],nullptr);
 CGContextDrawLinearGradient(c,g,CGPointMake(0,H-a),CGPointMake(0,H-b),kCGGradientDrawsBeforeStartLocation|kCGGradientDrawsAfterEndLocation);
 CGGradientRelease(g);CGColorRelease(x);CGColorRelease(y);
}
static void type(NSString* value,double x,double y,double size,NSString* font=Min,double gap=0,int ink=warm,double opacity=1,double align=.5){
 auto ft=CTFontCreateWithName((__bridge CFStringRef)font,size,nullptr);
 auto fc=color(ink,opacity);
 NSDictionary* a=@{(__bridge NSString*)kCTFontAttributeName:(__bridge id)ft,(__bridge NSString*)kCTForegroundColorAttributeName:(__bridge id)fc,(__bridge NSString*)kCTKernAttributeName:@(gap)};
 NSAttributedString* t=[[NSAttributedString alloc]initWithString:value attributes:a];
 CTLineRef l=CTLineCreateWithAttributedString((__bridge CFAttributedStringRef)t);
 CGContextSetTextPosition(c,0.,0.);
 CGRect b=CTLineGetImageBounds(l,c);
 CGContextSetTextPosition(c,x-align*b.size.width-b.origin.x,H-y-.5*b.size.height-b.origin.y);
 CTLineDraw(l,c);CFRelease(l);CGColorRelease(fc);CFRelease(ft);
}
static void seal(double x,double y,double r,double a,double turn=0.) {
 CGContextSaveGState(c);
 for(int i=0;i<5;i++){
  double th=turn+2.*M_PI/5*i-M_PI*.5,dx=cos(th),dy=sin(th);
  CGContextSaveGState(c);
  CGContextTranslateCTM(c,x+r*dx*.52,H-y-r*dy*.52);
  CGContextRotateCTM(c,-th);
  auto t=color(light,a);CGContextSetFillColorWithColor(c,t);CGColorRelease(t);
  CGContextFillEllipseInRect(c,CGRectMake(-r*.44,-r*.285,r*.94,r*.57));
  CGContextRestoreGState(c);
 }
 circle(x,y,r*.115,warm,a);CGContextRestoreGState(c);
}
static void label(NSString* a,double y,double dim=1.){
 CGContextSaveGState(c);CGContextSetAlpha(c,dim);
 fill(54,y-39,152,78,deep,.73);
 fill(54,y-39,3,78,light);
 type(a,130,y,42,Min,6);
 CGContextRestoreGState(c);
}
static void br(int f,double x,double y,double w,double h,double a) {
 CGContextSaveGState(c);glyphShade(6,.7);
 for(int i:{-1,1})for(int j:{-1,1}){
  double px=x+i*w*.5,py=y+j*h*.5;
  line(px,py,px-i*55,py,light,a,3.);
  line(px,py,px,py-j*55,light,a,3.);
 }
 CGContextRestoreGState(c);
}
static void original(int f){
 if(f<108)label(@"首版",159,gate(f,43,108));
 if(f>=82 && f<107){
  float t=go(f,82,92),q=gate(f,82,108);
  br(f,526,1252,627-110*t,656-115*t,q);
 }
 if(f>=108){
  label(@"首版",132);label(@"重制",1092);
  fill(0,957,W,5,light,.98);
  int j=f-108;
  float p=gate(j,31,52);
  if(p>0){
   double v=go(j,31,46);
   double x=904-20*v;
   line(x,703,x,703+685*v,light,p*.98,2.);
   circle(x,703,6,warm,p);circle(x,703+685*v,6,warm,p);
   circle(x,703,16,light,p,2);circle(x,703+685*v,16,light,p,2);
  }
 }
}
static void reference(int f){
 int j=f-160;
 double a=gate(j,-1,100,6,18);if(!a)return;
 CGContextSaveGState(c);
 CGContextSetAlpha(c,a);
 gr(0,571,.91,0);
 const double w=984,h=328,x=48,y=111;
 // 设定稿本身从头到尾保持长宽比和位置。只移动指示线。
 CGContextSetInterpolationQuality(c,kCGInterpolationHigh);
 CGContextDrawImage(c,CGRectMake(x,H-y-h,w,h),plate);
 double q=go(j,7,42),t=go(j,49,85);
 double sm[3]={1-q,q-t,t};
 for(int i=0;i<3;i++){
  double l=x+i*w/3;
  fill(l,y,w/3,h,0x06151a,(1-sm[i])*.36);
  fill(l,y+h-4,w/3,4,light,sm[i]);
  NSString* name=@[@"正面",@"斜侧",@"正侧"][i];
  type(name,l+w/6,y+h+38,30,Cn,6,sm[i]>.5?light:warm,.63+.37*sm[i]);
 }
 type(@"花娘",x,69,39,Min,6,warm,1,0);line(163,69,906,69,light,.54,1);
 type(@"三视图",x+w,69,28,Cn,5,light,.95,1);
 double rows[]={319./724.,411./724.,527./724.};
 double pos[][3]={{.158,.537,.902},{.191,.566,.923},{.191,.563,.902}};
 for(int i=0;i<3;i++){
  int st=31+i*15;double s=go(j,st,st+11),k=gate(j,st,st+25,4,7);
  if(!s)continue;
  double yy=y+rows[i]*h;
  line(x,yy,x+w*s,yy,light,.44+.44*k,1.1+1.0*k);
  for(int h0=0;h0<3;h0++){
   double xx=x+pos[i][h0]*w;
   if(pos[i][h0]<s)circle(xx,yy,3.5+2*k,warm,.76);
  }
  if(k>0){
   double px=points[j][i][0],py=points[j][i][1];
   double y0=py-64,x0=136;
   CGContextSaveGState(c);
   glyphShade(5,.97);CGContextSetAlpha(c,a*k);
   line(x0,y0,px-106,y0,light,.97,2);
   line(px-106,y0,px-23,py,light,.97,2);
   circle(px,py,15+(1-k)*10,warm,1,2.5);
   circle(px,py,4,light,1);
   type(@[@"眼睛",@"鼻底",@"下巴"][i],x0,y0-38,38,Cn,4,warm,1,0);
   CGContextRestoreGState(c);
  }
 }
 CGContextRestoreGState(c);
}
static void timber(int f){
 float a=gate(f,479,544,9,9);if(a<=0)return;
 CGContextSaveGState(c);CGContextSetAlpha(c,a);
 gr(1320,1861,0,.47);
 const double base=1512, left=124, span=832;
 double p=clamp((f-480.)/60.,0.,1.);
 auto at=[=](double sec){return left+span*(sec-480.)/60.;};
 double head=at(480+60*p);
 line(left,base,left+span,base,light,.5,1.25);
 for(int j=0;j<225;j++){
  double z=double(j)/224,x=left+span*z;if(z>p)break;
  double h0=wave[j]*71.;
  line(x,base-h0,x,base+h0,0xffcf82,.82,2.25);
 }
 for(int lead:{500,525}){
  double t=f-lead;if(t<0)continue;
  double x=at(lead);
  double v=go(t,0,19);
  circle(x,base,9+69*v,light,.83*(1-v),2.7);
  circle(x,base,5,warm,.96);
  NSString* w=lead==500?@"一":@"二";
  type(w,x,base+104,40,Min,0,warm,go(t,-1,3));
 }
 CGContextSaveGState(c);glyphShade(16,.9,0,0xffa951);
 circle(head,base,5,warm,.97);
 CGContextRestoreGState(c);CGContextRestoreGState(c);
}
static bool character=false;
static CGImageRef logotype;
static void lover(int f){
 if(f<1368)return;
 float a=go(f,1368,1391);float t=clamp((f-1368.)/72.,0.,1.);
 // 结尾把手卷中间的花和桥都留出来。字只落在案几上。
 CGContextSaveGState(c);CGContextSetAlpha(c,a);
 gr(0,687,.62,0.,0x0c0605);gr(1197,1812,.0,.59);
 double w=745,h=w*780./2017;
 double y=202-19*go(f,1368,1395);
 CGRect r=CGRectMake((W-w)*.5,H-y-h,w,h);
 CGContextSaveGState(c);CGContextSetInterpolationQuality(c,kCGInterpolationHigh);
 CGContextClipToMask(c,r,logotype);
 gr(y,y+h,1,1,0xffdda0);
 double p=go(f,1378,1424);CGFloat vals[]={1.,1.,.79,.0,1.,1.,.99,.91,1.,1.,.85,.0};
 CGFloat locs[]={0.,.5,1.};auto g=CGGradientCreateWithColorComponents(cs,vals,locs,3);
 double q=(W+610)*p-240;
 CGContextDrawLinearGradient(c,g,CGPointMake(q-246,H-y),CGPointMake(q+154,H-y-h*.46),0);
 CGGradientRelease(g);
 CGContextRestoreGState(c);
 glyphShade(9,.7,3);
 type(@"人 物 篇",540,546,36,Min,6,warm,a);
 line(306,546,409,546,light,.72*a,1.6);line(671,546,774,546,light,.72*a,1.6);
 seal(540,1435,22,a,.28*t);
 type(@"这一枝不卖",540,1517,50,Min,11,warm,a);
 type(@"角色设定图、配音和音乐含 AI 生成内容",540,1614,29,Thin,2.,warm,.87*a);
 CGContextRestoreGState(c);
}
static void title(int f){
 int j=f-698;
 float a=gate(j,0,94,12,17);
 if(a<=0)return;
 CGContextSaveGState(c);CGContextSetAlpha(c,a);
 gr(540,1870,.0,.83);
 double y=1297+27*(1-go(j,0,23));
 glyphShade(13,.84,4);
 type(@"一声千里   /   幕后",W*.5,y,36,Cn,5,light,1);
 line(162,y,304,y,light,.76);line(776,y,918,y,light,.76);
 double g=gate(j,5,94,11,17);
 NSString* txt=@"第三声从哪儿来";
 for(int i=0;i<7;i++){
  double q=go(j,6+i*1.47,19+i*1.47);
  type([txt substringWithRange:NSMakeRange(i,1)],W*.5+(i-3)*123,y+153+16*(1.-q),106,Min,0,warm,q);
 }
 seal(W*.5,y+285,20,g,go(j,0,80)*M_PI*.4);
 CGContextRestoreGState(c);
}
static void caption(int f){
 for(auto& i:words)if(f>=i.a&&f<i.b){
  if(!character&&i.a>=698&&i.b<=795)return;
  float alpha=gate(f,i.a-1,i.b,2.5,2.5);
  CGContextSaveGState(c);CGContextSetAlpha(c,alpha);
  bool high=(f>=1290&&f<1450);
  float y=high?237:1581;
  if(f>=108&&f<160)y=1698;
  if(f>=951&&f<1050)y=1735;
  if(f>=1116&&f<1146)y=1694.;
  if(high)gr(0,447,.49,.0);else gr(y-268,y+239,.0,.49);
  double lift=4*(1.-go(f,i.a-1,i.a+4));
  NSString* t=[NSString stringWithUTF8String:i.x.c_str()];
  double size=(t.length>14?51.:56.);
  double gap=t.length>=12?1.4:2.3;
  for(int k=0;k<2;k++){
   CGContextSaveGState(c);
   glyphShade(k?4:16,k?.79:.86,k?2:5,0x070907);
   type(t,W*.5,y+lift,size,Min,gap,k?0xfff8eb:0x2b2219,1);
   CGContextRestoreGState(c);
  }
  CGContextRestoreGState(c);
 }
}
static void init(){
 cs=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
 character=getenv("PERSON")!=nullptr;
 if(character){
  NSString* lt=[NSString stringWithUTF8String:getenv("EMBLEM")];
  auto q=CGImageSourceCreateWithURL((__bridge CFURLRef)[NSURL fileURLWithPath:lt],nullptr);
  if(!q)exit(40);
  logotype=CGImageSourceCreateImageAtIndex(q,0,nil);CFRelease(q);
  if(!logotype)exit(41);
 }
 @autoreleasepool {
  NSString* path=[NSString stringWithUTF8String:getenv("DESIGN")];
  CGImageSourceRef src=CGImageSourceCreateWithURL((__bridge CFURLRef)[NSURL fileURLWithPath:path],nullptr);
  if(!src)exit(11);
  plate=CGImageSourceCreateImageAtIndex(src,0,nil);CFRelease(src);
  if(!plate||CGImageGetWidth(plate)!=2172||CGImageGetHeight(plate)!=724)exit(12);
 }
 ifstream ref("检片/定位.tsv");for(auto& frame:points)for(auto& p:frame){ref>>p[0]>>p[1];if(!ref)exit(13);}
 ifstream waves("检片/波形.tsv");for(auto& w:wave){waves>>w;if(!waves)exit(14);}
 string line;ifstream file(character?"检片/人物话字.tsv":"检片/话字.tsv");
 while(getline(file,line)){
  stringstream s(line); Word z;
  s>>z.a>>z.b;s.get();std::getline(s,z.x);if(z.x.size())words.push_back(z);
 }
 if(words.size()<(character?14:15))exit(15);
}
static void savejpg(const char* tag,int index){
 NSString* dst=[NSString stringWithFormat:@"检片/%@/%04d.jpg",character?@"人物排字":@"排字",index];
 CGImageRef bitmap=CGBitmapContextCreateImage(c);
 CGImageDestinationRef obj=CGImageDestinationCreateWithURL((__bridge CFURLRef)[NSURL fileURLWithPath:dst],CFSTR("public.jpeg"),1,nil);
 if(!obj)exit(16);
 CGImageDestinationAddImage(obj,bitmap,(__bridge CFDictionaryRef)@{(__bridge NSString*)kCGImageDestinationLossyCompressionQuality:@.92});
 if(!CGImageDestinationFinalize(obj))exit(17);
 CFRelease(obj);CGImageRelease(bitmap);
}
static void paint(int f,FILE* dry,const char* test){
 @autoreleasepool{
  c=CGBitmapContextCreate(pix.data(),W,H,8,4*W,cs,kCGImageAlphaPremultipliedLast|kCGBitmapByteOrder32Big);
  CGContextSetAllowsAntialiasing(c,true);CGContextSetShouldSmoothFonts(c,true);
  if(f>=44&&f<160)original(f);
  if(f>=160&&f<274)reference(f);
  if(f>=476&&f<545)timber(f);
  if(!character&&f>=698&&f<792)title(f);
  if(character)lover(f);
  CGContextFlush(c);
  if(dry&&fwrite(pix.data(),1,pix.size(),dry)!=pix.size())exit(21);
  caption(f);CGContextFlush(c);
  if(test)savejpg(test,f);else if(fwrite(pix.data(),1,pix.size(),stdout)!=pix.size())exit(22);
  CGContextRelease(c);
 }
}
int main(int argc,char**argv){
 @autoreleasepool {
  init();
  FILE* dry=nullptr;
  if(getenv("CLEAN"))dry=fdopen(atoi(getenv("CLEAN")),"wb");
  if(getenv("CLEAN")&&!dry)return 23;
  const char* test=getenv("PROOF");
  vector<int> order;
  if(argc==1)for(int i=0;i<(character?1440:1728);i++)order.push_back(i);
  else for(int i=1;i<argc;i++)order.push_back(atoi(argv[i]));
  for(int f:order){
   if(fread(pix.data(),1,pix.size(),stdin)!=pix.size()){fprintf(stderr,"读到第 %d 帧时输入结束\n",f);return 24;}
   paint(f,dry,test);
   if(!test&&(f==0||(f%120==119)))fprintf(stderr,"完成讲解画格 %d\n",f+1);
  }
  if(dry)fclose(dry);if(!test)fflush(stdout);
  if(character)CGImageRelease(logotype);CGImageRelease(plate);CGColorSpaceRelease(cs);
  return 0;
 }
}
