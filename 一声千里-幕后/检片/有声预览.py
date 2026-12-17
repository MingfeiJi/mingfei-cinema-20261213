"""只接已经收妥的镜段，提供第一段有声预览。"""
from pathlib import Path
import os,sys
m=Path(__file__).resolve().parents[1]
sys.argv=['预览','人物']
sys.path.insert(0,str(m/'制作'))
b=m.parent/'.本机/收片'
os.environ.update(K0=str(b/'待装'),K1=str(b),K2=str(b),K3=str(b))
from 剪辑 import *
assert (b/'测试/已印-金线.json').is_file()
assert (M/'取形.mp4').is_file()
assert person and parts[7][1]==766
cook()
tmp=T/'人物短篇.mp4'
tgt=M.parent/'.本机/花娘先看.mp4'
cmd=ff+['-y','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-framerate','24','-i','pipe:0','-i',str(A/'人物篇/人物混音.wav'),'-map','0:v','-map','1:a','-vf',to709+',fade=t=out:st=31.48:d=0.43','-af','afade=t=out:st=31.36:d=0.55']
cmd+='-c:v libx264 -threads 3 -preset medium -crf 14 -maxrate 43M -bufsize 57M -g 48 -profile:v high -level:v 4.1 -c:a aac -ar 48000 -b:a 288k'.split()
sink=sp.Popen(cmd+meta+['-metadata','title=这一枝不卖 · 先看花娘的脸','-metadata','comment=原创三维角色、场景与音乐，AI 合成解说。','-t','31.91666667',str(tmp)],stdin=sp.PIPE)
cp=sp.Popen([str(T/'上字')]+list(map(str,range(766))),stdin=sp.PIPE,stdout=sink.stdin,env=dict(os.environ,PERSON='1',DESIGN=str(plate),EMBLEM=str(stage(3)/'设定/08-片名字标.png')))
sink.stdin.close()
try:
 for part in parts[:8]:
  print(part[0],part[-1],flush=True)
  decode(cp,part,range(part[0],part[1]))
 cp.stdin.close()
 assert cp.wait()==0
 assert sink.wait()==0
finally:
 for z in [cp,sink]:
  if z.poll() is None:z.terminate();z.wait()
test(tmp,766)
tmp.replace(tgt)
sp.run(ff+['-y','-threads','2','-i',str(tgt),'-vf',"select='eq(n,18)+eq(n,123)+eq(n,209)+eq(n,305)+eq(n,383)+eq(n,500)+eq(n,594)+eq(n,723)',scale=243:432,tile=4x2:padding=2:color=black",'-frames:v','1','-q:v','2',str(T/'有声先看.jpg')],check=True)
print(tgt,'通过',tgt.stat().st_size)
