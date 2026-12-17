"""直接按 24 fps 的时间绘制本片所需的 200 帧琴谱。坐标、演奏与独立版一致。
与 08-琴谱大屏、08-听见错音 同级。当前目录执行 python3 录谱.py 预览 或 python3 录谱.py 出片。
"""
from pathlib import Path
import os,sys,time,base64,subprocess as sp,tempfile,json
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'08-琴谱大屏'))
from 再录 import adapt,sync_playwright
kit=D/'素材';kit.mkdir(exist_ok=True)
def run(short):
 html,perf=adapt();begin=time.time()
 # 片内画面不绘制交互按钮。曲名、节拍与舞台取代录音导入和播放控件。
 html=html[:html.index('function header(s){')]+"""
function header(s){
 nameplate()
 line(85,138,1835,138,'#78634373',1.1)
 txt('山雨初歇',960,85,42,ink,song,650,'center',8)
 txt('钢琴采样演奏',1835,84,29,gray,sans,450,'right',3)
 const t=1355
 line(t-110,71,t+58,71,'#95825882',1.5)
 line(W-t-58,71,W-t+110,71,'#95825882',1.5)
 for(let x of [t-119,W-t+119]){c.save();c.translate(x,71);c.rotate(Math.PI/4);rect(-3,-3,6,6,red);c.restore()}
}
"""+html[html.index('function deltaText(d)'):]
 html=html[:html.index('function footer(s){')]+"""
function footer(s){
 rect(0,BASE,W,H-BASE,grad(0,BASE,0,H,[[0,'#100e0a'],[.072,'#171611'],[.4,'#211e18'],[1,'#161512']]))
 let label=s.overview?'听这三个音':(s.compare?(s.original?'先听原谱':'再听试奏'):'')
 const u=(s.clock-455/30), fy=1023
 const span=s.compare?(s.original?2.33:2.4):3.53
 const v=s.compare?(s.original?u-106/30:u-176/30):u
 for(const direction of [1,-1]){
  const wave=s.track.wave
  const first=s.compare?294:217
  const size=825-first
  for(let i=0;i<size;i+=5){
   let k=i/size,a=s.compare?(1.192+k*2.13)/s.track.duration:.01+.89*k
   let z=Math.min(wave.length-1,Math.round(a*wave.length)),h=1.3+wave[z]**.7*22
   const dx=Math.abs(k-v/span)
   let g=1.3+(.86-.7*k)*h*(1+.86*Math.exp(-dx*dx*780))
   rect(W/2+direction*(i+first),fy-11-g,2.7,g*2,k<v/span&&k<.95?'#edbd76':'#66584a',1.35)
  }
 }
 txt(label,W/2,fy,36,'#ffedcc',song,600,'center',3)
}
"""+html[html.index('function draw(s,interactive=true)'):]
 # 画面已注明基于采样，用“试奏”标识错音版。
 html=html.replace("'实弹'","'试奏'").replace("txt(line1,r,headY,small?25:27,ink,sans,500,'right')","txt('对听第一处',r,headY,32,ink,song,600,'right',2)")
 with tempfile.TemporaryDirectory(dir=D) as folder,sync_playwright() as p:
  tmp=Path(folder);doc=tmp/'stage.html';doc.write_text(html)
  shells=sorted(Path.home().glob('Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))
  b=p.chromium.launch(executable_path=str(shells[-1]) if shells else None,headless=True,args=['--mute-audio','--disable-extensions','--disable-gpu','--renderer-process-limit=1','--autoplay-policy=no-user-gesture-required'],timeout=90000)
  v=b.new_page(viewport={'width':1920,'height':1080},offline=True)
  faults=[];v.on('pageerror',lambda e:faults.append(str(e)))
  v.goto(doc.as_uri(),timeout=90000);assert v.evaluate('ready');v.add_script_tag(content=perf)
  schedule=v.evaluate('prepare(30)');assert schedule['cues'][1]['start']==455
  assert v.evaluate('[canvas.width,canvas.height]')==[3840,2160]
  pick=[3,15,44,68,86,98,126,146,159,167,182,192]
  cmd=['ffmpeg','-v','error','-nostdin','-y','-threads','1','-f','image2pipe','-framerate','24','-vcodec','mjpeg','-i','pipe:0','-filter_threads','1']
  if short:cmd+=['-vf','scale=361:-2,tile=3x4:padding=2','-frames:v','1','-q:v','1',str(kit/'琴谱测试.jpg')]
  else:cmd+=['-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-threads','2','-preset','fast','-c:v','libx264','-crf','12','-movflags','+faststart',str(tmp/'谱面.mp4')]
  with sp.Popen(cmd,stdin=sp.PIPE) as enc:
   for i in (pick if short else range(200)):
    t=455+i*1.25
    data=v.evaluate('(u)=>display(u)',t)
    enc.stdin.write(base64.b64decode(data))
   enc.stdin.close();assert enc.wait()==0
  b.close();assert not faults,faults
  if not short:
   target=tmp/'谱面.mp4'
   z=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',target]))['streams'][0]
   assert (int(z['nb_frames']),z['width'],z['height'],z['r_frame_rate'])==(200,3840,2160,'24/1')
   target.replace(kit/'谱面.mp4')
 print('完成谱面',round(time.time()-begin,2),flush=True)
if __name__=='__main__':
 if len(sys.argv)<2 or sys.argv[1] not in ('预览','出片'):raise SystemExit(__doc__)
 run(sys.argv[1]=='预览')
