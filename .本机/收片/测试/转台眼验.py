from pathlib import Path
import sys,os,subprocess as sp,json,math,numpy as np,csv
T=Path(__file__).resolve().parent;P=T.parent;D=T/'明眸'
data=json.loads((D/'转台眼位.json').read_text())
for key,seq in data.items():
 w,h=(1920,1080) if key=='赠花' else (1080,1350)
 cmd=['ffmpeg','-v','error','-threads','2','-filter_threads','1','-nostdin','-xerror']
 if key=='赠花':cmd+=['-i',P/'成片/花娘-转身赠花.mp4']
 else:cmd+=['-framerate','24','-start_number','0','-i',P/'群像/角度'/key/'%03d.jpg']
 cmd+=['-frames:v',str(len(seq)),'-an','-pix_fmt','rgb24','-threads','1','-f','rawvideo','pipe:1']
 p=sp.Popen(cmd,stdout=sp.PIPE);obs=[]
 for n,eyes in seq.items():
  x=np.frombuffer(p.stdout.read(w*h*3),np.uint8).reshape(h,w,3);items=[]
  for a,b,c,d in eyes:
   l,r=max(0,int(a*w)),min(w,math.ceil(c*w));t,v=max(0,int(b*h)),min(h,math.ceil(d*h))
   if l>=r or t>=v or (r-l)*(v-t)<20:continue
   ar=x[t:v,l:r,:].max(2);items.append([round(float((ar<9).mean()),4),round(float((ar<18).mean()),4),round(float(ar.mean()),1),ar.size,l,t,r,v])
  if items:obs.append([int(n),*sorted(items,reverse=True)])
 assert p.wait()==0
 obs.sort(key=lambda v:v[0]);visible=obs if key=='赠花' else [x for x in obs if x[0]<=21 or x[0]>=75]
 hits=[(x[0],x[1][0])for x in visible if x[1][0]>.08];print(key,len(obs),'正侧面峰值',max((x[1][0],x[0])for x in visible),'候选',len(hits),hits[:7],flush=True)
 (D/('转台眼验-'+key+'.json')).write_text(json.dumps(obs))
