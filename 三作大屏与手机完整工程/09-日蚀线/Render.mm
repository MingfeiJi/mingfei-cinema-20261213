#import <Metal/Metal.h>
#import <Foundation/Foundation.h>
#include "Film.hpp"
#include "Probe.hpp"
#include "Ice.hpp"
#include <chrono>
using namespace std::chrono;
using Texture=id<MTLTexture>;
using Pipeline=id<MTLRenderPipelineState>;
using Compute=id<MTLComputePipelineState>;
using Buffer=id<MTLBuffer>;
using Command=id<MTLCommandBuffer>;
using Encoder=id<MTLRenderCommandEncoder>;
id<MTLDevice> gpu;
id<MTLLibrary> lib;
id<MTLCommandQueue> queue;
NSError *err;
void check(id obj) {
    if(!obj){NSLog(@"GPU error: %@",err);exit(2);}
}
Texture allocTex(int w,int h,MTLPixelFormat fmt,BOOL mip=NO,BOOL shared=NO) {
    auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:w height:h mipmapped:mip];
    d.storageMode=shared?MTLStorageModeShared:MTLStorageModePrivate;
    d.usage=MTLTextureUsageShaderRead|MTLTextureUsageRenderTarget;
    if(fmt!=MTLPixelFormatDepth32Float)d.usage|=MTLTextureUsageShaderWrite;
    Texture tex=[gpu newTextureWithDescriptor:d];check(tex);return tex;
}
Compute kernel(NSString *name) {
    auto fn=[lib newFunctionWithName:name];check(fn);
    NSError *local=nil;auto k=[gpu newComputePipelineStateWithFunction:fn error:&local];err=local;check(k);return k;
}
void run(Command cmd, Compute pipeline, Params &u,NSArray<id<MTLTexture>>*inputs,int w=0,int h=0) {
    auto en=[cmd computeCommandEncoder];
    [en setComputePipelineState:pipeline];[en setBytes:&u length:sizeof(u) atIndex:0];
    for(int j=0;j<inputs.count;j++) [en setTexture:inputs[j] atIndex:j];
    [en dispatchThreads:MTLSizeMake(w?w:u.width,h?h:u.height,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];[en endEncoding];
}
Pipeline pipe(NSString*vert,NSString*frag,bool depth=true,bool blend=false){
    auto des=[MTLRenderPipelineDescriptor new];des.vertexFunction=[lib newFunctionWithName:vert];check(des.vertexFunction);
    if(frag){
        des.fragmentFunction=[lib newFunctionWithName:frag];check(des.fragmentFunction);
        des.colorAttachments[0].pixelFormat=MTLPixelFormatRGBA16Float;
        if(blend) {
            auto b=des.colorAttachments[0];
            b.blendingEnabled=YES;b.sourceRGBBlendFactor=MTLBlendFactorOne;b.destinationRGBBlendFactor=MTLBlendFactorOne;
            b.sourceAlphaBlendFactor=MTLBlendFactorZero;b.destinationAlphaBlendFactor=MTLBlendFactorOne;
        }
    }
    if(depth)des.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;
    NSError *local=nil;auto p=[gpu newRenderPipelineStateWithDescriptor:des error:&local];err=local;check(p);return p;
}
Encoder pass(Command cmd,Params &u,Texture color,Texture z,bool keep=false){
    auto p=[MTLRenderPassDescriptor renderPassDescriptor];
    if(color){
        p.colorAttachments[0].texture=color;
        p.colorAttachments[0].loadAction=keep?MTLLoadActionLoad:MTLLoadActionDontCare;
        p.colorAttachments[0].storeAction=MTLStoreActionStore;
    }
    if(z){
        p.depthAttachment.texture=z;p.depthAttachment.loadAction=MTLLoadActionClear;
        p.depthAttachment.clearDepth=color?0:1;p.depthAttachment.storeAction=color?MTLStoreActionDontCare:MTLStoreActionStore;
    }
    auto e=[cmd renderCommandEncoderWithDescriptor:p];
    [e setVertexBytes:&u length:sizeof(u) atIndex:0];[e setFragmentBytes:&u length:sizeof(u) atIndex:0];
    return e;
}
int main(int argc,char**argv){@autoreleasepool{
    if(argc<8){fprintf(stderr,"usage: lens WIDTH HEIGHT SAMPLES CAMERA_SPEED LIGHT_DEG START END [STILL_FRAMES...]\n");return 2;}
    int w=atoi(argv[1]),h=atoi(argv[2]),ns=atoi(argv[3]);float speed=atof(argv[4]),tilt=atof(argv[5])*piC/180.;
    int start=atoi(argv[6]),stop=atoi(argv[7]);
    gpu=MTLCreateSystemDefaultDevice();check(gpu);
    queue=[gpu newCommandQueue];check(queue);
    NSError *local=nil;NSMutableString* src=[NSMutableString stringWithString:@"#include <metal_stdlib>\nusing namespace metal;\n"];
    for(NSString* name in @[@"Scene.h",@"Sky.metal",@"Matter.metal",@"Ice.metal",@"Optics.metal"]){
        NSString *file=[NSString stringWithContentsOfFile:name encoding:NSUTF8StringEncoding error:&local];err=local;check(file);
        [src appendString:file];[src appendString:@"\n"];
    }
    lib=[gpu newLibraryWithSource:src options:nil error:&local];err=local;check(lib);
    auto sky=pipe(@"horizon",@"cosmos",false), object=pipe(@"body",@"hull"),cast=pipe(@"castShadow",nil),ice=pipe(@"frost",@"crystal"),dust=pipe(@"motes",@"specks",true,true);
    auto stars=pipe(@"flares",@"glints",true,true);
    auto noise=kernel(@"noiseGrid"),acc=kernel(@"integrate"),post=kernel(@"develop");
    auto depth=[](MTLCompareFunction fn,bool write){
        auto s=[MTLDepthStencilDescriptor new];s.depthCompareFunction=fn;s.depthWriteEnabled=write;
        return [gpu newDepthStencilStateWithDescriptor:s];
    };
    auto zpass=depth(MTLCompareFunctionGreater,true),ztest=depth(MTLCompareFunctionGreater,false),zcast=depth(MTLCompareFunctionLess,true);
    Texture hdr=allocTex(w,h,MTLPixelFormatRGBA16Float),bg=allocTex(w,h,MTLPixelFormatRGBA16Float), sum=allocTex(w,h,MTLPixelFormatRGBA16Float,YES);
    Texture z=allocTex(w,h,MTLPixelFormatDepth32Float), shadow=allocTex(2048,2048,MTLPixelFormatDepth32Float);
    Texture grain=allocTex(1024,1024,MTLPixelFormatRGBA8Unorm), title=allocTex(1536,512,MTLPixelFormatR8Unorm,NO,YES);
    Texture out[3]; Buffer download[3];Command active[3]={nil,nil,nil};
    for(int i=0;i<3;i++){
        out[i]=allocTex(w,h,MTLPixelFormatRGBA8Unorm);
        download[i]=[gpu newBufferWithLength:w*h*4 options:MTLResourceStorageModeShared];
    }
    auto bytes=[NSData dataWithContentsOfFile:@".build/title.raw"];if(bytes.length!=1536*512) return 3;
    [title replaceRegion:MTLRegionMake2D(0,0,1536,512) mipmapLevel:0 withBytes:bytes.bytes bytesPerRow:1536];
    probe();field();growIce();
    Buffer shapes=[gpu newBufferWithBytes:iceShapes.data() length:sizeof(iceShapes) options:MTLResourceStorageModeShared];
    Buffer ship=[gpu newBufferWithBytes:craft.data() length:craft.size()*sizeof(Vertex) options:MTLResourceStorageModeShared];
    Buffer shards=[gpu newBufferWithBytes:rocks.data() length:rocks.size()*sizeof(Rock) options:MTLResourceStorageModeShared];
    Params init={};Command prep=[queue commandBuffer];run(prep,noise,init,@[grain],1024,1024);[prep commit];
    vector<int> frames;
    if(argc>8)for(int i=8;i<argc;i++)frames.push_back(atoi(argv[i]));
    else for(int i=start;i<stop;i++)frames.push_back(i);
    fprintf(stderr,"Metal %s | %dx%d | %d shutter samples | %zu triangles\n",[gpu.name UTF8String],w,h,ns,craft.size()/3);
    auto t0=steady_clock::now();int total=frames.size();
    for(int i=0;i<total+3;i++){@autoreleasepool{
        int a=i%3;
        if(i>=3) {
            [active[a] waitUntilCompleted];
            if(active[a].status!=MTLCommandBufferStatusCompleted){NSLog(@"%@",active[a].error);return 4;}
            if(fwrite(download[a].contents,4,w*h,stdout)!=w*h)return 5;
            if((i-3)%48==0||i==total+2){
                float elapsed=duration<float>(steady_clock::now()-t0).count();
                fprintf(stderr,"%4d / %d   %.2f s   %.2f fps\n",i-2,total,elapsed,(i-2)/elapsed);
            }
        }
        if(i>=total)continue;
        Command cmd=[queue commandBuffer];active[a]=cmd;
        // Spend extra temporal samples on the two fastest crystal flybys.
        int samples=ns;
        if(ns>=8){
            int f=frames[i];
            if((f>=1104&&f<=1148)||(f>=768&&f<=813)) samples=std::max(28,ns);
            else if(f>=316&&f<422) samples=std::max(14,ns);
        }
        for(int s=0;s<samples;s++){
            Params u=camera(frames[i],s,samples,w,h,speed,tilt);
            auto e=pass(cmd,u,bg,nil);[e setRenderPipelineState:sky];[e setFragmentTexture:grain atIndex:0];
            [e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[e endEncoding];
            auto b=[cmd blitCommandEncoder];[b copyFromTexture:bg toTexture:hdr];[b endEncoding];
            e=pass(cmd,u,nil,shadow);[e setRenderPipelineState:cast];[e setDepthStencilState:zcast];
            [e setVertexBuffer:ship offset:0 atIndex:1];[e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:craft.size()];[e endEncoding];
            e=pass(cmd,u,hdr,z,true);
            [e setDepthStencilState:zpass];[e setFragmentTexture:grain atIndex:0];[e setFragmentTexture:shadow atIndex:1];[e setFragmentTexture:bg atIndex:2];
            [e setRenderPipelineState:object];[e setVertexBuffer:ship offset:0 atIndex:1];
            [e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:craft.size()];
            if(u.ice>0){
                [e setVertexBuffer:shards offset:0 atIndex:1];[e setRenderPipelineState:ice];
                [e setVertexBuffer:shapes offset:0 atIndex:2];[e setFragmentBuffer:shapes offset:0 atIndex:1];
                [e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:ICE_CORNERS instanceCount:13500];
                [e setRenderPipelineState:dust];[e setDepthStencilState:ztest];
                [e drawPrimitives:MTLPrimitiveTypePoint vertexStart:0 vertexCount:rocks.size()-13500];
                [e setRenderPipelineState:stars];[e drawPrimitives:MTLPrimitiveTypePoint vertexStart:0 vertexCount:13500];
            }
            [e endEncoding];run(cmd,acc,u,@[hdr,sum]);
            if(s==samples-1){
                b=[cmd blitCommandEncoder];[b generateMipmapsForTexture:sum];[b endEncoding];
                run(cmd,post,u,@[sum,out[a],title]);
                b=[cmd blitCommandEncoder];[b copyFromTexture:out[a] sourceSlice:0 sourceLevel:0 sourceOrigin:MTLOriginMake(0,0,0) sourceSize:MTLSizeMake(w,h,1) toBuffer:download[a] destinationOffset:0 destinationBytesPerRow:w*4 destinationBytesPerImage:w*h*4];[b endEncoding];
            }
        }
        [cmd commit];
    }}
    return 0;
}}
