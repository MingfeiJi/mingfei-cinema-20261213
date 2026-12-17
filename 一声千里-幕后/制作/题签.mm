// 《花雨》《仰望》动态竖版的题签。CoreText 排字，Metal 逐帧从三维镜头合成。
#import <Metal/Metal.h>
#import <AppKit/AppKit.h>
#import <CoreText/CoreText.h>
#include <cstdio>
#include <vector>
#include <cstdint>
#include <cstdlib>
using namespace std;
id<MTLDevice> gpu;
using Texture=id<MTLTexture>;
struct Frame {uint32_t index,story,width,height;};
static unsigned W=1080,H=1920;
void stop(bool condition,NSError *err=nil){if(!condition){NSLog(@"%@",err.localizedDescription?:@"题签合成失败");exit(21);}}
Texture tex(int w,int h,MTLPixelFormat fmt,bool mips){
 auto ds=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:w height:h mipmapped:mips];
 ds.storageMode=MTLStorageModeShared;ds.usage=MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite;
 auto x=[gpu newTextureWithDescriptor:ds];stop(x!=nil);return x;
}
Texture letters(bool story,bool small){
 int w=W*2,h=H*2;
 vector<uint8_t> cover(w*h,0);
 auto cs=CGColorSpaceCreateDeviceGray();
 auto ctx=CGBitmapContextCreate(cover.data(),w,h,8,w,cs,kCGImageAlphaNone);
 CGContextSetShouldAntialias(ctx,true);
 NSString *title=small?(story?@"花过虹桥　 · 　人物篇":@"汴河　 · 　琴谱　 · 　星海"):(story?@"这一枝不卖":@"第三声从哪儿来");
 if(getenv(small?"BYS":"TITLE"))title=[NSString stringWithUTF8String:getenv(small?"BYS":"TITLE")];
 NSString *fontname=small?@"Songti SC":@"Songti SC Bold";
 float size=small?(story?81.:79.):(story?313.:238.);
 float kern=small?(story?24.:20.):(story?25.:16.);
 CTFontRef font=CTFontCreateWithName((__bridge CFStringRef)fontname,size,nullptr);
 auto attr=[[NSAttributedString alloc] initWithString:title attributes:@{NSFontAttributeName:(__bridge id)font,NSKernAttributeName:@(kern),NSForegroundColorAttributeName:NSColor.whiteColor}];
 auto l=CTLineCreateWithAttributedString((__bridge CFAttributedStringRef)attr);
 auto box=CTLineGetBoundsWithOptions(l,kCTLineBoundsUseGlyphPathBounds);
 float scale=min(1.f,(float)((small?1516.:1792.)/box.size.width));
 float cx=1074.,cy=small?(story?2972.:2914.):(story?2648.:2590.);
 CGContextTranslateCTM(ctx,cx,h-cy);CGContextScaleCTM(ctx,scale,scale);
 CGContextSetTextPosition(ctx,-box.origin.x-.5*box.size.width,-box.origin.y-.5*box.size.height);
 CTLineDraw(l,ctx);
 CGContextRelease(ctx);CGColorSpaceRelease(cs);CFRelease(l);CFRelease(font);
 auto texture=tex(w,h,MTLPixelFormatR8Unorm,true);
 [texture replaceRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0 withBytes:cover.data() bytesPerRow:w];
 return texture;
}
int main(int argc,char**argv){@autoreleasepool{
 if(argc<3)return 2;
 bool portrait=atoi(argv[2])==1;bool wide=atoi(argv[2])==2;
 if(wide){W=3840;H=2160;}
 vector<int> frames;if(argc>3){for(int i=3;i<argc;++i)frames.push_back(atoi(argv[i]));}else for(int f=0;f<72;++f)frames.push_back(f);
 gpu=MTLCreateSystemDefaultDevice();stop(gpu!=nil);NSError *err=nil;
 auto src=[NSString stringWithContentsOfFile:[NSString stringWithUTF8String:argv[1]] encoding:NSUTF8StringEncoding error:&err];stop(src!=nil,err);
 auto lib=[gpu newLibraryWithSource:src options:nil error:&err];stop(lib!=nil,err);
 auto fn=[gpu newComputePipelineStateWithFunction:[lib newFunctionWithName:@"lettering"] error:&err];stop(fn!=nil,err);
 auto queue=[gpu newCommandQueue];stop(queue!=nil);
 Texture plate=tex(W,H,MTLPixelFormatRGBA8Unorm,true),big=wide?tex(4,4,MTLPixelFormatR8Unorm,true):letters(portrait,false),tiny=wide?tex(4,4,MTLPixelFormatR8Unorm,true):letters(portrait,true),out=tex(W,H,MTLPixelFormatRGBA8Unorm,false);
 vector<uint8_t> data(W*H*4,0);
 bool first=true;
 for(uint32_t f:frames){@autoreleasepool{
  if(fread(data.data(),1,data.size(),stdin)!=data.size())return 7;
  [plate replaceRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0 withBytes:data.data() bytesPerRow:W*4];
  auto cmd=[queue commandBuffer];auto b=[cmd blitCommandEncoder];
  [b generateMipmapsForTexture:plate];
  if(first&&!wide){[b generateMipmapsForTexture:big];[b generateMipmapsForTexture:tiny];first=false;}
  [b endEncoding];
  Frame fr{f,(uint32_t)portrait,W,H};
  auto k=[cmd computeCommandEncoder];[k setComputePipelineState:fn];[k setBytes:&fr length:sizeof(fr) atIndex:0];
  [k setTexture:plate atIndex:0];[k setTexture:big atIndex:1];[k setTexture:tiny atIndex:2];[k setTexture:out atIndex:3];
  [k dispatchThreads:MTLSizeMake(W,H,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];[k endEncoding];
  [cmd commit];[cmd waitUntilCompleted];stop(cmd.status==MTLCommandBufferStatusCompleted,cmd.error);
  [out getBytes:data.data() bytesPerRow:W*4 fromRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0];
  if(fwrite(data.data(),1,data.size(),stdout)!=data.size())return 9;
 }}
 fprintf(stderr,"题签完成 %zu 帧\n",frames.size());return 0;
}}
