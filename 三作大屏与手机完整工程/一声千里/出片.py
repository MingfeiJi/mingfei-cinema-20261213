"""在 Mac 上用 Metal 实时合成。所有片段按 24 fps 剪辑，0 起，不含尾帧。
python3 出片.py 看样  或  python3 出片.py 试剪  或  python3 出片.py 母片  或  python3 出片.py 配解说
保留工程的相邻目录和原始文件名。默认另存，避免覆盖交付母片。
"""
from pathlib import Path
import subprocess as sp,sys,tempfile,os,shutil,time,json,hashlib,csv
here=Path(__file__).resolve().parent
pack=here.parent
seq=[
 (0,156,'04',0,'花娘抬眼，船过虹桥'),
 (156,200,'08',0,'琴声回答水滴，第一处原谱与试奏对听'),
 (356,64,'星河',0,'五根谱线变成星河'),
 (420,30,'09',69,'消失在探测器镜头中'),
 (450,42,'09',510,'最后一线太阳'),
 (492,18,'09',626,'暗下去'),
 (510,66,'09',773,'冰环破晓'),
 (576,120,'09',1107,'拉远，冰环回应三声'),
 (696,151,'04',156,'让冰环的光点亮月亮'),
 (847,89,'花印',0,'金线合拢，片名和署名')
]
assert [s[0]+s[1] for s in seq]==[s[0] for s in seq[1:]]+[936]
samples=[2,35,98,126,150,157,172,205,232,256,285,298,317,331,341,349,356,368,387,392,403,412,417,423,431,445,450,478,491,502,510,541,572,611,641,666,690,695,696,700,713,741,790,811,846,856,878,924]
def source(proxy):
 if proxy:
  d=Path(proxy)
  return {'04':d/'04.mp4','08':here/'素材/谱面.mp4','09':d/'09.mp4'}
 return {'04':pack/'04-行舟/花过虹桥-十五秒横屏-4K.mp4','08':here/'素材/谱面.mp4','09':pack/'09-冰环大屏/日蚀线-4K.mp4'}
def build():
 base=here/'技术';cache=here/'.build';cache.mkdir(exist_ok=True)
 binary=cache/'scope'
 if not binary.exists() or binary.stat().st_mtime<(base/'星河.mm').stat().st_mtime:
  sp.run(['clang++','-O2','-std=c++17','-fobjc-arc','-framework','Metal','-framework','AppKit','-framework','CoreText',base/'星河.mm','-o',binary],check=True)
 return binary
def check(path,width=None,n=None):
 m=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',path]))
 v=m['streams'][0]
 assert v['r_frame_rate']=='24/1',path
 if width:assert v['width']==width and v['height']==width*9//16,path
 if n:assert int(v['nb_frames'])==n,path
 return m
