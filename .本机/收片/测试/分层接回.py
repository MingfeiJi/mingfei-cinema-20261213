"""将两个原生渲染层按世界坐标投影接回统一底片，不做二维形变。
用原版的前额与虹膜保持开妆时的高光，口腔、下唇与下颌沿用修改后的三维渲染。
"""
from pathlib import Path
import sys,json,subprocess as sp,os,struct,hashlib,shutil
T=Path(__file__).resolve().parent
P=T.parent
D=T/'口形检查';D.mkdir(exist_ok=True)
def assemble(key):
 phase=key.replace('大屏','横屏')
 positions=json.loads((T/('眼与口-'+phase+'.json')).read_text())
 sub=Path('帧/金线')if key=='金线'else next((P/('大屏/帧' if '大屏'in key else'竖帧' if '竖屏'in key else'帧')).glob(phase[-2:]+'-*')).relative_to(P)
 A=T/'原片实底'/sub;B=P/sub;box=T/'光学实底'/sub
 box.mkdir(exist_ok=True,parents=True)
 C=T/'拍摄实底'/sub
 srcs=sorted(B.glob('[0-9][0-9][0-9][0-9][0-9].png'))
 ns=[int(q.stem)for q in srcs]
 assert ns==list(range(ns[0],ns[0]+len(ns)))
 assert all((A/n.name).is_file()for n in srcs)
 loc=D/(key+'位置.tsv')
 loc.write_text(''.join(' '.join(map(str,p['mouth']+[max(k[3] for k in p['eyes'])]))+'\n'for p in [positions[str(i)]for i in ns]))
 with srcs[0].open('rb')as s:w,h=struct.unpack('>II',s.read(24)[16:24])
 if '切换'in sys.argv:
  assert not C.exists()
  assert sorted(n.name for n in srcs)==sorted(n.name for n in box.glob('*.png'))
  assert all((box/t.name).stat().st_size>10000 for t in srcs)
  assert (D/('合'+key+'虹膜.csv')).is_file()
  C.parent.mkdir(parents=True,exist_ok=True)
  B.rename(C)
  try:box.rename(B)
  except:
   C.rename(B);raise
  print('实底已切换',key,len(ns))
  return
 assert not C.exists()
 binary=D/'双片层'
 sp.run(['clang++','-std=c++17','-O3',T/'双片层.cc','-o',binary],check=True)
 ff=['ffmpeg','-nostdin','-v','error','-xerror','-filter_threads','1','-threads','2','-y']
 def src(folder):
  return sp.Popen(ff+['-framerate','24','-start_number',str(ns[0]),'-i',folder/'%05d.png','-an','-pix_fmt','rgb24','-threads','1','-frames:v',str(len(ns)),'-f','rawvideo','pipe:1'],stdout=sp.PIPE)
 a=src(A);b=src(B);fd=a.stdout.fileno()
 c=sp.Popen([binary,str(w),str(h),str(len(ns)),str(fd),loc],pass_fds=(fd,),stdin=b.stdout,stdout=sp.PIPE)
 a.stdout.close();b.stdout.close()
 enc=sp.Popen(ff+['-pix_fmt','rgb24','-s',str(w)+'x'+str(h),'-framerate','24','-f','rawvideo','-i','pipe:0','-frames:v',str(len(ns)),'-c:v','png','-pix_fmt','rgb24','-threads','2','-pred','mixed','-compression_level','4','-start_number',str(ns[0]),box/'%05d.png'],stdin=c.stdout)
 c.stdout.close()
 try:
  for p in [enc,c,a,b]:assert p.wait()==0
 finally:
  for p in [a,b,c,enc]:
   if p.poll()is None:p.terminate();p.wait()
 print('完成片层',key,len(ns),w,h,flush=True)
if __name__=='__main__':assemble(sys.argv[1])
