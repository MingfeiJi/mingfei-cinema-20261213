// 颜色和字幕在同一次读取原始渲染后分别送出。不会重压上一版成片。
// stdin / stdout 都是未预乘的 RGBA8，所有的 frame 都指 24 fps 的画格。
#import <AppKit/AppKit.h>
#import <Metal/Metal.h>
#include <cstdio>
#include <cmath>
#include <fstream>
#include <vector>
#include <algorithm>
#include <cstring>
using namespace std;
struct Params {
 int frame,w,h,mode; // mode & 1 = 竖构图，& 2 = 标题关闭，& 4 = 竖屏短片
 float seconds,cue,gain,director;
 int row; float offset,head,tail;
};
using Surface=id<MTLTexture>;
using Pipe=id<MTLComputePipelineState>;
id<MTLDevice> device;
int W,H;
struct Cue {float from,until; int row;};
vector<Cue> verses;
void test(id obj,NSError *err=nil){
 if(!obj){NSLog(@"渲染中断 %@",err);exit(4);}
}
int env(const char *s,int d=0){char *v=getenv(s);return v?atoi(v):d;}
Surface newtex(int w,int h,MTLPixelFormat fmt,bool pyramid=false){
 auto item=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:w height:h mipmapped:pyramid];
 item.storageMode=MTLStorageModeShared;
 item.usage=MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite;
 return [device newTextureWithDescriptor:item];
}
Surface title(){
 NSURL *url=[NSURL fileURLWithPath:@"../设定/08-片名字标.png"];
 auto source=CGImageSourceCreateWithURL((__bridge CFURLRef)url,nullptr);if(!source)exit(5);
 auto bitmap=CGImageSourceCreateImageAtIndex(source,0,nullptr);
 int w=(int)CGImageGetWidth(bitmap),h=(int)CGImageGetHeight(bitmap);
 vector<uint8_t> mask(w*h);
 auto ctx=CGBitmapContextCreate(mask.data(),w,h,8,w,nullptr,kCGImageAlphaOnly);
 CGContextDrawImage(ctx,CGRectMake(0,0,w,h),bitmap);
 auto tx=newtex(w,h,MTLPixelFormatR8Unorm,true);
 [tx replaceRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0 withBytes:mask.data() bytesPerRow:w];
 CGContextRelease(ctx);CGImageRelease(bitmap);CFRelease(source);return tx;
}
Surface typography(){
 const int w=1024,h=4096;
 vector<uint8_t> alpha(w*h,0);
 auto space=CGColorSpaceCreateDeviceGray();
 auto c=CGBitmapContextCreate(alpha.data(),w,h,8,w,space,kCGImageAlphaNone);
 NSError *error=nil;
 NSString *sheet=(env("LAYOUT")&8)?@"歌词预告.tsv":@"歌词时间.tsv";
 NSString *lyrics=[NSString stringWithContentsOfFile:sheet encoding:NSUTF8StringEncoding error:&error];test(lyrics,error);
 int k=0;
 for(NSString *item in [lyrics componentsSeparatedByString:@"\n"]){
  NSArray<NSString*> *cols=[item componentsSeparatedByString:@"\t"];
  if(cols.count<3)continue;
  float size=(W>H?47.:62.);
  auto face=CTFontCreateWithName(CFSTR("STSongti-SC-Bold"),size,nullptr);
  auto style=@{NSFontAttributeName:(__bridge id)face, NSKernAttributeName:@(size*.132),NSForegroundColorAttributeName:[NSColor whiteColor]};
  auto phrase=[[NSAttributedString alloc]initWithString:cols[2] attributes:style];
  auto line=CTLineCreateWithAttributedString((__bridge CFAttributedStringRef)phrase);
  CGContextSetTextPosition(c,0,0);
  auto rect=CTLineGetImageBounds(line,c);
  CGContextSetTextPosition(c,.5*(w-rect.size.width)-rect.origin.x,h-128*k-64-.5*rect.size.height-rect.origin.y);
  CTLineDraw(line,c);
  verses.push_back({cols[0].floatValue,cols[1].floatValue,k++});
  if(k>31)exit(6);
  CFRelease(line);CFRelease(face);
 }
 auto tx=newtex(w,h,MTLPixelFormatR8Unorm);
 [tx replaceRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0 withBytes:alpha.data() bytesPerRow:w];
 CGContextRelease(c);CGColorSpaceRelease(space);return tx;
}
float ease(float w){w=clamp(w,0.f,1.f);return w*w*(3.f-2.f*w);}
int main(int argc,const char **argv){@autoreleasepool {
  device=MTLCreateSystemDefaultDevice();test(device);
  NSError *error=nil;
  int mode=env("LAYOUT");
  W=(mode&1)?1080:1920;H=(mode&1)?1920:1080;
  auto shader=[NSString stringWithContentsOfFile:@"lacquer.metal" encoding:NSUTF8StringEncoding error:&error];test(shader,error);
  auto lib=[device newLibraryWithSource:shader options:nil error:&error];test(lib,error);
  auto p1=[device newComputePipelineStateWithFunction:[lib newFunctionWithName:@"flare"] error:&error];test(p1,error);
  auto p2=[device newComputePipelineStateWithFunction:[lib newFunctionWithName:@"lacquer"] error:&error];test(p2,error);
  auto queue=[device newCommandQueue];
  auto src=newtex(W,H,MTLPixelFormatRGBA8Unorm,true);
  auto radiance=newtex(W/2,H/2,MTLPixelFormatRGBA16Float,true);
  auto print=newtex(W,H,MTLPixelFormatRGBA8Unorm);
  auto musical=newtex(W,H,MTLPixelFormatRGBA8Unorm);
  auto emblem=title(),text=typography();
  auto warmup=[queue commandBuffer];auto wm=[warmup blitCommandEncoder];[wm generateMipmapsForTexture:emblem];[wm endEncoding];[warmup commit];[warmup waitUntilCompleted];
  int total=0,first=env("START"),last=env("END",2160);
  vector<int> timed;
  if(getenv("SHORT_TABLE")){
   ifstream f(getenv("SHORT_TABLE"));int v;while(f>>v)timed.push_back(v);
   if(timed.empty())return 12;
  }
  bool nolyric=env("CLEAN");int aux=env("DRYFD");
  FILE *dry=(aux>0?fdopen(aux,"wb"):nullptr);
  if(aux>0&&!dry)return 7;
  vector<uint8_t> bytes(4*W*H);
  vector<int> override;
  if(getenv("FRAMES_TABLE")){
   ifstream f(getenv("FRAMES_TABLE"));int v;while(f>>v)override.push_back(v);
   if(override.empty())return 9;
  }
  while(fread(bytes.data(),1,bytes.size(),stdin)==bytes.size()){@autoreleasepool{
    int frame=argc>total+1?atoi(argv[total+1]):(!override.empty()?override.at(total):total+first);
    float time=(float(frame)+.5f)/24.f;
    Params t{frame,W,H,mode,time,0.f,float(env("INTENSITY",100))*.01f,float(env("STILLS")),0,0.f,float(env("BEGIN",0)),float(last)};
    if(mode&8){
     float x=timed.empty()?float(total):float(timed.at(total));t.head=x;
     time=(x+.5f+(x<156?1189.f:1464.f))/24.f;
    }
    for(auto &slot:verses){
     if((mode&8)&&slot.row!=10&&slot.row!=15&&slot.row!=16)continue;
     if(time<slot.from||time>slot.until)continue;
     float a=ease((time-slot.from)/.182f),b=ease((slot.until-time)/.165f);
     t.row=slot.row;t.cue=a*b;t.offset=4.f*(1.-a);break;
    }
    [src replaceRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0 withBytes:bytes.data() bytesPerRow:W*4];
    auto cmd=[queue commandBuffer];
    auto pre=[cmd blitCommandEncoder];[pre generateMipmapsForTexture:src];[pre endEncoding];
    auto glow=[cmd computeCommandEncoder];[glow setComputePipelineState:p1];[glow setTexture:src atIndex:0];[glow setTexture:radiance atIndex:1];
    [glow dispatchThreads:MTLSizeMake(W/2,H/2,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];[glow endEncoding];
    auto gen=[cmd blitCommandEncoder];[gen generateMipmapsForTexture:radiance];[gen endEncoding];
    auto k=[cmd computeCommandEncoder];[k setComputePipelineState:p2];
    [k setBytes:&t length:sizeof(t) atIndex:0];[k setTexture:src atIndex:0];[k setTexture:radiance atIndex:1];[k setTexture:emblem atIndex:2];[k setTexture:text atIndex:3];[k setTexture:print atIndex:4];[k setTexture:musical atIndex:5];
    [k dispatchThreads:MTLSizeMake(W,H,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];[k endEncoding];
    [cmd commit];[cmd waitUntilCompleted];
    if(cmd.status==MTLCommandBufferStatusError){NSLog(@"%@",cmd.error);return 8;}
    auto write=[&](Surface s,FILE *file){
     [s getBytes:bytes.data() bytesPerRow:W*4 fromRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0];
     if(fwrite(bytes.data(),1,bytes.size(),file)!=bytes.size())exit(7);
    };
    write(nolyric?print:musical,stdout);if(dry)write(print,dry);
    total++;
    if(total%120==0)fprintf(stderr,"已处理 %d 帧\n",total);
  }}
  if(dry)fclose(dry);fprintf(stderr,"合成 %d 帧\n",total);
  if((!override.empty()&&total!=override.size())||!total)return 11;
  return 0;
}}

