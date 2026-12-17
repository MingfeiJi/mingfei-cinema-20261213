"""在大笑和长元音时让口角外面的歌唱表情跨行过渡。眼、齿、边唇、毛发不动。"""
from pathlib import Path
import bpy,sys,os,json,math,time,subprocess as sp,numpy as np
from mathutils import Vector
T=Path(__file__).resolve().parent;P=T.parent
sys.path[:0]=[str(P/'制作'),str(T)]
from loom import sm,mix,g
from 补拍 import jobs,cuts
from lens import use_gpu
from 唇内几何 import carve,depth
D=T/'柔颊';D.mkdir(exist_ok=True)
def soften(o):
 if '面部连续曲面' not in o.name or not o.data.shape_keys:return None
 if o.data.get('柔颊'):return None
 key=o.data.shape_keys.key_blocks
 if '启唇' not in key:return None
 idx=['花娘','罗娘','茶娘','船工'].index(o.name.split(' · ')[0])
 unit=[.000524,.000521,.000542,.000558][idx]
 op=key['启唇'];speak=key['圆唇'];N=len(o.data.vertices)
 rows=N//176;assert rows*176==N
 act=[];peak=0.;errors=[]
 jumps={}
 if idx==3:
  # 由中缝两侧向外各取两行。扣除左右切线，求得上下唇开口在颊侧造成的位移跳变。
  for field in (op,speak):
   for j in range(rows-95):
    vec=lambda v:field.data[(101+v)*rows+j].co-key[0].data[(101+v)*rows+j].co
    u,v,w,x=[vec(q) for q in [37,38,39,40]]
    jumps[(field.name,j)]=w-v-((v-u)+(x-w))*(.117/.363)
 for q in range(102,152):
  rowid=q-101
  front=rows-(95 if rows>250 else 51)
  for j in range(front):
   i=q*rows+j
   v=key[0].data[i].co
   y=319.+(.048-v.z)/unit
   x=v.x/unit;z=abs(x);d=-v.y/unit
   if z<34.5 or not 414.<y<468.:continue
   mid=448.-4.3*min(1.13,z/48.)**2
   down=1. if rowid>=39 else 0.
   new=mix(down,sm(-12.,12.,y-mid),sm(34.5,44.,z))
   blend=sm(34.5,43.,z)*sm(22.,9.,abs(y-mid)) if idx==3 else 1.
   if abs(new-down)<.0000001:continue
   dx=g(z/71.,(y-449.)/25.44);w0=sm(44.,18.,z)
   amp=1. if idx!=3 else .89
   jawUnder=sm(447.,491.,y)*sm(96.,37.,z)
   qy=(y-448)+4.3*(z/48.)**2
   mouth=(1.-sm(25.,68.,z))*g(qy/21.)
   def pose(a):
    raise1=sm(407,441,y)*(1.-a)
    jaw=a*(1.-.5*sm(480,525,y))
    def coord(x,D,Y):return Vector((x*unit,-D*unit,.048+(319-Y)*unit))
    return (coord(x-.012*x*dx,d-(1.58*jaw-.324*raise1)*dx-1.87*jawUnder,y+amp*(-3.761*w0*raise1+(13.21*w0+1.2*sm(82,34,z))*jaw+3.67*jawUnder)),
     coord(x-x*.241*mouth,d+6.11*mouth,y+(.68*a-1.19*raise1)*mouth))
   old=pose(down);neo=pose(new)
   for a,b,k in zip(old,neo,(op,speak)):
    err=(k.data[i].co-a).length
    # 船工的第一版启唇幅度与花娘不同。保留他中间的唇齿，只在颊侧平滑换为新版。
    if idx==3:
     a=k.data[i].co.copy()
     b=a+(new-down)*jumps[k.name,j]
     assert (b-a).length<.0014,(i,k.name,(b-a).length)
     err=0.
    if err>.00000015:errors.append((i,q,j,round(x,3),round(y,3),err,k.name,[(round(w*1000000,3),round(j*1000000,3)) for w,j in zip(k.data[i].co-v,a-v)]))
    peak=max(peak,(b-a).length*1000)
    k.data[i].co=b
   act.append(i)
 print('柔颊检查',o.name,'改点',len(act),'原曲线差异',len(errors),errors[:3],'最大移动',round(peak,4),flush=True)
 if errors:print('最大',max(errors,key=lambda v:v[5]),flush=True)
 assert len(act)>480 and not errors and peak<2.2
 o.data['柔颊']='嘴角外的发音形态渐变。保留闭口、眼神和中间唇缝。'
 o.data.update()
 return dict(角色=o.name,涉及顶点=len(act),移动上限毫米=peak)
def apply(k,dual=True):
 part=Path(cuts[k]['scene'])
 site=P/'片场'/part if dual else T/'正本原样'/part.name
 dst=D/('双'if dual else '单')/part.name
 dst.parent.mkdir(exist_ok=True)
 if dst.exists():return dst
 bpy.ops.wm.open_mainfile(filepath=str(site),load_ui=False,use_scripts=False)
 if not dual:
  for ob in bpy.data.objects:
   if '口腔' in ob.name:carve(ob);assert min(depth(ob).values())>0
 info=[val for ob in bpy.data.objects if (val:=soften(ob))]
 assert info
 (dst.with_suffix('.json')).write_text(json.dumps(info,ensure_ascii=False,indent=1))
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
 return dst
def test(k=26,f=28):
 a=apply(k)
 for title,src in [('新',a),('前',P/'片场'/cuts[k]['scene'])]:
  bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
  s=next(s for s in bpy.data.scenes if s.name.endswith('  ·  横屏'))
  bpy.context.window.scene=s
  r=s.render;c=s.cycles
  use_gpu(s,True);c.samples=19;c.adaptive_min_samples=8;c.use_denoising=True;c.use_animated_seed=False
  r.resolution_x,r.resolution_y=3840,2160;r.resolution_percentage=100
  r.use_persistent_data=False;r.use_motion_blur=True;r.motion_blur_shutter=.33
  s.frame_set(f)
  xx,yy,ux,uy=json.loads((T/('眼与口-横屏%02d.json'%k)).read_text())[str(f)]['mouth']
  X,Y=(xx+ux)*.5,1.-(yy+uy)*.5
  r.use_border=True;r.use_crop_to_border=True
  r.border_min_x=X-.10417;r.border_max_x=X+.10417
  r.border_min_y=Y-.09075;r.border_max_y=Y+.09075
  r.image_settings.file_format='PNG';r.filepath=str(D/(title+str(k)+'-'+str(f)+'.png'))
  bpy.ops.render.render(write_still=True)
if __name__=='__main__':
 if '船工'in sys.argv:apply(24,False);test(24,23)
 elif '建场'in sys.argv:
  for k in (25,5,26,24):
   apply(k,True);apply(k,False)
 else:test()
