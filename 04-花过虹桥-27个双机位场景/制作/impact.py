"""一瓣落水，昼夜从涟漪中换景。"""
from pathlib import Path
import sys;sys.path.insert(0,str(Path(__file__).resolve().parent))
from festival import *
def surface(col,N,when):
 mat0=watertone(False,True,True)
 q=Batch('卷开的波面',mat0,XYZ,None,col)
 n=267;m=263
 x,y=np.meshgrid(np.linspace(-1.,1.,n+1),np.linspace(-1.,1.,m+1))
 x*=.487+.963*np.abs(x)**2.
 y*=(.464+np.where(y<0.,.927,2.93)*np.abs(y)**2.23)
 co=np.stack([x.ravel(),y.ravel(),np.zeros((n+1)*(m+1))],axis=1).astype('f')
 x,y=co[:,0],co[:,1];d=np.sqrt(x*x+y*y)+.000001
 q.x=[tuple(t) for t in co]
 for j in range(m):
  b=(n+1)*j
  q.faces.extend((u,u+1,u+n+2,u+n+1) for u in range(b,b+n))
 obj=q.done();obj.shape_key_add(name='静水')
 ks=[]
 for idx,(k,b,w,coef) in enumerate([(86.,66.,13.1,.000821),(109.,-48.,14.72,.000382),(16.,27.,6.11,.00123),(107.,32.,12.8,.000247)]):
  phase=x*k+y*b+.231*np.cos(18.*x+10*y-.021*k)
  for j in range(2):
   key=obj.shape_key_add(name='余波'+str(idx+1)+('甲' if j else '乙'),from_mix=False)
   key.slider_min=-1.
   p=co.copy();p[:,2]=coef*np.sin(phase+j*1.570796)
   key.data.foreach_set('co',p.flatten())
   for f in sorted(set(range(1,N+1,2))|{N}):
    key.value=cos(j*pi*.5+f/24.*w*.414);kf(key,'value',f)
 # 每半帧采样向外传播的水波。用较长的波长，减少小面积倒影的频闪。
 for half in range(2*when,2*N+2):
  f=half*.5
  age=(f-when)/24.
  edge=d-.315*age-.0074
  val=np.exp(-np.abs(edge+.019)*10.)*np.minimum(1.,d*86.)*np.exp(-1.314*age)
  t0=.0101*val*np.cos(88.7*edge+.231*np.cos(3.*y))*np.exp(-np.maximum(0.,edge)*29.)
  t0*=np.clip((d-.021)/.022,.0,1.)
  t0-=.0034*np.exp(-1271.*d*d)*np.exp(-5.78*age)
  p=co.copy();p[:,2]=t0.astype('f')
  key=obj.shape_key_add(name='入水 · %04.1f'%f,from_mix=False)
  key.data.foreach_set('co',p.flatten())
  for fr,k in [(f-.5,.0),(f,1.),(f+.5,.0)]:key.value=k;kf(key,'value',fr)
 return obj
def gleaming(col,N,when):
 r=random.Random(671);rr=r.uniform
 for j in range(4):
  q=Batch('水面 · 碎金',lightmat('烛火 · 点金'+str(j),strength=[5.763,4.36,7.041,4.81][j],dye=True),XYZ,None,col)
  for k in range(211):
   a=rr(.0,TAU)
   t=rr(.782,1.089)
   tone=V(hexv(r.choice([0xff6f1d,0xffdd86,0xffb551,0xffe7c4])))*rr(.134,1.944)
   f=rr(.0011,.012)
   q.glob((t*cos(a),t*sin(a),rr(-.034,.014)),(f,.691*f,.804*f),6,4,col=tone)
  ob=vis(q.done())
  for f,t,u,e in every_frame(N):
   dt=(f-when-4*j)/24.
   amp=sm(.0,.206,dt)*sm(1.711,1.07,dt)
   sc=.317*max(.001,dt)+.001
   go(ob,f,(.0,.0,.0021-(1.-amp)*.026),(.0,.0,dt*.053),(sc,sc,.014+amp*sc))
