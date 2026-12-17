"""逐镜竖构图。改变相机的有效底片宽度与移轴，保留原机位的焦点和运动模糊。
只在内存里重调摄影机，从原始三维场景直接出 1080×1920。坐标为横幅监看画面的归一化坐标。
"""
import os,sys,math,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from score import cuts,H

# 横幅监看器的水平中心、垂直中心、拍摄窗口的水平视场比例
keys={
 1:[(.261,.411,.433),(.257,.414,.469),(.261,.428,.493)],
 2:[(.417,.483,.441),(.568,.473,.475),(.521,.492,.501)],
 3:[(.522,.511,.475),(.493,.497,.481),(.5,.494,.461)],
 4:[(.466,.522,.442),(.495,.518,.434),(.463,.505,.423)],
 5:[(.431,.482,.458),(.495,.491,.447),(.564,.448,.39)],
 6:[(.592,.507,.49),(.511,.442,.47),(.533,.494,.446)],
 7:[(.505,.456,.452),(.492,.565,.462),(.499,.556,.483)],
 8:[(.54,.51,.591),(.541,.536,.628),(.408,.52,.542)],
 9:[(.534,.535,.54),(.498,.43,.508),(.504,.375,.491)],
 10:[(.594,.627,.53),(.535,.57,.506),(.484,.534,.477)],
 11:[(.477,.466,.42),(.411,.497,.429),(.457,.481,.453)],
 12:[(.428,.366,.414),(.506,.473,.402),(.531,.479,.431)],
 13:[(.435,.463,.45),(.362,.468,.457),(.288,.471,.456)],
 14:[(.455,.443,.46),(.453,.489,.425),(.641,.494,.448)],
 15:[(.477,.487,.432),(.511,.493,.437),(.446,.493,.425)],
 16:[(.504,.546,.495),(.559,.527,.494),(.532,.531,.511)],
 17:[(.474,.519,.482),(.466,.497,.424),(.5,.501,.427)],
 18:[(.536,.49,.459),(.518,.483,.468),(.579,.44,.457)],
 19:[(.473,.492,.482),(.521,.539,.454),(.49,.503,.528)],
 20:[(.489,.475,.438),(.492,.482,.538),(.496,.464,.577),(.486,.498,.512),(.489,.498,.435)],
 21:[(.461,.552,.458),(.468,.493,.447),(.495,.478,.431)],
 22:[(.505,.478,.443),(.533,.527,.512),(.532,.491,.526)],
 23:[(.547,.571,.546),(.553,.492,.452),(.671,.505,.497)],
 24:[(.278,.457,.42),(.319,.495,.442),(.373,.466,.44)],
 25:[(.504,.477,.488),(.462,.453,.495),(.469,.482,.484)],
 26:[(.557,.48,.481),(.553,.48,.474),(.496,.454,.517),(.644,.47,.613),(.611,.47,.578)],
 27:[(.514,.565,.441),(.469,.497,.514),(.468,.522,.605)]
}
def sizeat(cues,t):
 # 在相邻构图之间平滑衔接视线。统一的插值法保证竖拍时镜头不会跳切。
 n=len(cues)-1
 u=min(1.,max(0.,t))*n
 i=min(n-1,int(u));f=u-i
 z=[]
 for j in range(3):
  a,b,c,d=[cues[max(0,min(n,k))][j] for k in range(i-1,i+3)]
  z.append(b+.5*f*(c-a+f*(2.*a-5.*b+4.*c-d+f*(-a+3.*b-3.*c+d))))
 return z
def camera(scene,key):
 d=scene.camera.data;old=d.sensor_width
 d.sensor_fit='HORIZONTAL';r=scene.render
 r.resolution_x=1080;r.resolution_y=1920
 for frame in range(1,cuts[key]['frames']+1):
  t=(frame-1.)/(cuts[key]['frames']-1.)
  cx,cy,span=sizeat(keys[key],t)
  d.sensor_width=old*span
  d.shift_x=(cx-.5)/span;d.shift_y=(.5-cy)*.5625/span
  for attr in ('sensor_width','shift_x','shift_y'):d.keyframe_insert(data_path=attr,frame=frame)
 scene.frame_set(1);scene['画幅']='竖屏 · 9∶16'
 scene.render.filepath='//竖拍/'+cuts[key]['slug']+'-'
def plan():
 order=[17,18,19,20,21,22,23,24,25,26,27,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16]
 src={x['key']:x for x in json.loads((H/'镜头'/'出图队列.json').read_text())}
 queue=[]
 for k in order:
  row=src[k].copy()
  row['upright']=True
  row['folder']='竖帧/'+cuts[k]['slug']
  row['compression']=55
  row['samples']=max(12,round(row['samples']*.93))
  row['min_samples']=max(4,round(row['samples']*.4))
  queue.append(row)
 for fname,jobs in [('竖幅队列',queue),('副歌竖幅',queue[:11]),('主歌竖幅',queue[11:])]:
  (H/'镜头'/(fname+'.json')).write_text(json.dumps(jobs,ensure_ascii=False,indent=1))
def tryout(args):
 import bpy
 from render import draw
 for i in args:
  x=cuts[i];n=x['frames']
  if os.getenv('SAVE_CAMERAS'):
   bpy.ops.wm.open_mainfile(filepath=str(H/x['scene']),load_ui=False,use_scripts=False)
   camera(bpy.context.scene,i)
   sub=H/'竖拍镜头';sub.mkdir(exist_ok=True)
   bpy.context.preferences.filepaths.save_version=0
   bpy.ops.wm.save_as_mainfile(filepath=str(sub/(x['slug']+'.blend')),compress=True,relative_remap=False)
   continue
  wh=os.getenv('PRESET','竖构图')
  job={'scene':x['scene'],'key':i,'upright':True,'gpu':False,
   'folder':'测试/'+wh+'/'+x['slug'],'frames':[1,round(n/2.),n],
   'scale':int(os.getenv('PREVIEW','19')),'samples':int(os.getenv('TEST_SPP','3')),'min_samples':2,'compression':15}
  if os.getenv('TWIN'):job['frames']=[1,round(n*.23),round(n*.5),round(n*.77),n]
  if os.getenv('FRAMES'):job['frames']=list(map(int,os.environ['FRAMES'].split(',')))
  draw(job)
if __name__=='__main__':
 if '--' not in sys.argv:plan()
 else:
  v=sys.argv[sys.argv.index('--')+1]
  tryout(range(1,28) if v=='all' else [int(k) for k in v.split(',')])

