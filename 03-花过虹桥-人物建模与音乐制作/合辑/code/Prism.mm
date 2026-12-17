#import <AppKit/AppKit.h>
#import <Metal/Metal.h>
#include <vector>
#include <cstdio>
using namespace std;
constexpr int W=1920,H=1080;
struct Params{float t;int frame;};
id<MTLDevice> gpu;
using Tex=id<MTLTexture>;
Tex surface(int w,int h,MTLPixelFormat f,bool mips=false){
 auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:f width:w height:h mipmapped:mips];
 d.storageMode=MTLStorageModeShared;d.usage=MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite|MTLTextureUsageRenderTarget;
 return [gpu newTextureWithDescriptor:d];
}
void check(id obj,NSError *e){if(!obj){NSLog(@"%@",e);exit(1);}}
Tex labels(){
 // Monochrome type atlas. Positions are expressed in display pixels.
 const int w=1536,h=1200;
 vector<uint8_t> bits(w*h,0);auto cs=CGColorSpaceCreateDeviceGray();
 CGContextRef c=CGBitmapContextCreate(bits.data(),w,h,8,w,cs,kCGImageAlphaNone);
 auto line=[&](NSString *s,NSString *font,float size,float kern,float x,float y,bool center){
   CTFontRef face=CTFontCreateWithName((__bridge CFStringRef)font,size,nullptr);
   auto attr=[[NSAttributedString alloc]initWithString:s attributes:@{NSFontAttributeName:(__bridge id)face,NSKernAttributeName:@(kern),NSForegroundColorAttributeName:[NSColor whiteColor]}];
   auto l=CTLineCreateWithAttributedString((__bridge CFAttributedStringRef)attr);
   double n=CTLineGetTypographicBounds(l,nullptr,nullptr,nullptr);
   CGContextSetTextPosition(c,x-(center?(n-kern)/2:0),h-y);CTLineDraw(l,c);CFRelease(l);CFRelease(face);
 };
 NSString *song=@"Songti SC Bold",*sans=@"AvenirNext-Medium",*hc=@"PingFangSC-Medium";
 line(@"汴河一日  ·  实时漫游",hc,27,4,10,53,false);
 line(@"Blender  ·  人物特写",hc,29,4,11,1010,false);
 line(@"走进《清明上河图》",song,78,5,4,164,false);
 line(@"这一句，哪个音弹错了？",song,60,4,768,359,true);
 line(@"日 蚀 线",song,80,10,6,561,false);
 line(@"纯代码宇宙短片",hc,28,6,10,629,false);
 line(@"从汴河到星海",song,83,13,768,814,true);
 line(@"GPT-6.3 ASTRA",sans,28,7,768,894,true);
 line(@"Piano samples  ·  Salamander Grand Piano v3  /  Alexander Holm  ·  CC BY 3.0  ·  edited & mixed",sans,22,1,768,1144,true);
 auto tx=surface(w,h,MTLPixelFormatR8Unorm);[tx replaceRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0 withBytes:bits.data() bytesPerRow:w];
 CGContextRelease(c);CGColorSpaceRelease(cs);return tx;
}
int main(int argc,char **argv){@autoreleasepool{
 gpu=MTLCreateSystemDefaultDevice();
 NSError *e=nil;
 auto txt=[NSString stringWithContentsOfFile:@"code/Prism.metal" encoding:NSUTF8StringEncoding error:&e];check(txt,e);
 auto lib=[gpu newLibraryWithSource:txt options:nil error:&e];check(lib,e);
 auto desc=[MTLRenderPipelineDescriptor new];desc.vertexFunction=[lib newFunctionWithName:@"ribbon"];desc.fragmentFunction=[lib newFunctionWithName:@"spark"];
 auto a=desc.colorAttachments[0];a.pixelFormat=MTLPixelFormatRGBA16Float;a.blendingEnabled=YES;a.sourceRGBBlendFactor=MTLBlendFactorOne;a.destinationRGBBlendFactor=MTLBlendFactorOne;
 auto scatter=[gpu newRenderPipelineStateWithDescriptor:desc error:&e];check(scatter,e);
 auto proc=[gpu newComputePipelineStateWithFunction:[lib newFunctionWithName:@"grade"] error:&e];check(proc,e);
 auto q=[gpu newCommandQueue];Tex art=labels(),src=surface(W,H,MTLPixelFormatRGBA8Unorm,true),fx=surface(W,H,MTLPixelFormatRGBA16Float,true),out=surface(W,H,MTLPixelFormatRGBA8Unorm);
 vector<unsigned char> bytes(W*H*4);
 int j=0;
 while(fread(bytes.data(),1,bytes.size(),stdin)==bytes.size()){@autoreleasepool{
   int i=argc>j+1?atoi(argv[j+1]):j;j++;
   Params u={float(i)/30.f,i};[src replaceRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0 withBytes:bytes.data() bytesPerRow:W*4];
   auto cmd=[q commandBuffer]; auto pass=[MTLRenderPassDescriptor renderPassDescriptor];auto t=pass.colorAttachments[0];
   t.texture=fx;t.loadAction=MTLLoadActionClear;t.storeAction=MTLStoreActionStore;t.clearColor=MTLClearColorMake(0,0,0,0);
   auto en=[cmd renderCommandEncoderWithDescriptor:pass];bool play=u.t>=28.05&&u.t<32.7;
   if(play){
    [en setRenderPipelineState:scatter];[en setVertexBytes:&u length:sizeof(u) atIndex:0];
    [en drawPrimitives:MTLPrimitiveTypePoint vertexStart:0 vertexCount:300000];
   }
   [en endEncoding];
   auto bl=[cmd blitCommandEncoder];[bl generateMipmapsForTexture:src];if(play)[bl generateMipmapsForTexture:fx];[bl endEncoding];
   auto k=[cmd computeCommandEncoder];[k setComputePipelineState:proc];
   [k setBytes:&u length:sizeof(u) atIndex:0];[k setTexture:src atIndex:0];[k setTexture:fx atIndex:1];[k setTexture:art atIndex:2];[k setTexture:out atIndex:3];
   [k dispatchThreads:MTLSizeMake(W,H,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];[k endEncoding];[cmd commit];[cmd waitUntilCompleted];
   if(cmd.status==MTLCommandBufferStatusError)return 4;
   [out getBytes:bytes.data() bytesPerRow:W*4 fromRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0];
   if(fwrite(bytes.data(),1,bytes.size(),stdout)!=bytes.size())return 3;
   if(!(j%150))fprintf(stderr,"%d frames\n",j);
 }}
 fprintf(stderr,"Finished %d frames\n",j);return 0;
}}
