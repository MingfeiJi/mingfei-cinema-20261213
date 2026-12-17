from pathlib import Path
import sys;sys.path.insert(0,str(Path(__file__).resolve().parent))
from capital import *
S,N,col,c=shotsetup(3)
env(0xc6defb,.56);sun(col,'日照',(-.394,1,.536),6.,0xffce86,4.)
clouds(col,7,239,distance=138,offset=34.,alt=-2.7,power=2.63)
town=coll("城");dockside(town,N);skyline(town,N);fleets(town,N);misting([town],74.,0xffcb8e,.88,9)
bridge(col,N,False,1)
walkers(col,N)
ship=Junk(col,(.154,-4.69,.0),-.207).draw(True,True,True)
ship.moveMast(1,79.)
flow(col,N,center=(0,15,0),length=197.)
area(col,"回照",(0,-17,14),(0,0,2.9),21.,4427.,0xffd8ae)
lensgold(col,N,(-3.9,-7,.01),9.71,28,630,d=1.18)
for f,t,u,e in every_frame(N):
 setcam(c,(4.*e,-33-8*e,10.6-2.7*e),(0.,0.,3.36+2.7*e),46.4-20*e,None,0,.0);camkey(c,f)
record(S,3)

