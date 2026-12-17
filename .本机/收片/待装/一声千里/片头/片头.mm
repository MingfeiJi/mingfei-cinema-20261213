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
Texture typepage(bool tall){
 // 所有字由系统字体在 4K 版心中独立排版，页内单位是实际画面像素。
 int w=tall?2160:3840,h=tall?3840:2160;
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
 if(tall){
  row(@"一声千里",@"Songti SC Bold",344,72,2786,1080);
  row(@"花过虹桥　 · 　听见错音　 · 　日蚀线",@"Songti SC",73,7.1,3022,1080);
 }else{
  row(@"一声千里",@"Songti SC Bold",291,61,1641,2658);
  row(@"花过虹桥　 · 　听见错音　 · 　日蚀线",@"Songti SC",58,9.3,1828,2658);
 }
 CGContextRelease(ctx);CGColorSpaceRelease(cs);
 Texture t=texture(w,h,MTLPixelFormatR8Unorm,true);
 [t replaceRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0 withBytes:bits.data() bytesPerRow:w];
 return t;
}
int main(int argc,char**argv){@autoreleasepool{
 if(argc<5)return 1;
 int W=atoi(argv[1]),H=atoi(argv[2]),actor=atoi(argv[3]);
 vector<int> frames;
 if(argc==5)for(int i=0;i<72;++i)frames.push_back(i);
 else for(int i=5;i<argc;i++)frames.push_back(atoi(argv[i]));
 gpu=MTLCreateSystemDefaultDevice();must(gpu!=nil);
 NSString *name=[NSString stringWithUTF8String:argv[4]];NSError *err=nil;
 auto source=[NSString stringWithContentsOfFile:name encoding:NSUTF8StringEncoding error:&err];must(source!=nil,err);
 auto lib=[gpu newLibraryWithSource:source options:nil error:&err];must(lib!=nil,err);
 auto fmt=MTLPixelFormatRGBA16Float;
 auto setup=[MTLRenderPipelineDescriptor new];setup.vertexFunction=[lib newFunctionWithName:@"birth"];setup.fragmentFunction=[lib newFunctionWithName:@"beam"];
 auto blend=setup.colorAttachments[0];blend.pixelFormat=fmt;blend.blendingEnabled=YES;
 blend.sourceRGBBlendFactor=MTLBlendFactorOne;blend.destinationRGBBlendFactor=MTLBlendFactorOne;
 auto stars=[gpu newRenderPipelineStateWithDescriptor:setup error:&err];must(stars!=nil,err);
 auto film=[gpu newComputePipelineStateWithFunction:[lib newFunctionWithName:@"project"] error:&err];must(film!=nil,err);
 auto queue=[gpu newCommandQueue];must(queue!=nil);
 Texture type=typepage(H>W),src=texture(1920,1080,MTLPixelFormatRGBA8Unorm,true),girl=texture(actor,actor,MTLPixelFormatRGBA8Unorm,true),light=texture(W,H,fmt,true),out=texture(W,H,MTLPixelFormatRGBA8Unorm,false);
 vector<unsigned char> buffer(W*H*4,0);
 vector<unsigned char> face(actor*actor*4,0),orbit(1920*1080*4,0);
 int counter=0;
 for(int f:frames){@autoreleasepool{
   int count=168000;
   if(fread(face.data(),1,face.size(),stdin)!=face.size())return 7;
   [girl replaceRegion:MTLRegionMake2D(0,0,actor,actor) mipmapLevel:0 withBytes:face.data() bytesPerRow:actor*4];
   if(fread(orbit.data(),1,orbit.size(),stdin)!=orbit.size())return 8;
   [src replaceRegion:MTLRegionMake2D(0,0,1920,1080) mipmapLevel:0 withBytes:orbit.data() bytesPerRow:1920*4];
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
   [bl generateMipmapsForTexture:src];[bl generateMipmapsForTexture:girl];if(count)[bl generateMipmapsForTexture:light];
   if(!counter)[bl generateMipmapsForTexture:type];[bl endEncoding];
   auto k=[cmd computeCommandEncoder];[k setComputePipelineState:film];[k setBytes:&u length:sizeof(u) atIndex:0];
   [k setTexture:src atIndex:0];[k setTexture:light atIndex:1];[k setTexture:type atIndex:2];[k setTexture:out atIndex:3];[k setTexture:girl atIndex:4];
   [k dispatchThreads:MTLSizeMake(W,H,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];
   [k endEncoding];[cmd commit];[cmd waitUntilCompleted];must(cmd.status==MTLCommandBufferStatusCompleted,cmd.error);
   [out getBytes:buffer.data() bytesPerRow:W*4 fromRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0];
   if(fwrite(buffer.data(),1,buffer.size(),stdout)!=buffer.size())return 5;
   ++counter;if(counter%120==0)fprintf(stderr,"%d / %zu\n",counter,frames.size());
 }}
 fprintf(stderr,"完成 %d 帧\n",counter);return 0;
}}
