"""画轴、漆案、烛光、落花。片头以花瓣遮挡切进绢本，片尾回到同一张案子。"""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stage import *
def book(col):
 q=Batch('漆案 · 榆木',grain(mat('木案',0x431c0e,.34,.32,coat=.188),0x401f16),XYZ,None,col)
 for j in range(19):
  y=(j-8)*.161
  panel(q,(0.,y,-.027),(4.,.16065,.045))
 finish(q,True,.0009)
 brocade=silk(mat('装裱 · 玄碧织金锦',0x164343,.52,.28,velvet=.12),1,691)
 q=Batch('织金边',brocade,XYZ,None,col);panel(q,(0,0,-.0021),(1.543,.528,.0035));finish(q,True,.00041)
 q=Batch('汴河绢画',silk(mat('绢画 · 手卷',rough=.731,spec=.137,src=5),1,512,.34,.00029),XYZ,None,col)
 def silkpage(u,v):
  x=(u-.5)*1.32;y=(v-.5)*.44
  return (x,y,.00046+.000037*sin(x*126)+.00024*cos(26*y+13*x)*sin(49*x)+.00029*cos(x*39.+y*27)),(u,v)
 q.grid(silkpage,264,63);q.done()
 q=Batch('题签 · 金线',mat('盘金',0xd69e45,.289,.45,metal=.86),XYZ,None,col)
 for s in [-1,1]:
  for y,d in [(.221,.00068),(.2228,.00024),(.2242,.00038),(.2529,.00072),(.258,.00033)]:
   panel(q,(0,y*s,.000055),(1.438,d,.00041))
  for x,d in [(.66,.00056),(.6619,.00029),(.669,.00046),(.703,.00165),(.708,.00031)]:
   panel(q,(x*s,0,.000023),(d,.522,.00037))
 for s in [-1.,1.]:
  for j in range(53):
   cx=-.697+j*.0268
   for k in [0.,1.]:
    y=.2382*s
    def wire(u,t):
     a=TAU*u;h=.0117-.00055*t
     b=(.832+.118*cos(4*a)) if k else .64+.176*cos(4*a)
     return (cx+h*b*cos(a),y+h*b*sin(a),.00043)
    q.grid(wire,24,1,True)
 finish(q,True)
 for side in [-1,1]:
  ax=Batch('画轴 · 乌木',grain(mat('乌木轴',0x170e0a,.34,coat=.34),0x2f1511,1,1.54),XYZ,None,col)
  gilt=Batch('轴首 · 錾金',mat('盘金'),XYZ,None,col)
  mount=Batch('卷首 · 绢面',brocade,XYZ,None,col)
  pos=V((side*.737,0,.034))
  rod(mount,pos-Y*.263,pos+Y*.263,.037,None,64)
  rod(ax,pos-Y*.32,pos+Y*.32,.015,None,48)
  for s in (-1,1):
   d=pos+Y*s*.263;axis=s*Y
   revolve(ax,d,[(.015,0),(.029,0),(.03,.003),(.027,.005),(.027,.025),(.03,.03),(.028,.041),(.02,.042),(.017,.044),(.016,.052),(.01,.055),(.001,.057)],None,52,axis)
   for z,r in [(.002,.03),(.009,.0276),(.024,.0276),(.032,.03),(.044,.019)]:
    rim(gilt,d+axis*z,r,.0009,None,54,8,axis)
   for j in range(13):
    rim(gilt,pos+Y*s*.263,.019+j*.00143,.00023,None,48,5,axis)
  for b in [mount,gilt,ax]:b.done()
def candelabrum(col,p,x):
 bronze=mat('乌金 · 烛台',0x80532f,.294,.473,metal=.83)
 q=Batch('铜灯 · 雁足',bronze,XYZ,None,col)
 C=V(p);sc=x
 def body(q,points):revolve(q,C,[(a*sc,b*sc) for a,b in points],None,58)
 body(q,[(.001,0),(.047,0),(.049,.003),(.049,.009),(.047,.013),(.035,.017),(.024,.021),(.009,.034),(.011,.037),(.009,.043),(.008,.076),(.013,.088),(.014,.09),(.036,.095),(.049,.107),(.051,.112),(.049,.115),(.048,.112),(.034,.101),(.001,.101)])
 for j in range(5):rim(q,C+Z*(.033+j*.008)*sc,.01*sc,.0017*sc)
 q.done()
 q=Batch('烛心 · 蜜蜡',mat('蜡',0xad2b13,.612,skin=True),XYZ,None,col)
 body(q,[(.001,.098),(.019,.099),(.019,.182),(.016,.184),(.012,.181),(.001,.178)])
 q.done()
 flame=empty('焰 · 摇曳',None,col,C+Z*.181*sc)
 for k in [0,1]:
  q=Batch('烛火 · '+str(k),lightmat('烛焰'+str(k),[0xff7710,0xffde79][k],[25.,88.][k]),XYZ,flame,col)
  p0=V((0,0,0));revolve(q,p0,[(.0083*(1. if not k else .69)*sc*max(.022,sin(t*pi)**.54)*(1.-.72*t),(.036*t if not k else .029*t)*sc) for t in [j/17 for j in range(18)]],None,24,twist=lambda p,i,a,r,z,d:p+X*(.0036*sc*(i/17)**3))
  vis(q.done())
 return flame,bulb(col,'烛光',C+Z*.201*sc,0xffb04d,1.2*sc*sc,.011*sc)
