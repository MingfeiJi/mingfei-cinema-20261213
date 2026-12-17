#import <Metal/Metal.h>
#import <AppKit/AppKit.h>
#import <CoreText/CoreText.h>
#include <cstdio>
#include <cstdint>
#include <vector>
#include <string>
#include <cmath>
using namespace std;
using Texture = id<MTLTexture>;
id<MTLDevice> gpu;
struct Param {int f,w,h,n;};
void must(bool ok,NSError *err=nil){ if(!ok){NSLog(@"不能进行合成 %@",err);exit(2);} }
Texture texture(int x,int y, MTLPixelFormat f,bool mips){
 auto ds=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:f width:x height:y mipmapped:mips];
 ds.storageMode=MTLStorageModeShared;
 ds.usage=MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite|MTLTextureUsageRenderTarget;
 auto out=[gpu newTextureWithDescriptor:ds];must(out!=nil);return out;
}
Texture typepage(){
 // 所有字由系统字体在 双倍竖屏版心中独立排版，页内单位是实际画面像素。
 int w=2160,h=3840;
 vector<uint8_t> bits(w*h,0);
 auto cs=CGColorSpaceCreateDeviceGray();
 auto ctx=CGBitmapContextCreate(bits.data(),w,h,8,w,cs,kCGImageAlphaNone);
 CGContextSetShouldAntialias(ctx,true);
 auto row=[&](NSString* text, NSString* name,float size,float tracking,float baseline,float center){
  CTFontRef font=CTFontCreateWithName((__bridge CFStringRef)name,size,nullptr);
  auto attr=[[NSAttributedString alloc] initWithString:text attributes:@{NSFontAttributeName:(__bridge id)font,NSKernAttributeName:@(tracking),NSForegroundColorAttributeName:[NSColor whiteColor]}];
  auto l=CTLineCreateWithAttributedString((__bridge CFAttributedStringRef)attr);
  double wide=CTLineGetTypographicBounds(l,nullptr,nullptr,nullptr)-tracking;
  CGContextSetTextPosition(ctx,center-.5*wide,h-baseline);
  CTLineDraw(l,ctx);CFRelease(l);CFRelease(font);
 };
 row(@"一声千里",@"Songti SC Bold",330,51,1878,1040);
 row(@"花过虹桥　·　听见错音　·　日蚀线",@"Songti SC",74,12,2137,1040);
 row(@"听见错音　可达鸭 × 鸣飞",@"PingFangSC-Medium",61,5,2490,1040);
 row(@"Salamander Grand Piano v3   ·   Alexander Holm",@"AvenirNext-Medium",58,1.1,2620,1040);
 row(@"CC BY 3.0   ·   edited & mixed",@"AvenirNext-Medium",54,1.15,2708,1040);
 CGContextRelease(ctx);CGColorSpaceRelease(cs);
 Texture t=texture(w,h,MTLPixelFormatR8Unorm,true);
 [t replaceRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0 withBytes:bits.data() bytesPerRow:w];
 return t;
}
int main(int argc,char**argv){@autoreleasepool{
 if(argc<3)return 1;
 int W=atoi(argv[1]),H=16*W/9;
 vector<int> frames;
 if(argc==3)for(int i=0;i<936;++i)frames.push_back(i);
 else for(int i=3;i<argc;i++)frames.push_back(atoi(argv[i]));
 gpu=MTLCreateSystemDefaultDevice();must(gpu!=nil);
 NSString *name=[NSString stringWithUTF8String:argv[2]];NSError *err=nil;
 auto source=[NSString stringWithContentsOfFile:name encoding:NSUTF8StringEncoding error:&err];must(source!=nil,err);
 auto lib=[gpu newLibraryWithSource:source options:nil error:&err];must(lib!=nil,err);
 auto fmt=MTLPixelFormatRGBA16Float;
 auto setup=[MTLRenderPipelineDescriptor new];setup.vertexFunction=[lib newFunctionWithName:@"birth"];setup.fragmentFunction=[lib newFunctionWithName:@"beam"];
 auto blend=setup.colorAttachments[0];blend.pixelFormat=fmt;blend.blendingEnabled=YES;
 blend.sourceRGBBlendFactor=MTLBlendFactorOne;blend.destinationRGBBlendFactor=MTLBlendFactorOne;
 auto stars=[gpu newRenderPipelineStateWithDescriptor:setup error:&err];must(stars!=nil,err);
 auto film=[gpu newComputePipelineStateWithFunction:[lib newFunctionWithName:@"project"] error:&err];must(film!=nil,err);
 auto queue=[gpu newCommandQueue];must(queue!=nil);
 Texture type=typepage(),src=texture(W,H,MTLPixelFormatRGBA8Unorm,true),light=texture(W,H,fmt,true),out=texture(W,H,MTLPixelFormatRGBA8Unorm,false);
 vector<unsigned char> buffer(W*H*4,0);
 int counter=0;
 for(int f:frames){@autoreleasepool{
   bool covered=(f>=356&&f<420)||f>=847;
   bool ink=f>=326&&f<440;
   int count=ink?219000:f>=847?154000:0;
   if(!covered){
    size_t n=fread(buffer.data(),1,buffer.size(),stdin);
    if(n!=buffer.size()){fprintf(stderr,"输入在 %d 帧中断，长度 %zu\n",f,n);return 7;}
    [src replaceRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0 withBytes:buffer.data() bytesPerRow:W*4];
   }
   Param u{f,W,H,count};
   auto cmd=[queue commandBuffer];
   if(count){
    auto pass=[MTLRenderPassDescriptor renderPassDescriptor];
    auto a=pass.colorAttachments[0];a.texture=light;a.loadAction=MTLLoadActionClear;a.storeAction=MTLStoreActionStore;
    a.clearColor=MTLClearColorMake(0,0,0,0);
    auto en=[cmd renderCommandEncoderWithDescriptor:pass];[en setRenderPipelineState:stars];
    [en setVertexBytes:&u length:sizeof(u) atIndex:0];
    [en drawPrimitives:MTLPrimitiveTypePoint vertexStart:0 vertexCount:count];
    [en endEncoding];
   }
   auto bl=[cmd blitCommandEncoder];
   if(!covered)[bl generateMipmapsForTexture:src];if(count)[bl generateMipmapsForTexture:light];
   if(!counter)[bl generateMipmapsForTexture:type];[bl endEncoding];
   auto k=[cmd computeCommandEncoder];[k setComputePipelineState:film];[k setBytes:&u length:sizeof(u) atIndex:0];
   [k setTexture:src atIndex:0];[k setTexture:light atIndex:1];[k setTexture:type atIndex:2];[k setTexture:out atIndex:3];
   [k dispatchThreads:MTLSizeMake(W,H,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];
   [k endEncoding];[cmd commit];[cmd waitUntilCompleted];must(cmd.status==MTLCommandBufferStatusCompleted,cmd.error);
   [out getBytes:buffer.data() bytesPerRow:W*4 fromRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0];
   if(fwrite(buffer.data(),1,buffer.size(),stdout)!=buffer.size())return 5;
   ++counter;if(counter%120==0)fprintf(stderr,"%d / %zu\n",counter,frames.size());
 }}
 fprintf(stderr,"完成 %d 帧\n",counter);return 0;
}}
