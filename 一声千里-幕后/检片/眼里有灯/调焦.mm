// 专用于同一台摄影机拍摄的两个 Blender 版本。只做镜内取景，时间与视野一一对应。
#import <CoreGraphics/CoreGraphics.h>
#import <ImageIO/ImageIO.h>
#import <Foundation/Foundation.h>
#include <vector>
#include <fstream>
#include <string>
#include <iostream>
#include <cassert>
#include <cstdio>
using namespace std;
const int W=1080,H=1920;
int main(int argc,char**argv){@autoreleasepool{
 assert(argc>1);
 ifstream rows(argv[1]);
 int f;double x,y,w,h;
 string one,two;
 CGColorSpaceRef rgb=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
 vector<uint8_t> pixels(W*H*4);
 CGContextRef ctx=CGBitmapContextCreate(pixels.data(),W,H,8,4*W,rgb,kCGImageAlphaPremultipliedLast|kCGBitmapByteOrder32Big);
 assert(ctx);CGContextSetInterpolationQuality(ctx,kCGInterpolationHigh);
 auto source=[&](string s,CGRect viewport) {
  auto url=[NSURL fileURLWithPath:[NSString stringWithUTF8String:s.c_str()]];
  auto src=CGImageSourceCreateWithURL((__bridge CFURLRef)url,nullptr);
  if(!src){fprintf(stderr,"缺少 %s\n",s.c_str());exit(7);}
  CGImageRef raw=CGImageSourceCreateImageAtIndex(src,0,nullptr);
  assert(raw);
  double iw=double(CGImageGetWidth(raw)),ih=double(CGImageGetHeight(raw));
  assert(iw>=x+w-.025 && ih>=y+h-.025&&x>=0&&y>=0);
  double sx=viewport.size.width/w,sy=viewport.size.height/h;
  assert(abs(sx-sy)<.0001);
  CGContextSaveGState(ctx);
  CGContextClipToRect(ctx,viewport);
  CGContextDrawImage(ctx,CGRectMake(viewport.origin.x-x*sx,viewport.origin.y-(ih-y-h)*sy,iw*sx,ih*sy),raw);
  CGContextRestoreGState(ctx);
  CGImageRelease(raw);CFRelease(src);
 };
 int count=0;string prior;
 while(rows>>f>>one>>two>>x>>y>>w>>h){@autoreleasepool{
  if(one!=prior){
   if(two=="-")source(one,CGRectMake(0,0,W,H));
   else{source(one,CGRectMake(0,H/2,W,H/2));source(two,CGRectMake(0,0,W,H/2));}
   CGContextFlush(ctx);
   prior=one;
  }
  if(fwrite(pixels.data(),1,pixels.size(),stdout)!=pixels.size())return 6;
  if((count++%48)==0)fprintf(stderr,"合成取景：第 %d 格\n",f);
 }}
 CGContextRelease(ctx);CGColorSpaceRelease(rgb);
 return count?0:11;
}}
