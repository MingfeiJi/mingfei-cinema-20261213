"""在本机试灯，仅读已完成的两处剪辑点。"""
import sys,os,subprocess as sp,tempfile
from pathlib import Path
A=Path(__file__).resolve().parent;M=A.parent.parent
sys.path.insert(0,str(M/'制作'))
import 成环 as x
series=[0,11,25,35,38,40,41,42,43,45,54,103,115,116,119,152,203,242,255,256,258,269,277,291]
vert=Path(os.environ['VERTICAL_RAW'])
def src(n):
 if n<42:return A/('穿桥/%04d.png'%(105+n))
 if n<116:return vert/('21-千盏/%05d.png'%(n-41))
 if n<256:return vert/('22-汴京月/%05d.png'%(n-115))
 return A/('穿桥/%04d.png'%(n-255))
with tempfile.TemporaryDirectory(dir=A)as dd:
 folder=Path(dd)
 for i,n in enumerate(series):
  p=src(n);assert p.is_file(),p
  (folder/('%04d.png'%i)).symlink_to(p)
 show=sp.Popen(x.ff+['-y','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-framerate','24','-i','pipe:0','-vf','scale=198:352:out_color_matrix=bt601:out_range=full:flags=lanczos,format=yuvj444p,tile=6x4:padding=1:color=black','-frames:v','1','-q:v','1',A/'灯市试色.jpg'],stdin=sp.PIPE)
 process=sp.Popen([x.build(),x.D/'入眼.metal','1',*map(str,series)],stdin=sp.PIPE,stdout=show.stdin);show.stdin.close()
 feed=sp.Popen(x.ff+['-framerate','24','-start_number','0','-i',folder/'%04d.png','-pix_fmt','rgba','-threads','2','-f','rawvideo','pipe:1'],stdout=process.stdin);process.stdin.close()
 for z in (feed,process,show):x.checkChild(z)
print('完成试色')
