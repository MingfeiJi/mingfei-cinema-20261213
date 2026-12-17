"""只插入已解码并复开时间线的版本。"""
from assets import *
from roundtrip import report,digest,probe
from 分片 import doclock,rd
M=Path('/Users/temptrip/Movies/鸣飞放映室-20261213/一声千里-幕后')
C=M/'一眼汴京';wide='横屏' in sys.argv
tag='loop4'if wide else'loop'
root=M/'检片/瞳里'
if wide:root=root/'横向'
ok=rd(root/'循环复核.json')
expected=[3840,2160]if wide else[1080,1920]
assert ok['帧数']==360 and ok['原生画幅']==expected and len(ok['剪辑复开']['回读帧'])==16
assert all(i>.99 for i in ok['剪辑复开']['混合复核']['左右相关系数'])
src=C/ok['文件']
assert digest(src)==ok['SHA256']
where='一眼汴京｜15 秒循环' if wide else '为了让三束光都留在画面里'
p=Upload(tag,where)
name='一眼汴京 · 15 秒循环 · '+('横屏 4K'if wide else'手机竖屏')+'.mp4'
if not wide:p.add('<h1>一眼汴京｜15 秒循环</h1>')
p.film(src,name)
if wide:
 p.add('<p>大屏选上面的 <b>4K 横版</b>。拍到她回头时，我把灯火留在右边，镜头沿着她的目光推近。到纸灯要占满视线的时候，重新调整光轴，让它在下一镜接得上。</p>','<p><b>手机竖版</b>保留了花娘手里的花和虹桥下的水面。两版可以配同一段音乐，剪辑时可按下面的时间直接切换。</p>')
else:
 p.add('<p><b>盯住瞳孔里的红灯。</b> 第 1.75 秒，灯的倒影接上桥下升起的纸灯。第 4.83 秒，镜头拉开，才看清整座城。第 10.67 秒回到花娘。让视频再放一遍，看她这次眨眼。</p>',
 '<p>在 Blender 里，我把一座小虹桥、月亮和灯笼摆在眼睛前面。沿着角膜的弧度试了 89,040 个顶点，找到主灯能映进镜头的位置。转眼时，桥上的灯也跟着动。</p>',
 '<p>最后一帧和第一帧，取自同一条摄影机轨迹上相邻的第 104 帧和第 105 帧。歌尾留了一小段拨弦，刚好接回「轻轻一划」。</p>',
 '<p>拍摄工程、无字镜头、歌词和分轨随「一声千里-幕后」放在一起。录屏时点「一眼汴京」，按 <b>1–4</b> 切镜，<b>H</b> 收起界面，<b>R</b> 从头播放。按左右键能跨过片尾，逐帧检查眨眼的衔接。</p>')
with doclock():
 if '--dry' not in sys.argv:
  _,before=fresh('上片前-'+tag+'-'+time.strftime('%H%M%S'))
  if not wide and where in before and '一眼汴京｜15 秒循环' in before and not ftag(name,before):raise RuntimeError('标题已经落地，先复核原位置。')
 p.do()
if '--dry' not in sys.argv:
 for i in range(3):
  probe([tag])
  if rd(report).get(name,{}).get('sha256')==ok['SHA256']:break
 assert rd(report)[name]['sha256']==ok['SHA256']
 print(tag,'原件回读通过',name,flush=True)
