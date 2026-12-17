"""把汴河人物在同一组静态 UV 上采样为顶点色，三档精度共享脸型和骨架。"""
from pathlib import Path
import os,sys,base64,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lens import *
BANK=H/'汴河一日'/'lib'/'clothes.js'
CACHE={}
def read_pts(arr,k,channels,dtype=np.float32):
 buf=np.empty(len(arr)*channels,dtype)
 arr.foreach_get(k,buf)
 return buf.reshape(-1,channels)
def colors(me,idx):
 n=len(me.vertices);m=me.materials[0]
 src=m.get('source',0)
 base=np.array(list(m.get('ink',[1.0]*3)),np.float32)
 def layer(name):return read_pts(me.attributes[name].data,'value',1)
 def layercolor(name):return read_pts(me.color_attributes[name].data,'color',4)[:,:3]
 c=np.broadcast_to(base,(n,3)).copy()
 if src and me.uv_layers.get('正面'):
  if src not in CACHE:
   img=ref(src);W,H=img.size
   v=np.empty(W*H*4,np.float32);img.pixels.foreach_get(v);x=v.reshape(H,W,4)[:,:,:3]
   CACHE[src]=np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)
  pix=CACHE[src];H,W=pix.shape[:2]
  ind=read_pts(me.loops,'vertex_index',1,np.int32).flatten()
  def tex(name):
   v=read_pts(me.uv_layers[name].data,'uv',2)
   xy=np.zeros((n,2),np.float32);xy[ind]=v
   xy=xy*np.array((W,H))-.5;xy=np.clip(xy,[0.,0.],[W-1.01,H-1.01])
   f=xy.astype(np.int32);x=f[:,0];y=f[:,1];d=xy-f;u=d[:,0:1];w=d[:,1:]
   return (pix[y,x]*(1-u)+pix[y,x+1]*u)*(1-w)+(pix[y+1,x]*(1-u)+pix[y+1,x+1]*u)*w
  c=tex('正面')
  if me.uv_layers.get('侧面'):
   w=layer('转面');c=c*(1-w)+tex('侧面')*w
 if '釉色' in me.color_attributes:
  x=layercolor('釉色')
  c=c*x if src else x
 c=c*m.get('gain',1.)
 if '颌下' in me.attributes:
  w=layer('颌下');c=c*(1-w)+np.array(hexv([0xbf8467,0xb48468,0xac7355,0x925438][idx]))*w
 if '眼周' in me.attributes:
  w=layer('眼周');c=c*(1-w)+layercolor('眼睑')*w
 c=np.clip(c,.000013,1)
 return np.where(c<.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def attrname(o):
 name=o.name
 if '眼神光' in name:return 20
 if '虹膜' in name:return 19
 if '球结膜' in name:return 18
 if any(k in name for k in ['发式','发丝','鬓角']):return 17
 if any(k in name for k in ['绢瓣','花蕊','耳坠','金钩','绣花','饰物','玉璧','簪花','花簪','玉簪','米珠']):return 21
 if o.data.materials[0].get('kind')==2:return 4
 if any(k in name for k in ['襦','裙','布','领','襟','袖','缘']):return 22
 return 3
def getpos(o,relative,posed=False):
 m=np.asarray(o.matrix_world)
 me=o.data;v=read_pts(me.vertices,'co',3)
 if posed and me.shape_keys:
  orig=v.copy()
  for key in list(me.shape_keys.key_blocks)[1:]:
   if key.value>.0001:v+=(read_pts(key.data,'co',3)-orig)*key.value
 vxyz=v@m[:3,:3].T+m[:3,3];vxyz[:,2]-=relative
 return vxyz[:,[0,2,1]]*np.array([1.,1.,-1.])
def geoset(p,parts,relative,body=0):
 out=[]
 if body:
  a=p.gown.arms[-1];l=p.gown.arms[1];a.pose((.945,.045,0),-.06,.045);l.pose((.843,0.,0.));bpy.context.view_layer.update()
  gathered={o:getpos(o,relative,True) for o in parts}
  a.pose((.021,.96,.016),-.207,.049);l.pose((.493,.293,0.));bpy.context.view_layer.update()
  raised={o:getpos(o,relative,True) for o in parts}
  a.pose((0.,.062,.929),-.188,.039);l.pose((.33,0.,0.));bpy.context.view_layer.update()
  offered={o:getpos(o,relative,True) for o in parts}
 for o in parts:
  me=o.data
  if not me.polygons:continue
  me.calc_loop_triangles()
  tag=attrname(o)
  nm=o.name
  rot=np.asarray(o.matrix_world)[:3,:3].T
  vec=read_pts(me.vertices,'normal',3)@rot
  vec=vec[:,[0,2,1]]*np.array([1.,1.,-1.])
  c=colors(me,p.index)
  if tag==18:c=np.minimum(1,c*1.24)
  if tag==20:c=np.minimum(1,c*1.53)
  if tag==17:c*=1.16
  if tag==22:c*=1.077
  if body:
   pts=gathered[o];d0=raised[o]-pts;d1=offered[o]-pts
  else:
   pts=getpos(o,relative)
   def shift(key):
    if not me.shape_keys or key not in me.shape_keys.key_blocks:return np.zeros_like(pts)
    delta=(read_pts(me.shape_keys.key_blocks[key].data,'co',3)-read_pts(me.vertices,'co',3))@rot
    return delta[:,[0,2,1]]*np.array([1.,1.,-1.])
   d0=shift('眨眼');d1=shift('启唇')
   pts+=shift('含笑')*.38
  f=read_pts(me.loop_triangles,'vertices',3,np.int32)
  out.append((nm,tag,np.hstack([pts,vec,c,d0,d1]),f))
 return out
def mash(objects,lod,body=False):
 verts=[];codes=[];faces=[];n=0
 for nm,tag,data,tr in objects:
  detail=any(x in nm for x in ['睫毛','泪阜','眼神光','虹膜','球结膜'])
  if any(x in nm for x in ['梳理发丝','鬓角绒发']) and lod!=0:continue
  if '梳理发丝' in nm:continue
  if lod>=1 and ('睫毛' in nm or '绣线' in nm or '细蕊' in nm or '缝线' in nm):continue
  if lod>1 and any(x in nm for x in ['金钩','坠托','泪阜','金钗','圆珠','簪花 · 金','绣花','扣袢','眼神光','乳钉']):continue
  base=[.0023,.005,.013][lod] if not body else [.0041,.0097,.02][lod]
  if tag in (18,19,20) or detail:base*=[.17,.206,.27][lod]
  elif '面部连续' in nm:base*=[.68,.84,.97][lod]
  elif '耳轮' in nm or tag==21 or '簪' in nm or tag==4:base*=.52
  elif tag==17:base*=1.36
  if '鬓角' in nm:base=.00059
  if '眼神光' in nm:base*=.4
  if lod==0 and nm.startswith('花娘'):
   if '面部连续' in nm:base*=.54
   if '耳轮' in nm or '发式' in nm:base*=.52
   if '鬓角' in nm:base=.000274
   if any(piece in nm for piece in ('交领','绲边','内领','里布','缝线','襟缘','短襦')):base=.00142
   if '颈项' in nm:base=.0011
  coord=np.round(data[:,:3]/base).astype(np.int32)
  if '面部连续' in nm or detail:
   # 上下眼睑即便在远景中也不能焊在一起。
   coord=np.hstack([coord,(data[:,10:11]<-.00026).astype(np.int32)])
  un,idx=np.unique(coord,axis=0,return_inverse=True)
  idx=idx.reshape(-1);count=np.bincount(idx)
  cells=np.vstack([np.bincount(idx,weights=x) for x in data.T]).T/count[:,None]
  f=idx[tr]
  f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
  if len(f)==0:continue
  _,ai=np.unique(f,axis=0,return_index=True)
  f=f[np.sort(ai)]
  allp,k=np.unique(f.flatten(),return_inverse=True)
  cells=cells[allp];f=k.reshape(-1,3)
  cells[:,3:6]/=np.maximum(np.linalg.norm(cells[:,3:6],axis=1,keepdims=True),1e-7)
  faces.append(f+n);verts.append(cells);codes.extend([tag]*len(cells));n+=len(cells)
 V=np.vstack(verts);F=np.vstack(faces)
 # 20 字节一顶点。相机切近时保留动态眼睑和口型。
 blk=np.zeros((len(V),20),np.uint8)
 blk[:,:6]=np.round(V[:,:3]*16384).astype('<i2').view(np.uint8)
 blk[:,6:9]=np.clip(np.round(V[:,3:6]*127),-127,127).astype(np.int8).view(np.uint8)
 blk[:,9:12]=np.clip(np.round(V[:,6:9]*255),0,255).astype(np.uint8)
 blk[:,12]=np.array(codes,np.uint8)
 blk[:,13:19]=np.clip(np.round(V[:,9:15]*(290. if body else 11000.)),-127,127).astype(np.int8).view(np.uint8)
 print('LOD',lod,'verts',len(V),'tri',len(F),flush=True)
 return [len(V),base64.b64encode(blk.tobytes()+F.astype('<u2' if len(V)<=65535 else '<u4').tobytes()).decode()]
def add(bank,name,p,parts,relative,body=0):
 ge=geoset(p,parts,relative,body)
 for l in ([0,2] if body else [0,1,2]):bank[name+str(l)]=mash(ge,l,body)
def under(o,parent):
 while o:
  if o==parent:return True
  o=o.parent
 return False
def product():
 bank={}
 for i in range(4):
  print('CAST',i,flush=True);setup('市集人物 · 形态导出')
  if i==0:p=actor(0,True,fine=True)
  else:
   p=Person(i,fine=False);p.build();hair(p);gems(p)
  bpy.context.view_layer.update()
  allmesh=[o for o in bpy.data.objects if o.type=='MESH']
  head=[o for o in allmesh if under(o,p.head)]
  add(bank,'face'+str(i)+'_',p,head,p.eyeLevel-.048)
  if i==0:
   body=[o for o in allmesh if under(o,p.rig) and o not in head];hem=[o for o in allmesh if not under(o,p.rig)]
   add(bank,'body_',p,body,.894,1);add(bank,'hem_',p,hem,0.,1)
 old=(BANK.parent/'figures.js')
 src=json.loads(old.read_text().split('=',1)[1].strip().rstrip(';'))
 src={k:v for k,v in src.items() if 'head' not in k}
 target=BANK.with_suffix('.part')
 target.write_text('window.SONG_CAST='+json.dumps(bank,separators=(',',':'))+';')
 target.replace(BANK)
 if os.getenv('NO_TRIM')!='1':old.write_text('window.ACTOR_BANK='+json.dumps(src,separators=(',',':'))+';')
 print(BANK,BANK.stat().st_size,flush=True)
if __name__=='__main__':product()
