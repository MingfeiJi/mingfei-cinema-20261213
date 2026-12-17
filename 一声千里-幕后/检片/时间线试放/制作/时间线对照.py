"""逐帧抽检导出的 Blender 编辑时间线。画面对照上部和中心，避开可改字幕。声音复测全部 60 或 72 秒。"""
from pathlib import Path
import sys,subprocess as sp,numpy as np,hashlib,os,json,math
T=Path(__file__).resolve().parent;M=T.parent
nm='这一枝不卖' if '人物' in sys.argv else '第三声从哪儿来'
story=nm=='这一枝不卖'
def ff(*args):
 return sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','2','-filter_threads','1','-xerror',*list(map(str,args))])
def wave(p):
 a=np.frombuffer(ff('-i',p,'-ar','48000','-ac','2','-f','f32le','-'),dtype='<f4')
 return a.reshape(-1,2)
def grey(p,k=None):
 cap=[] if k is None else ['-ss',str(round((k-1)/24,7))]
 x=ff(*cap,'-i',p,'-vf','scale=108:192:flags=area,format=gray','-an','-frames:v','1','-f','rawvideo','-')
 return np.frombuffer(x,'u1').reshape(192,108)[:122,3:-3].astype('f')
g=json.loads((T/(nm+'-时间线.json')).read_text())
diff=[]
for k in g['复开帧序号']:
 a=grey(T/(nm+'-时间线-%04d.png'%k))
 b=grey(M/(nm+'-换配音.mp4'),k)
 val=float(abs(a-b).mean())
 diff.append(round(val,5))
 print('取样',k,round(val,4),flush=True)
g['图像上部平均灰度误差']=diff
audio=wave(T/(nm+'-时间线.wav'))
reference=wave(M/'声音'/('人物篇/人物混音.wav' if story else '讲解混音.wav'))
assert abs(len(audio)-len(reference))<=2000,(len(audio),len(reference))
n=min(len(audio),len(reference))
corr=[np.corrcoef(audio[:n,i],reference[:n,i])[0,1] for i in range(2)]
rms=[math.sqrt(np.mean((audio[:n,i]-reference[:n,i])**2)) for i in range(2)]
print('声音',len(audio),len(reference),min(corr),max(rms),flush=True)
assert max(diff)<5.0 and min(corr)>.99 and max(rms)<.006
g.update(音轨混合样本数=len(audio),左右相关系数=[float(t)for t in corr],均方根误差=rms,工程SHA256=hashlib.sha256((M/(nm+'-剪辑.blend')).read_bytes()).hexdigest())
(T/(nm+'-时间线.json')).write_text(json.dumps(g,ensure_ascii=False,indent=1))
print('声音与画面对齐',nm,flush=True)