def flowers(col):
 pet=paint('花瓣 · 绡罗',.438,.26,velvet=.076,bump=.00003,scale=1.71,emit=.026)
 pollen=paint('花蕊 · 金粉',.38,.36,shine=.06)
 green=paint('鲜叶 · 抱春',.48,.32,bump=.00018,scale=1.9)
 o=empty('折枝海棠',None,col,(-.235,-.127,.054))
 a,b,l=[Batch('海棠 · '+name,m,mm,o,col) for name,m in [('瓣',pet),('蕊',pollen),('萼',green)]]
 d=Batch('枝梗',mat('枝叶',0x5d4620,.81,bump=.00049,scale=531),mm,o,col)
 for j,(cen,normal,r,style,seed) in enumerate([((0.,0.,0.),(.25,-.75,.614),40.,0,873),((-69.,16.,-15.),(-.36,-.21,.91),36.,2,876),((-19.,55.,-21.),(-.11,-.42,.94),26.,3,879)]):
  blossom(a,b,cen,normal,r,seed,style,[2.61,1.22,.83][j])
  path=bezier([cen,(-62.,9.+17*j,-22),(-159.,-51.+6.*j,-57.),(-263.,3.-8*j,-50.)])
  d.wire(path,lambda t:1.78+1.1*t-.17*j,50,14)
  for k,e in enumerate([(71.,-4.,-34.),(19.,54.,-17.),(-71.,-34.,-23.),(24.,-52.,-44.)]):
   end=V(cen)+V(e)
   if end.z< -46:end.z=-46
   leaf(l,path(.048+k*.031),end,(.11*k,-.23,.92),13.8+j*1.3,732+k+31*j,1.27)
 for q in (a,b,l,d):q.done()
 # 露滴落在曲面的顶点，沿花瓣而非一个平面分布。
 dewm=mat('晨露',0xd9ebed,.035,.61,coat=.37)
 bs=dewm.node_tree.nodes['Principled BSDF'];bs.inputs['Transmission Weight'].default_value=.03;bs.inputs['IOR'].default_value=1.333
 bs.inputs['Base Color'].default_value=(*hexv(0x701f12),1.)
 n=dewm.node_tree.nodes;L=dewm.node_tree.links.new
 blend=n.new('ShaderNodeMixShader');blend.inputs[0].default_value=.41
 L(bs.outputs[0],blend.inputs[2]);tr=n.new('ShaderNodeBsdfTransparent');L(tr.outputs[0],blend.inputs[1])
 L(blend.outputs[0],n.get('Material Output').inputs[0])
 dew=Batch('晨露 · 透光',lightmat('晨光 · 反射',0xffe3bc,2.61),mm,o,col)
 r=random.Random(337)
 q=Batch('露珠',dewm,mm,o,col)
 for j in range(26):
  p=V(a.x[r.randint(10,min(36700,len(a.x)-1))])*1000.
  rad=r.uniform(.29,1.26)
  p+=V((.15,-.66,.535))*rad
  q.glob(p,(rad,rad,rad*.89),18,13)
  dew.glob(p+V((-.31,-.763,.53))*rad,(rad*.22,rad*.15,rad*.168),9,6)
 vis(dew.done());q.done()
 return o
