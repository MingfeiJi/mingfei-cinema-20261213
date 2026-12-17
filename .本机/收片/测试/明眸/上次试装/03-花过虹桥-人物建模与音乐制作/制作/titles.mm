// 题签、刻时和标题层。用于影片片尾、视频封面和前后对照片段。
#import <AppKit/AppKit.h>
#import <CoreText/CoreText.h>
#import <ImageIO/ImageIO.h>
#include <vector>
#include <cmath>
#include <algorithm>
using namespace std;
static CGContextRef c;
static CGColorSpaceRef rgb;
static int W,H;
static vector<unsigned char> bits;
static const int cream=0xffedc4,gild=0xfac589,chalk=0xfff7e7;
static NSString *song=@"STSongti-SC-Bold",*sans=@"PingFangSC-Medium",*numb=@"AvenirNext-Medium";
static CGColorRef color(int val,double a=1.){
 CGFloat v[4]={double((val>>16)&255)/255.,double((val>>8)&255)/255.,double(val&255)/255.,a};
 return CGColorCreate(rgb,v);
}
static void start(int w,int h){
 W=w;H=h;
 bits.assign(W*H*4,0);
 c=CGBitmapContextCreate(bits.data(),W,H,8,W*4,rgb,kCGImageAlphaPremultipliedLast|kCGBitmapByteOrder32Big);
 CGContextSetAllowsAntialiasing(c,true);CGContextSetShouldSmoothFonts(c,true);
}
static void endplate(NSString *fn){
 NSString *name=[NSString stringWithFormat:@"../测试/题签/%@.png",fn];
 auto frame=CGBitmapContextCreateImage(c);
 auto target=CGImageDestinationCreateWithURL((__bridge CFURLRef)[NSURL fileURLWithPath:name],CFSTR("public.png"),1,nullptr);
 CGImageDestinationAddImage(target,frame,nil);
 if(!CGImageDestinationFinalize(target))exit(11);
 CGImageRelease(frame);CFRelease(target);CGContextRelease(c);
}
static void rect(float x,float y,float w,float h,int val,double a=1.,float r=0.){
 auto ink=color(val,a);CGContextSetFillColorWithColor(c,ink);CGColorRelease(ink);
 auto path=CGPathCreateWithRoundedRect(CGRectMake(x,H-y-h,w,h),r,r,nullptr);CGContextAddPath(c,path);CGContextFillPath(c);CGPathRelease(path);
}
static void glyphShadow(float y=5,float blur=11,float alpha=.91){
 auto ink=color(0x130a09,alpha);CGContextSetShadowWithColor(c,CGSizeMake(0,-y),blur,ink);CGColorRelease(ink);
}
static void type(NSString *s,float x,float y,float size,float track=0,int ide=cream,NSString *font=song,bool middle=true,float alpha=1.){
 auto f=CTFontCreateWithName((__bridge CFStringRef)font,size,nullptr);
 auto t=color(ide,alpha);
 auto attrs=@{(__bridge NSString*)kCTFontAttributeName:(__bridge id)f,(__bridge NSString*)kCTForegroundColorAttributeName:(__bridge id)t,NSKernAttributeName:@(track)};
 auto text=[[NSAttributedString alloc]initWithString:s attributes:attrs];
 auto line=CTLineCreateWithAttributedString((__bridge CFAttributedStringRef)text);
 CGContextSetTextPosition(c,0,0);
 auto q=CTLineGetImageBounds(line,c);
 CGContextSetTextPosition(c,x-(middle?.5*q.size.width:0)-q.origin.x,H-y-.5*q.size.height-q.origin.y);
 CTLineDraw(line,c);
 CFRelease(line);CGColorRelease(t);CFRelease(f);
}
static void shade(int tone,CGPoint p1,CGPoint p2,float v0,float v1){
 auto a=color(tone,v0),b=color(tone,v1);
 auto grad=CGGradientCreateWithColors(rgb,(__bridge CFArrayRef)@[(__bridge id)a,(__bridge id)b],nullptr);
 CGContextDrawLinearGradient(c,grad,CGPointMake(p1.x,H-p1.y),CGPointMake(p2.x,H-p2.y),kCGGradientDrawsBeforeStartLocation|kCGGradientDrawsAfterEndLocation);
 CGGradientRelease(grad);CGColorRelease(a);CGColorRelease(b);
}
static void star(float x,float y,float r,int col){
 auto ink=color(col);CGContextSetFillColorWithColor(c,ink);CGColorRelease(ink);
 for(int i=0;i<8;i++){float theta=float(i)*M_PI_4;float q=r*(i%2?.312:1.);
  if(i==0)CGContextMoveToPoint(c,x+q*cos(theta),H-y+q*sin(theta));
  else CGContextAddLineToPoint(c,x+q*cos(theta),H-y+q*sin(theta));}
 CGContextClosePath(c);CGContextFillPath(c);
}
static void seal(float cx,float cy,float s=1.){
 CGContextSaveGState(c);CGContextTranslateCTM(c,cx,H-cy);CGContextRotateCTM(c,-.0421);CGContextTranslateCTM(c,-cx,-(H-cy));
 rect(cx-23*s,cy-43*s,46*s,86*s,0xba3723,.954,5.*s);
 type(@"汴",cx,cy-19*s,32*s,0,chalk);
 type(@"河",cx,cy+17*s,32*s,0,chalk);
 CGContextRestoreGState(c);
}
static void logo(float x,float y,float w,bool sig=true){
 auto url=[NSURL fileURLWithPath:@"../设定/08-片名字标.png"];
 auto src=CGImageSourceCreateWithURL((__bridge CFURLRef)url,nil);
 auto emblem=CGImageSourceCreateImageAtIndex(src,0,nullptr);
 float h=w*(float)CGImageGetHeight(emblem)/CGImageGetWidth(emblem);
 auto dest=CGRectMake(x-.5*w,H-y-.5*h,w,h);
 CGContextSaveGState(c);
 CGContextSetInterpolationQuality(c,kCGInterpolationHigh);glyphShadow(5.,18.,1.);
 CGContextDrawImage(c,dest,emblem);CGContextRestoreGState(c);
 CGContextSaveGState(c);
 CGContextClipToMask(c,dest,emblem);shade(0xffefcb,{0,y-.43*h},{0,y+.46*h},.21,.52);
 shade(0xf6af4d,{0,y-.21*h},{0,y+.45*h},.0,.481);
 CGContextRestoreGState(c);CGImageRelease(emblem);CFRelease(src);
 if(sig)seal(x+.51*w,y+.198*h,.00118*w);
}
static void label(float x,float y,NSString *name,int n){
 float len=n*50+45;
 rect(x,y,len,76,0x171312,.763,4);rect(x,y,5,76,0xe0a656);
 type(name,x+.5*len,y+38,40,6,chalk);
}
static void lane(float x,float y,float width,NSString *caption,float size,float track=8.){
 type(caption,x,y,size,track,cream);
 for(int m=-1;m<=1;m+=2){
  rect(x+m*width*.472-49,y,98,1.5,gild,.82);
  star(x+m*(width*.472-54),y+1,6.,cream);
 }
}
int main(){@autoreleasepool{
 rgb=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
 [[NSFileManager defaultManager]createDirectoryAtPath:@"../测试/题签" withIntermediateDirectories:YES attributes:nil error:nil];
 start(1920,1080);
 shade(0x100805,{1092,532},{1842,500},0.,.46);logo(1460,477,642);
 CGContextSaveGState(c);glyphShadow();lane(1462,646,583,@"汴河一日　音乐短片",31.,9.);CGContextRestoreGState(c);
 endplate(@"横屏");
 start(1080,1920);
 shade(0x090e16,{540,982},{540,1776},0.,.58);logo(506,1322,838);
 CGContextSaveGState(c);glyphShadow();lane(529,1536,698,@"汴河一日　音乐短片",35.,9.);CGContextRestoreGState(c);
 endplate(@"竖屏");
 start(1080,1920);
 shade(0x0b101c,{540,981},{540,1713},0.,.692);logo(507,1351,821);
 CGContextSaveGState(c);glyphShadow();lane(534,1567,666,@"一枝花过满城灯",39.,11.);CGContextRestoreGState(c);
 endplate(@"灯市");
 start(1080,1920);
 shade(0x0b101c,{540,978},{540,1722},0.,.581);
 CGContextSaveGState(c);glyphShadow();type(@"画里卖花人",501,1504,133,21,chalk);
 lane(518,1653,697,@"从三视图到银幕",42,11.);CGContextRestoreGState(c);
 seal(924,1508,1.15);
 endplate(@"人物");
 start(1080,1920);
 shade(0x07131a,{540,946},{540,1720},0.,.651);
 logo(509,1325,790);
 endplate(@"片尾");
 start(1080,1920);
 shade(0x140d0b,{540,1064},{540,1740},0.,.65);
 CGContextSaveGState(c);glyphShadow();type(@"画里卖花人",516,1493,113,21,chalk);
 lane(515,1623,678,@"汴河一日　人物篇",34.,9.);CGContextRestoreGState(c);
 endplate(@"一瞥");
 start(1080,1920);
 rect(0,957,1080,6,0xfde0ab,.96);label(68,132,@"首版",2);label(68,1040,@"重制",2);
 endplate(@"街角");
 start(1080,1920);
 rect(0,0,1080,1920,0x121211);
 for(int j=0;j<3;j++){
  float y=202+526*j;
  NSString *kind=@[@"角色设定",@"素胎转台",@"着色定妆"][j];
  type(@[@"壹",@"贰",@"叁"][j],71,y-4,42,0,0xe2b477);
  type(kind,146,y-4,40,7,chalk,song,false);
  rect(404,y-2,612,1,0xdfaf73,.625);star(397,y-1,7,gild);
  rect(20,y+45,1040,420,0x272522);
 }
 endplate(@"素胎");
 start(1080,1920);CGContextSaveGState(c);glyphShadow(2,9,.91);type(@"三维材质  ·  金线开妆",521,1586,41,6,cream);CGContextRestoreGState(c);endplate(@"上色");
 CGColorSpaceRelease(rgb);
}return 0;}