def lights(col,N,when):
 env(0x9bd7dc,.264)
 bg=globalsc().world.node_tree.nodes['Background']
 sun0=sun(col,'落日',(-.4,.891,.268),3.214,0xffa342,5.119)
 light1=area(col,'赤金天光',(-.241,.613,.711),(.0,.0,.0),.381,7.341,0xffc281,.467)
 light2=area(col,'蓝月',(.193,-.091,.57),(.0,.0,.0),.746,4.1,0x4396ff)
 light3=area(col,'绢灯照水',(-.196,.617,.526),(.0,.0,.0),.322,2.784,0xff832b,.524)
 light4=area(col,'灯影',(.429,.221,.377),(.0,.0,.0),.133,1.391,0xf94817,.822)
 light5=area(col,'照花',(-.126,-.117,.253),(.0,.0,.0),.262,1.181,0xff926e)
 for f,t,u,e in every_frame(N):
  a=sm(when-4,when+16,f)
  for l,start,end in [(sun0,3.36,0.),(light1,5.426,.036),(light2,.264,5.42),(light3,.22,3.276),(light4,.0,2.741),(light5,.719,.816)]:
   l.data.energy=mix(start,end,a);kf(l.data,'energy',f)
  bg.inputs['Color'].default_value=(*V(hexv(0x89b5be)).lerp(V(hexv(0x1444a7)),a),1.);kf(bg.inputs['Color'],'default_value',f)
  bg.inputs['Strength'].default_value=mix(.763,.319,a);kf(bg.inputs['Strength'],'default_value',f)
 # 夜市映在水中
 rng=random.Random(532)
 fire=Batch('倒影 · 金灯',lightmat('烛火 · 河岸的倒影',strength=6.411,dye=True),XYZ,None,col)
 for j in range(86):
  x=rng.uniform(-2.46,2.72);y=rng.uniform(.81,3.381)
  z=rng.uniform(.244,1.457)+.21*cos(4*x)
  d=rng.uniform(.029,.165)
  fire.glob((x,y,z),(d,d,d*1.31),13,7,col=rng.choice([0xe64513,0xff7033,0xffce79,0xec521a,0xffcc44]))
 vis(fire.done())
 lightcage(col,(-.386,1.674,.731),.271,0,.751,N=N,seed=547,power=4.19,fine=False)
 lightcage(col,(.817,2.41,.769),.237,0,.682,N=N,seed=291,power=3.728,fine=False)
def fallen(q,s):
 red=V(hexv(0xa50b23));salmon=V(hexv(0xe94d41));honey=V(hexv(0xffb078))
 def petal(u,v):
  t=2.*u-1.;y=2.*v-1.
  k=.115+.769*max(0.,sin(pi*v**1.436))**.526
  x=t*k+.116*y
  yc=y-(.111*t*t+.162*g(t/.196))*v**3+.03*cos(t*11.+1.)*v**6+.011*cos(t*23.-v)
  vein=(t+.013*cos(t*12-4*v)+.006*sin(12*v+6*t))
  grain=.069*cos(vein*61.)+.051*cos(vein*147.+1.74*v)+.029*sin(235*t)
  wr=.41+.59*max(.0,sin(pi*v))**.63
  z=.28*x*x+.24*y*y-.095*x+.116*x*y+.035*cos(11*x-2.*v)*v**3+.088*cos(y*4.)*x
  z+=(.033*t*t*grain+.027*grain+.011*cos(31*vein))*wr
  hue=red.lerp(salmon,sm(.03,.78,v)).lerp(honey,.793*sm(.691,1.,v)*(.664+.236*cos(t*7.41))+.073*t*t)
  return V((x,yc,z))*s,None,hue*(.761+grain+.139*sm(.411,.663,v)+.02*cos(6*t))*(1.+.113*abs(t)**3)
 q.grid(petal,132,45)
def shoot(i=20):
 S,N,col,cam=shotsetup(i);when=24
 water=surface(col,N,when);lights(col,N,when)
 gleaming(col,N,when)
 splash(col,N,(.0,.0,.001),seed=61,n=17,strength=.038,emit=.109,start=(when-1.5)/24.,stop=(when+.224)/24.)
 spray=bpy.data.materials['水滴 · 逆光'].node_tree.nodes['Principled BSDF']
 spray.inputs['IOR'].default_value=1.332
 spray.inputs['Transmission Weight'].default_value=.916
 spray.inputs['Roughness'].default_value=.0411
 lensgold(col,N,(-.061,.026,.0),.961,1.61,n=278,d=.055,power=3.141,tone=0xffc859)
 q=Batch('离枝 · 一瓣',paint('海棠 · 红',.394,.27,shine=.12,velvet=.14,emit=.068),XYZ,None,col)
 fallen(q,.0317);petal=q.done(1)
 drifting(col,N,41,((-.511,-.077,.003),(.463,.54,.318)),116,(.037,.012,.17),0xff9926,.064,.0011,5.511)
 for f,t,u,e in every_frame(N):
  dt=(f-when)/24.;s=sm(1.,when,f)
  height=.221*max(0.,-dt)+.071*max(.0,-dt)**2
  a=max(.0,dt)
  loc=V((-.063*max(.0,-dt)+.034*sin(8.62*dt)*max(.0,-dt)+.013*a,-.033*max(.0,-dt)+.018*a,.00228+height+.000941*sin(9.*dt)))
  rx=1.213*(1-s)-.094*cos(11.47*dt)*exp(-a*1.1);ry=3.843*(1.-s)+.147*sin(11.114*dt)*exp(-1.32*a);rz=.34+2.486*(1-s)+.51*a
  go(petal,f,loc,(rx,ry,rz))
  drift=sm(when-1.,N-3.,f)
  bearing=-.671+.811*e
  distance=.327-.108*s+.364*drift
  y=1.02-.367*s-.481*drift+.044*sin(t)
  eye=loc+V((sin(bearing)*cos(y),-cos(bearing)*cos(y),sin(y)))*distance
  target=loc+Y*(.037*drift)+Z*.067*drift**3
  setcam(cam,eye,target,68.214-21.*drift,loc,7.612-4.14*drift,-14.467+15.271*e)
  camkey(cam,f)
 record(S,i)
if __name__=='__main__':anyshot(shoot)