def paintpath(col,N,ending=False):
 r=random.Random(382)
 dust=Batch('一笔流金',lightmat('画中金沙',0xffbd4d,4.3,dye=False),XYZ,None,col)
 # 薄金箔逐处亮起，在卷面下落。
 for j in range(1450):
  s=r.random();p=V((-.31+.63*s,-.126+.17*s+.057*sin(11.63*s-.93),.001))
  p+=V((r.gauss(0,.014),r.gauss(0,.013),.021*r.random()**2));sz=r.uniform(.00008,.00112)
  dust.glob(p,(sz,sz,.49*sz),5,3)
 o=dust.done();vis(o)
 m=dust.mat;t=m.node_tree;n=t.nodes;L=t.links.new;em=n.get('Emission')
 tex=n.new('ShaderNodeTexCoord');tex.location=(-1130,80)
 vec=n.new('ShaderNodeSeparateXYZ');vec.location=(-926,80)
 L(tex.outputs['Generated'],vec.inputs[0])
 d=n.new('ShaderNodeMath');d.operation='SUBTRACT';d.location=(-725,80);L(vec.outputs['X'],d.inputs[0])
 v=d.inputs[1]
 for f,t0 in [(1,-.27 if not ending else .93),(N*.41,.376),(N,1.32 if not ending else -.44)]:
  v.default_value=t0;v.keyframe_insert(data_path='default_value',frame=round(f))
 f=n.new('ShaderNodeMath');f.operation='ABSOLUTE';f.location=(-538,80);L(d.outputs[0],f.inputs[0])
 x=n.new('ShaderNodeMapRange');x.location=(-257,80);x.clamp=True;x.interpolation_type='SMOOTHERSTEP'
 for k,a in [('From Min',.015),('From Max',.264),('To Min',11.),('To Max',0.)]:x.inputs[k].default_value=a
 L(f.outputs[0],x.inputs[0]);L(x.outputs[0],em.inputs[1])
 # 淡出时保持原画可见
 out=n.get('Material Output');bt=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader')
 blend=n.new('ShaderNodeMath');blend.operation='MULTIPLY';blend.inputs[1].default_value=1.02;blend.use_clamp=True
 L(x.outputs[0],blend.inputs[0]);L(blend.outputs[0],mix.inputs[0]);L(bt.outputs[0],mix.inputs[1]);L(em.outputs[0],mix.inputs[2]);L(mix.outputs[0],out.inputs[0])
