from pathlib import Path
import sys,os,subprocess as sp,json,math
T=Path(__file__).resolve().parent;P=T.parent;D=T/'口形检查'
tag,bank=sys.argv[1:3];mode=tag.replace('大屏','横屏')
w,cols=map(int,sys.argv[3:5])
frames=list(map(int,sys.argv[5:]));h=int(w/2.625)//2*2
sc=json.loads((T/('眼与口-'+mode+'.json')).read_text())
if mode=='金线':sub=Path('帧/金线')
else:sub=next((P/('大屏/帧'if '大屏'in tag else'竖帧'if '竖屏'in tag else'帧')).glob(tag[-2:]+'-*')).relative_to(P)
root=P if bank=='新'else T/('原片实底'if bank=='原'else '光学实底'if bank=='合'else'拍摄实底')
ff=['ffmpeg','-nostdin','-v','error','-y','-filter_threads','1','-threads','1']
height=math.ceil(len(frames)/cols)
d=D/(bank+tag+'近看.jpg')
writer=sp.Popen(ff+['-s',str(w)+'x'+str(h),'-pix_fmt','rgb24','-f','rawvideo','-i','pipe:0','-vf','tile=%dx%d:padding=2'%(cols,height),'-q:v','1','-frames:v','1',d],stdin=sp.PIPE)
for n in frames:
 path=root/sub/('%05d.png'%n)
 with path.open('rb')as s:s.seek(16);x=int.from_bytes(s.read(4),'big');y=int.from_bytes(s.read(4),'big')
 r=sc[str(n)]['eyes']
 left=x*min(t[0]for t in r);right=x*max(t[2]for t in r)
 top=y*min(t[1]for t in r);bottom=y*max(t[3]for t in r)
 span=min(x,max(187,round((right-left)*1.58),round((bottom-top)*3.4)))
 hi=int(span*h/w)
 a=max(0,min(x-span,round((left+right-span)*.5)));b=max(0,min(y-hi,round((top+bottom-hi)*.5)))
 crop=f'crop={span}:{hi}:{a}:{b},scale={w}:{h}:flags=lanczos,format=rgb24'
 sp.run(ff+['-i',path,'-vf',crop,'-frames:v','1','-f','rawvideo','-threads','1','pipe:1'],stdout=writer.stdin,check=True)
writer.stdin.close()
assert writer.wait()==0
print(d.name)
