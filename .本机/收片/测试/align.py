from PIL import Image
import glob
import numpy as np
for k,mid,ey,lip,rad in [(1,416.5,319,448,58),(3,394,283,420,58),(4,270,230,329,45),(4,269,720,825,45)]:
 a=np.asarray(Image.open(glob.glob(f'设定/0{k}-*')[0]))[:,:,:3].mean(-1)
 print(k,ey)
 for off in np.arange(.47,1.71,.1):
  out=[]
  for sign in (1,-1):
   x=round(mid+sign*rad*off);u=a[ey-18:ey+19,x-1:x+2].mean(1);ii=np.where(u<74)[0]
   out.append([x,np.argmin(u)+ey-18,[(j+ey-18,int(u[j])) for j in [min(ii),max(ii)]] if len(ii)>0 else []])
  print(*out)
 print('lip',[(x,np.argmin(a[lip-7:lip+6,round(mid+x)])+lip-7) for x in range(-48,49,8)])
