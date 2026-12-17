// 用 CoreText 为 15 秒竖屏成片题字。输入与输出都是每秒 24 帧的 1080 × 1920 RGBA。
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
static CGColorSpaceRef cs;static CGContextRef c;
static vector<uint8_t> pix(W*H*4);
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
// 《眼里有灯》。按时间线的实际画格在竖屏画面上标出同机位的两次演算。
static void head(NSString* value,int y,float appear){
 if(appear<=0)return;
 CGContextSaveGState(c);
 CGContextSetAlpha(c,appear);
 gr(y-200,y+255,0.,.49,0x1b0c08);
 glyphShade(13.,.87,2.);
 type(value,540.,y+10.*(1.-appear),61.,Min,6.,warm);
 double len=83.*appear;
 line(540.-len-33,y+83.,507,y+83.,light,.72,1.6);
 line(573,y+83.,573+len,y+83.,light,.72,1.6);
 seal(540.,y+83.,13.,.96,.33*appear);
 CGContextRestoreGState(c);
}
static void markSide(NSString* v,double y,bool old){
 CGContextSaveGState(c);
 int accent=old?0xe7dcc1:0xf8d287;int color=old?0x1d1815:0x78291b;
 fill(56,y-32,134,64,color,.82);
 fill(56,y-32,3.,64,accent,.94);
 type(v,123,y,36,Min,4,old?0xf4ebd7:0xffe8b9);
 CGContextRestoreGState(c);
}
static void compareStrip(int f,int first,int stop,NSString* copy,bool slowed){
 // 把说明放在两格之间。两个动作区保持干净。
 for(int i=0;i<2;i++){
  CGContextSaveGState(c);
  CGContextClipToRect(c,CGRectMake(0,H*(1-i)/2,W,H/2));
  if(i==0)gr(768.,960,0,.77,0x211511);
  else gr(960.,1147,.75,0,0x211511);
  CGContextRestoreGState(c);
 }
 double p=go(f,first,stop-1);
 markSide(@"修前",136,true);
 markSide(@"修后",1096,false);
 CGContextSaveGState(c);glyphShade(11,.92,2);
 type(copy,540,958,46,Min,4,0xffedc8);
 if(slowed)type(@"半速",1008,136,34,Cn,3.,0xffedc8,.96,1.);
 CGContextRestoreGState(c);
 double xleft=540-copy.length*25.-44.,xright=1080.-xleft;
 line(64.,960.,xleft,960.,light,.82,1.6);
 line(xright,960.,1016.,960.,light,.82,1.6);
 seal(xleft-6,960.,9.,1.,p*1.1);
 seal(xright+6,960.,9.,1.,p*1.1);
}
static void pointer(int f){
 static const double cy[]={419,419,420,420,421,421,422,423,424,424,426,426,426,426,426,425,425,425,425};
 int n=clamp((f-197)/2,0,18);
 double a=gate(f,198,234,6,8),radius=70+25*(1.-go(f,198,205));
 if(a<.01)return;
 CGContextSaveGState(c);
 for(int k:{0,960}){
  double cx=217.,y=cy[n]+k;
  glyphShade(4,.59,2.);
  circle(cx,y,radius,0xffedb3,a*.93,2.9);
  line(cx-1,y-radius-35,cx+1,y-radius-35,0xffedb3,a,6.);
  line(cx,y-radius-33,cx,y-radius-9,0xffedb3,a*.93,2.);
 }
 CGContextRestoreGState(c);
}
static void printStory(int f){
 if(f<42)head(@"先看她的眼睛",1470,1-go(f,34,42));
 if(f>=42&&f<109)compareStrip(f,42,109,@"窗光回到眼里",false);
 if(f>=129&&f<197)head(@"再看她的嘴角",1470,gate(f,129,197,8,6));
 if(f>=197&&f<249)compareStrip(f,197,249,@"收掉嘴角那道细线",true);
 if(f>=198&&f<=234)pointer(f);
 if(f>=279){
  float a=gate(f,279,359,16,12);
  CGContextSaveGState(c);CGContextSetAlpha(c,a);
  gr(865,1558,0.,.72,0x21100a);
  glyphShade(8.,.69,5);
  type(@"眼里有灯",540,1320+20.*(1.-a),102,Min,13.,warm);
  seal(540.,1435.,13.,.84,f*.004);
  line(367,1435,503,1435,light,.7,1.5);line(577,1435,713,1435,light,.7,1.5);
  type(@"花过虹桥  ·  人物特写",540,1522,42,Min,6.,0xffdfac);
  type(@"角色设定与歌声含 AI 生成内容",540,1623,27,Thin,2.,warm,.9);
  CGContextRestoreGState(c);
 }
}
int main(int argc,char**argv){@autoreleasepool{
 cs=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
 vector<int> frames;
 if(argc>1){ifstream f(argv[1]);int n;while(f>>n)frames.push_back(n);}
 if(frames.empty())for(int n=0;n<360;n++)frames.push_back(n);
 for(int f:frames){@autoreleasepool {
  if(fread(pix.data(),1,pix.size(),stdin)!=pix.size())return 12;
  c=CGBitmapContextCreate(pix.data(),W,H,8,4*W,cs,kCGImageAlphaPremultipliedLast|kCGBitmapByteOrder32Big);
  if(!c)return 24;
  CGContextSetAllowsAntialiasing(c,true);
  CGContextSetShouldSmoothFonts(c,true);printStory(f);CGContextFlush(c);
  if(fwrite(pix.data(),1,pix.size(),stdout)!=pix.size())return 22;
  CGContextRelease(c);
 }}
 CGColorSpaceRelease(cs);return 0;
}}