def shoot(i):
 S,N,col,cam=shotsetup(i)
 opening=i==1;final=i==27
 colA=coll('画卷 · 案几');book(colA)
 colB=coll('海棠 · 摇曳');o=flowers(colB)
 env(0x7797b4,.132 if opening else .243)
 F=[]
 for p,size in [((-.617,.347,0),1.04),((.642,.33,0),1.28),((.279,.51,0),.875),((-.469,.59,0),1.62)]:
  F.append(candelabrum(colA,p,size))
 if not opening:paintpath(colB,N,final)
 # 窗棂与反射
 pane=Batch('窗格',grain(mat('紫檀色'),0x271713,2),XYZ,None,colA)
 silk0=Batch('窗纱',paint('纸窗',.61,.23,emit=.32),XYZ,None,colA)
 for j in range(28):
  xx=(j-14)*.094
  panel(pane,(xx,.879,.38),(.009,.018,1.15))
  panel(silk0,(xx+.047,.91,.38),(.094,.006,1.15),0x1c4548 if j%5!=0 else 0x6b4623)
  for k in range(8):
   zz=.116*k
   panel(pane,(xx+.047,.88,zz+.073),(.094,.018,.007))
   if (k+j)%3==0:panel(pane,(xx+.047,.88,zz+.099),(.094,.018,.004))
 finish(pane,True);finish(silk0,True)
 c=Batch('映在纱上的灯火',lightmat('远灯 · 琥珀',0xff9a29,4.16),XYZ,None,colA)
 rng=random.Random(45)
 for k in range(87):
  d=rng.uniform(.001,.009);p=(rng.uniform(-.9,.75),rng.uniform(.34,.85),rng.uniform(.045,.523))
  c.glob(p,(d,d,d*1.67),8,5)
 vis(c.done())
 if opening:
  area(col,'窗上江色',(-.444,-.203,.329),(-.22,-.1,.05),.214,1.52,0x8dcdfc)
  area(col,'朱砂反光',(-.124,-.431,.197),(-.23,-.18,.09),.119,1.18,0xffcdab)
  back=area(col,'透过花瓣的日光',(-.29,-.018,.124),(-.263,-.16,.07),.091,1.39,0xff992f)
  drift=drifting(colB,N,bounds=((- .45,-.209,-.01),(-.008,.14,.22)),count=102,direction=(.034,.007,.026),sc=.00037,wind=.0051,glow=9.14)
  S.view_settings.exposure=-.54
  b=Batch('一抹窗色',paint('窗台反光',.82,.15,emit=.32),XYZ,None,colA)
  panel(b,(0,.472,.151),(2.,.004,.31),0x143e4a);finish(b,True)
  for fl,lt in F:lt.data.color=hexv(0xff983e)
  for p in bpy.data.materials:
   if '绢画 · 手卷'==p.name:
    b0=p.node_tree.nodes['Principled BSDF']
    link=b0.inputs['Base Color'].links[0];w=link.from_socket;p.node_tree.links.remove(link)
    a0=p.node_tree.nodes.new('ShaderNodeMixRGB');a0.blend_type='MULTIPLY';a0.inputs[0].default_value=.97
    a0.inputs[2].default_value=(.087,.168,.274,1)
    p.node_tree.links.new(w,a0.inputs[1]);p.node_tree.links.new(a0.outputs[0],b0.inputs['Base Color'])
 else:
  area(col,'窗上江色',(-.66,-.38,.84),(.1,.02,0),.54,6.,0x70b9f8,.761)
  area(col,'朝霞',(.27,.58,.32),(-.1,-.08,0),.36,4.23,0xff943b,.61)
  spot=bpy.data.lights.new('小窗透下的光','SPOT');spot.energy=29.6 if final else 53.;spot.color=hexv(0xffdfaa);spot.spot_size=radians(57.4);spot.spot_blend=.723;spot.shadow_soft_size=.018
  lit=bpy.data.objects.new('一道斜晖',spot);col.objects.link(lit);lit.location=(-.293,.12,.714)
  drifting(colB,N,bounds=((- .71,-.175,.014),(.49,.16,.31)),count=242,direction=(.038,.014,.028),sc=.00068,wind=.0091,glow=5.6)
  S.view_settings.exposure=-.125
 if final:
  fall=Batch('海棠 · 最后一瓣',paint('花瓣 · 绡罗'),XYZ,None,colB);petalform(fall,0,.033);blade=fall.done()
  landing=Curve([(0.,.346,.072,.402,1.15,-1.,.0),(.286,.071,-.087,.165,.12,.77,1.5),(.498,-.053,-.109,.049,-.85,-.19,3.21),(.673,.015,-.108,.0028,.041,-.05,4.04),(.816,.027,-.103,.0053,-.07,.11,4.12),(1.,.027,-.103,.004,-.09,.12,4.155)])
 for f,t,u,e in every_frame(N):
  go(o,f,angles=(.061*sin(t*3.1),-.046*cos(t*3.61),-.086*e+.014*cos(t*5.04)))
  for j,(fl,l0) in enumerate(F):
   a=sin(t*9.+2.311*j)+.41*sin(17.141*t+j*4.234)
   go(fl,f,angles=(.09*a,.106*a,.133*sin(t*9.)),resize=(1.,1.,1.-a*.065))
   l0.data.energy=1.71+.396*a;kf(l0.data,'energy',f)
  if opening:
   eye=(-.335+.199*e,-.581+.123*e,.126+.046*e)
   d=V((-.229,-.139,.061))
   side=(d-V(eye)).cross(Z).normalized()
   target=d+side*(.05-.008*e)+Z*.002
   setcam(cam,eye,target,72.-6.*e,d+V((-.019,.012,-.011))*sm(.54,0.,u),7.83,-4.+6.3*e)
   back.data.energy=.74+2.23*sm(.0,.84,u);kf(back.data,'energy',f)
  else:
   at(lit,(.073-.14*e if final else -.294+.411*e,.024*sin(u*3.),0.));kf(lit,'rotation_euler',f)
   if final:
    pos=landing(u);go(blade,f,pos[:3],pos[3:])
    eye=(.107+.054*e,-.571-.22*e,.383+.741*e)
    target=(.05-.067*e,-.075+.079*e,.112*(1.-sm(0.,.65,u)))
    focus=V(pos[:3]).lerp(V(target),.718*sm(.6,1.,u))
    setcam(cam,eye,target,63.-21.*e,focus,8.56+4.*e,3.*(1.-e))
   else:
    eye=(-.321+.345*e,-.518+.394*e,.123+.548*e)
    target=(-.218+.248*e,-.105+.111*e,.053-.05*sm(.0,.762,u))
    focus=V((-.227,-.151,.066)).lerp(V((-.018+.024*e,-.019,.0)),sm(.072,.584,u))
    setcam(cam,eye,target,53.2-15.4*e,focus,7.6+5.8*e,-3.7+3.7*e)
  camkey(cam,f)
 record(S,i)
if __name__=='__main__':anyshot(shoot)

