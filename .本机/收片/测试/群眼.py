from pathlib import Path
import sys,os,subprocess as sp,json,math,numpy as np,csv
T=Path(__file__).resolve().parent;P=T.parent;D=T/'明眸'
for key in sys.argv[1:]:
 data=json.loads((D/('群像-'+key+'.json')).read_text())
 w,h=(1080,1920) if '竖屏'in key else(1920,1080)
 src=next((P/('竖帧'if w<h else '帧')).glob(key[-2:]+'-*'))
 cmd=['ffmpeg','-v','error','-threads','2','-filter_threads','1','-nostdin','-xerror','-framerate','24','-start_number','1','-i',src/'%05d.png','-frames:v',str(len(data)),'-an','-pix_fmt','rgb24','-threads','1','-f','rawvideo','pipe:1']
 p=sp.Popen(cmd,stdout=sp.PIPE)
 res={}
 for n,actors in data.items():
  x=np.frombuffer(p.stdout.read(w*h*3),np.uint8).reshape(h,w,3)
  for name,eyes in actors.items():
   items=[]
   for a,b,c,d in eyes:
    l,r=max(0,int(a*w)),min(w,math.ceil(c*w));t,v=max(0,int(b*h)),min(h,math.ceil(d*h))
    if l>=r or t>=v or (r-l)*(v-t)<32:continue
    ar=x[t:v,l:r,:].max(2);items.append([round(float((ar<4).mean()),4),ar.size,l,t,r,v,round(float(ar.mean()),3)])
   if items:res.setdefault(name,{})[n]=sorted(items,reverse=True)
 assert p.wait()==0
 for name,seq in res.items():
  print(key,name,max(v[0][1]for v in seq.values()),'peak',max(v[0][0]for v in seq.values()),' / ',','.join(list(n for n,v in seq.items() if v[0][0]>.017)[:6]),list(seq.items())[-1],flush=True)
 (D/('群像细查-'+key+'.json')).write_text(json.dumps(res,ensure_ascii=False))
