"""在两倍宽高的实际画布上重绘《山雨初歇》。原始 1080p 录制仅提供已核准的音轨。
与 08-听见错音 同级存放。在 Mac 上用 Python 3.9+、FFmpeg、Playwright Chromium。
运行 python3 再录.py 试片 只取样，python3 再录.py 出片 完整重录，默认另存为 重录.mp4。
"""
from pathlib import Path
import os,subprocess as sp,sys,tempfile,base64,json,hashlib,time,shutil,struct,math
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
src=here.parent/'08-听见错音'
if not src.is_dir():src=here.parents[1]/'08-听见错音'
def patch(q,a,b):
 assert a in q,a
 return q.replace(a,b)
def adapt():
 s=(src/'index.html').read_text()
 moments=(src/'src/performance.js').read_text()
 s=patch(s,"W=canvas.width=small?880:1920;H=canvas.height=small?1400:1080;","W=1920;H=1080;canvas.width=3840;canvas.height=2160;c.setTransform(2,0,0,2,0,0);")
 s=patch(s,"notationLayer.width=W;notationLayer.height=H;","notationLayer.width=2*W;notationLayer.height=2*H;notationLayer.getContext('2d').setTransform(2,0,0,2,0,0);")
 s=patch(s,"a.width=W;a.height=H;let ctx=c;c=a.getContext('2d');f();","a.width=W*2;a.height=H*2;let ctx=c;c=a.getContext('2d');c.setTransform(2,0,0,2,0,0);f();")
 # 纸张、山脊和笔触。随机流在纸张的第一个四分之一处留种，后面的山势位置不变。
 s=patch(s,"const im=c.createImageData(W,H),a=im.data;","const im=c.createImageData(W*2,H*2),a=im.data;let origin=0;")
 s=patch(s,"for(let y=0;y<H;y++)for(let x=0;x<W;x++){","for(let y=0;y<2*H;y++)for(let x=0;x<2*W;x++){")
 s=patch(s,"let i=(y*W+x)*4,u=(x/W-.475)*2,v=y/H*1.65-.48;","if(y===H/2&&x===0)origin=z;let i=(y*2*W+x)*4,u=(x/(2*W)-.475)*2,v=y/(2*H)*1.65-.48;")
 s=patch(s,"c.putImageData(im,0,0);","c.putImageData(im,0,0);z=origin;")
 s=patch(s,"c.shadowBlur=10;","c.shadowBlur=20;")
 s=patch(s,"c.shadowOffsetX=5;c.shadowOffsetY=8;","c.shadowOffsetX=10;c.shadowOffsetY=16;")
 s=patch(s,"notationLayer,left,top,far-left,bottom-top,left,top","notationLayer,2*left,2*top,2*(far-left),2*(bottom-top),left,top")
 s=patch(s,"im,x0,hTop,w,h,x0,hTop,w,h","im,2*x0,2*hTop,2*w,2*h,x0,hTop,w,h")
 for v in ['canvas','previous','back']:s=patch(s,'drawImage('+v+',0,0)','drawImage('+v+',0,0,W,H)')
 for q in ['BASE,W,H-BASE','y1,W,BASE-y1']:
  s=patch(s,'drawImage(previous,0,'+q+',0,','drawImage(previous,0,'+','.join('2*('+item+')' for item in q.split(','))+',0,')
 for v in ['canvas','a']:moments=patch(moments,'drawImage('+v+',0,0)','drawImage('+v+',0,0,W,H)')
 moments=patch(moments,"'image/jpeg',.961","'image/jpeg',1")
 return s,moments
def audio(path):
 return sp.check_output(['ffmpeg','-nostdin','-loglevel','error','-i',path,'-map','0:a:0','-c:a','copy','-hash','sha256','-f','hash','-']).decode().strip()
def command(src,tmp):
 return ['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-threads','1','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','pipe:0','-i',str(src/'preview.mp4'),'-map','0:v','-map','1:a:0','-map_metadata','1','-filter_threads','1','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-crf','14','-preset','fast','-threads','2','-c:a','copy','-movflags','+faststart','-metadata','title=听见错音 · 山雨初歇 · 4K','-metadata','artist=可达鸭、鸣飞 | Piano samples © Alexander Holm (CC BY 3.0)','-f','mp4','-y',str(tmp)]
def work(test=False,output='重录.mp4'):
 cache=here/'试片';cache.mkdir(exist_ok=True)
 out=here/output
 if not test and out.exists():raise FileExistsError(out)
 tmp=cache/'.绘制中.mp4';begin=time.time();problems=[]
 with tempfile.TemporaryDirectory(dir=cache) as sandbox,sync_playwright() as p:
  html,perf=adapt();doc=Path(sandbox)/'index.html';doc.write_text(html)
  shells=sorted(Path.home().glob('Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))
  b=p.chromium.launch(executable_path=str(shells[-1]) if shells else None,headless=True,args=['--disable-gpu','--renderer-process-limit=1','--disable-extensions','--autoplay-policy=no-user-gesture-required','--mute-audio'],timeout=90000)
  v=b.new_page(viewport={'width':1920,'height':1080},offline=True)
  v.on('pageerror',lambda exc:problems.append(str(exc)))
  v.on('request',lambda req:problems.append(req.url) if req.url.startswith('http') else None)
  v.set_default_timeout(90000)
  v.goto(doc.as_uri());assert v.evaluate('ready')
  v.add_script_tag(content=perf)
  plan=v.evaluate('prepare(30)')
  shape=v.evaluate('[canvas.width,canvas.height,notationLayer.width,notationLayer.height,back.width,back.height,W,H]')
  assert shape==[3840,2160]*3+[1920,1080],shape
  assert plan['end']==1165 and len(plan['echo'])==3
  plan['posterFrame']=665;plan['backing']=shape
  (cache/'镜头.json').write_text(json.dumps(plan,ensure_ascii=False,indent=1))
  def frame(i):return base64.b64decode(v.evaluate('(i)=>display(i)',i))
  if test:
   for i in (36,332,463,485,523,565,665,883,1148):
    a=frame(i);assert len(a)>260000
    (cache/f'大屏{i}.jpg').write_bytes(a)
  else:
   with sp.Popen(command(src,tmp),stdin=sp.PIPE) as pipe:
    for i in range(plan['end']):
     if not i or not any(q['mode'] in ('overview','final') and q['start']+(84 if q['mode']=='overview' else 13)<i<q['start']+q['frames'] for q in plan['cues']):
      data=frame(i)
     pipe.stdin.write(data)
     if i%60==0:print('原生 4K',i,round(time.time()-begin,2),'秒',flush=True)
    pipe.stdin.close();assert pipe.wait()==0
  b.close()
 assert not problems,problems
 if test:print('试片',shape,round(time.time()-begin,2),flush=True);return
 assert audio(tmp)==audio(src/'preview.mp4')
 info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',tmp]))
 pic,voice=info['streams']
 assert (pic['width'],pic['height'],pic['avg_frame_rate'],pic['nb_frames'])==(3840,2160,'30/1','1165')
 assert pic['color_space']=='bt709' and abs(float(voice['duration'])-float(pic['duration']))<.002
 assert 'Alexander Holm' in str(info['format']['tags'])
 assert tmp.stat().st_size>4000000
 tmp.rename(out)
 print('出片',out.name,round(time.time()-begin,2),'秒',audio(out),flush=True)
if __name__=='__main__':
 if len(sys.argv)<2 or sys.argv[1] not in ['试片','出片']:raise SystemExit(__doc__)
 work(sys.argv[1]=='试片',sys.argv[2] if len(sys.argv)>2 else '重录.mp4')