def run(mode):
 small=mode=='看样'
 work=os.getenv('剪辑取样目录')
 proxy=os.getenv('ORBIT_PROOF','')
 assert mode in ['看样','试剪','母片','配解说','特效抽检']
 commentary=mode=='配解说'
 if mode=='母片' or commentary:assert not proxy
 sources=source(proxy)
 if commentary:sources['04']=pack/'04-行舟/十五秒-横屏-配解说.mp4'
 for k,f in sources.items():
  check(f,1920 if commentary and k=='04' else (3840 if not proxy or k=='08' else 1920),{'04':360,'08':200,'09':1344}[k])
 w={'看样':960,'试剪':1280,'母片':3840,'配解说':1920,'特效抽检':3840}[mode];h=w*9//16
 selector=samples if small else [358,374,385,392,398,402,410,418,860,882,895,917] if mode=='特效抽检' else []
 root=Path(work).resolve() if work else here
 root.mkdir(parents=True,exist_ok=True)
 output=root/({'看样':'全片试镜.jpg','试剪':'试剪.mp4','母片':'一声千里-4K.mp4','配解说':'一声千里-配解说.mp4','特效抽检':'大屏特效.jpg'}[mode])
 if (mode=='母片' or commentary) and output.exists():output=output.with_name(output.stem+'-重剪-'+time.strftime('%m%d-%H%M%S')+'.mp4')
 temp=output.with_name('.临时-'+output.name)
 print('合成',mode,w,h,'原片' if not proxy else '仅检查剪点',flush=True)
 begin=time.monotonic()
 exe=build();sh=here/'技术/星河.metal'
 enc=['ffmpeg','-v','error','-nostdin','-y','-threads','2','-f','rawvideo','-pix_fmt','rgba','-s',str(w)+'x'+str(h),'-r','24','-i','pipe:0','-filter_threads','2']
 if selector:
  vf='scale=269:-2:flags=lanczos,tile=6x8:padding=2' if small else 'scale=364:-2:flags=lanczos,tile=4x3:padding=2'
  enc+=['-vf',vf,'-q:v','1','-frames:v','1',str(temp)]
 else:
  enc+=['-i',str(here/'声音'/('一声千里-解说底乐.wav' if commentary else '一声千里.wav')),'-map','0:v','-map','1:a','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-profile:v','high','-preset','fast','-threads','3','-crf','15' if mode=='母片' or commentary else '17','-g','48','-maxrate','135M','-bufsize','170M','-movflags','+faststart','-c:a','aac','-b:a','320k','-metadata','title=一声千里 · 解说底片' if commentary else 'title=一声千里','-metadata','artist=鸣飞 · 听见错音选题由可达鸭与鸣飞共同负责','-metadata','comment=Salamander Grand Piano v3 by Alexander Holm · CC BY 3.0 · edited and mixed. https://archive.org/details/SalamanderGrandPianoV3 · https://creativecommons.org/licenses/by/3.0/'+(' · No vocals, sound effects and piano.' if commentary else ' · AI-generated singing and instrumental performance for 花过虹桥.'),str(temp)]
 sink=sp.Popen(enc,stdin=sp.PIPE)
 gpu=sp.Popen([exe,str(w),sh]+[str(x) for x in selector],stdin=sp.PIPE,stdout=sink.stdin)
 sink.stdin.close()
 def decode(name,pos,count):
  # 只有手边的 1080p 时间样片需要从旧版宽银幕中央取图。正式合成直接使用全画幅工程新拍的 4K。
  vf='crop=1440:810:240:135,' if proxy and name=='09' else ''
  vf+=f'scale={w}:{h}:in_color_matrix=bt709:out_range=full:flags=lanczos,format=rgba'
  dec=['ffmpeg','-v','error','-nostdin','-xerror','-threads','2','-ss',str(pos/24.),'-i',sources[name],'-threads','1','-filter_threads','2','-frames:v',str(count),'-an','-vf',vf,'-pix_fmt','rgba','-f','rawvideo','pipe:1']
  sp.run(dec,stdout=gpu.stdin,check=True)
 try:
  for at,n,k,start,what in seq:
   if k not in sources:continue
   if selector:
    for p in selector:
     if at<=p<at+n:decode(k,start+p-at,1)
   else:
    print(at,k,n,what,round(time.monotonic()-begin,1),flush=True)
    decode(k,start,n)
  gpu.stdin.close()
  assert gpu.wait()==0 and sink.wait()==0
 finally:
  for z in (gpu,sink):
   if z.poll() is None:z.terminate();z.wait()
 if not selector:
  data=check(temp,w,936);assert abs(float(data['format']['duration'])-39)<.01 and data['streams'][1]['channels']==2
 temp.replace(output)
 if mode=='母片':
  with (here/'剪点.csv').open('w',encoding='utf-8-sig',newline='') as g:
   t=csv.writer(g);t.writerow(['母片入帧','母片出帧（不含）','开始（秒）','源文件','入点画格（0起）','时长（帧）','画面'])
   for at,n,k,s,w in seq:t.writerow([at,at+n,round(at/24,5),sources[k].name if k in sources else 'Metal · '+k,s,n,w])
 print(output.name,'%.1fs'%(time.monotonic()-begin),flush=True)
if __name__=='__main__':
 if len(sys.argv)!=2:raise SystemExit(__doc__)
 run(sys.argv[1])
