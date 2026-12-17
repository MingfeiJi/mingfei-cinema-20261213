"""15 秒宣传版。重新编排两句副歌，用木头敲击开场，给片名留下一段拨弦尾音。"""
from interlude import new,ring,f,env,np,write,wav,S,F,sp
from scipy import ndimage,signal
def fifteen():
 n=S*15;t=new(n)
 for beat,p in [(1/24,-.361),(22/24,.34)]:
  f.wood(beat,.241,p,.881,1.52)
  f.wood(beat+.061,.042,-p,.82,.83)
  f.wet(beat+.014,.194,.069,-p,16)
  f.drum(beat,52.731,.217 if p<0 else .175,-p*.26,1.23)
 f.movement(.681,.851,.115,.72)
 f.movement(1.374,1.789,.163,-.91,2)
 f.movement(2.84,.864,.119,.72,1)
 f.movement(3.76,.737,.074,-.625,3)
 f.wet(4.974,.347,.089,.088,21)
 f.drop(4.996,698.,.133,.16,.292)
 f.drop(5.091,1048.,.099,-.25,.327)
 f.movement(5.731,.921,.105,-.684,4)
 f.porcelain(5.868,.051,-.318,1391.)
 f.movement(10.48,1.067,.057,.627,2)
 f.ink(12.785,.831,-.27,.047)
 f.movement(12.796,1.321,.061,-.932,1)
 f.drum(12.791,48.994,.121,.118,1.071)
 for k,(hz,ts,v) in enumerate([(146.83,12.882,.109),(293.66,12.951,.124),(440.,13.322,.067),(587.33,13.522,.045),(880.,13.694,.026)]):ring(ts,1.79,hz,v,.16*(-1)**k)
 f.bounce(f.buf,2.39,.346)
 song=wav('剪辑分轨/1-歌与器乐.wav')
 air=wav('花过虹桥-环境与动作.wav')
 # 各声轨在 0 秒对齐，音画相对位置由两个选择点决定。
 a=1189*2000;b=1464*2000
 c1=env(t,1.006,1.304)*env(t,6.48,6.338)
 c2=env(t,6.291,6.462)*env(t,14.009,13.673)
 voice=song[a:a+n]*c1[:,None]+song[b:b+n]*c2[:,None]
 crossing=env(t,5.164,5.88)
 bed=air[a:a+n]*(1.-crossing)[:,None]+air[b:b+n]*crossing[:,None]
 trail=voice*(env(t,12.901,13.477)*env(t,13.92,13.603))[:,None]
 tail=trail.copy();f.bounce(tail,2.39,.751);tail-=trail
 bridge=voice*(env(t,5.682,6.218)*env(t,6.48,6.282))[:,None]
 x=bridge.copy();f.bounce(x,1.42,.56);x-=bridge
 p=f.buf+voice+.853*bed+tail+.733*x
 p*=1.011*(env(t,0,.031)*env(t,14.99,14.124))[:,None]
 m=np.max(np.abs(p),axis=1)
 width=round(.009*S);near=ndimage.maximum_filter1d(m,size=width*3)
 ker=np.hanning(2*width+1).astype('f')
 g=np.minimum(1.,.785/np.maximum(near,1.e-9))
 p*=1.-signal.oaconvolve(1.-g,ker/ker.sum(),mode='same')[:,None]
 write(p,'花过虹桥-十五秒.wav')
if __name__=='__main__':fifteen()

