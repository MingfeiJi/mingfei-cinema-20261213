"""为 39 秒竖屏联映重新拍摄片中 276 帧。物体和光源保持原位置，只移动镜头和取景面。
python3 竖拍.py 试片   或   python3 竖拍.py 出片
"""
import sys,os,shutil,tempfile,time,subprocess as sp,json
from pathlib import Path
here=Path(__file__).resolve().parent
movie=here.parent/'一声千里'
sys.path.insert(0,str(here.parent/'09-冰环大屏'))
from 再拍 import build,fix
transform="""
    // 手机的横向视野窄。太阳、探测器和冰环依次接力，不从横屏录像裁图。
    float phoneScale=.52f, hor=.0f, high=.0f, swivel=.0f;
    if(k==0){
      float anim=ramp(2.875f,4.14f,time);
      phoneScale=.538f;hor=.194f+.063f*anim;high=.014f;
    }
    if(k==3){
      phoneScale=.625f;hor=-.037f;high=.094f;
    }
    if(k==4){
      phoneScale=.517f;hor=.033f;high=.048f;
    }
    if(k==6){
      float climb=ramp(32.208f,35.0f,time);
      phoneScale=.583f;hor=-.027f-.168f*climb;high=.095f;
    }
    if(k==8){
      float align=ramp(46.25f,49.60f,time);
      float takeoff=ramp(46.13f,48.41f,time);
      float back=ramp(47.42f,51.11f,time);
      phoneScale=lerp(.539f,.415f,back);
      swivel=takeoff*.735f;
      hor=lerp(.17f,-phoneScale*px*cosf(swivel)+phoneScale*py*sinf(swivel)-.028f,align);
      high=lerp(.135f,-phoneScale*px*sinf(swivel)-phoneScale*py*cosf(swivel)+.045f,align);
    }
    float sc=cosf(swivel),ss=sinf(swivel);
    float3 prevRight=u.right,prevUp=u.up;
    u.right=prevRight*sc-prevUp*ss;u.up=prevUp*sc+prevRight*ss;
    u.offsetX=phoneScale*(dx*sc-dy*ss)+hor;
    u.offsetY=phoneScale*(dx*ss+dy*sc)+high;
    u.focal=phoneScale/fov;
    u.title=0.;
"""
sections=[(69,30),(510,42),(626,18),(773,66),(1107,120)]
def take(draft):
 begin=time.monotonic()
 directory=here/'试片';directory.mkdir(exist_ok=True)
 target=movie/'素材'/'竖屏冰环.mp4'
 if not draft and target.exists():raise FileExistsError(target)
 with tempfile.TemporaryDirectory(dir=directory) as sandbox:
  d=Path(sandbox)
  w,h,n=(360,640,6) if draft else (1080,1920,28)
  build(d,.785,n,False)
  fix(d/'Film.hpp',[('    return u;\n}',transform+'    return u;\n}')])
  fix(d/'Optics.metal',[('float adj=log2(u.width/1920.);','float adj=log2(u.height/1536.);')])
  sp.run(['make'],check=True,cwd=d)
  planned=[j for s,l in sections for j in range(s,s+l)]
  assert len(planned)==276
  if draft:
   guide=[2,15,29,30,52,71,73,88,96,107,127,153,156,168,185,194,205,216,226,233,235,244,245,248,254,266,272,275]
   frames=[planned[k] for k in guide]
  else:frames=planned
  cmd=['.build/lens',str(w),str(h),str(n),'1','0','0','1']+[str(f) for f in frames]
  ff=['ffmpeg','-v','error','-y','-nostdin','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r','24','-i','pipe:0','-filter_threads','1']
  if draft:
   out=directory/'镜位.jpg'
   ff+=['-vf','scale=174:-2:flags=lanczos,tile=7x4:padding=2','-q:v','1','-frames:v','1',out]
  else:
   out=d/'竖屏冰环.mp4'
   ff+=['-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-threads','2','-preset','fast','-c:v','libx264','-profile:v','high','-g','48','-crf','12','-movflags','+faststart',out]
  with sp.Popen(cmd,cwd=d,stdout=sp.PIPE) as eye:
   try:sp.run(ff,stdin=eye.stdout,check=True)
   finally:eye.stdout.close()
   assert eye.wait()==0
  if not draft:
   v=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',out]))['streams'][0]
   assert (int(v['nb_frames']),v['width'],v['height'],v['avg_frame_rate'])==(276,1080,1920,'24/1')
   out.replace(target)
  print('移动镜位',len(frames),round(time.monotonic()-begin,2),flush=True)
if __name__=='__main__':
 if len(sys.argv)<2 or sys.argv[1] not in ('试片','出片'):raise SystemExit(__doc__)
 take(sys.argv[1]=='试片')
