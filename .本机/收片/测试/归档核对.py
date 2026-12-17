"""总片只写一份验收文件。只有看过成片、完整性核对通过以后才写定稿。"""
from 打包 import H,names,filehash,take
import csv,sys,re,json,hashlib,shutil,os,datetime,tempfile
from pathlib import Path
T=H/'测试'
E=H/'核验'
def rows(file,n=0):
 with (E/file).open(encoding='utf-8-sig',newline='') as s:r=list(csv.reader(s))
 if n:assert len(r)==1+n,(file,len(r))
 return r[1:]
def qa():
 r=rows('放映文件.csv',12)
 assert len(rows('眼神特写字幕.csv',3))==3
 assert len(rows('簪花特写字幕.csv',8))==8
 together=json.loads((E/'街角同帧.json').read_text())
 assert len(together['操作核对'])==50 and not (together['网络请求'] or together['脚本错误'])
 assert len(rows('大屏逐帧.csv',360))==360
 assert json.loads((E/'大屏成片.json').read_text())['原生画格']==360
 assert all(int(t[8])==2 and float(t[10])<0 for t in r)
 assert len({t[0] for t in r})==12
 for side in ('横屏','竖屏'):
  report=json.loads((E/('水面新片-'+side+'.json')).read_text())
  assert report['解码后音轨保持原样'] and report['文件SHA256']==filehash((H/'成片'/report['电影']).open('rb'))
  data=rows('分镜逐帧一致性-'+side+'.csv',27)
  assert sum(int(q[2]) for q in data)==2160
  assert all(int(q[4])==0 for q in data)
  base='花过虹桥'+('-竖屏' if side=='竖屏' else '')
  for k in [base,base+'-无歌词']:
   rows(k+'.csv',2160)
   m=json.loads((E/(k+'-媒体.json')).read_text())
   assert m['帧']==2160
  rows(('竖' if side=='竖屏' else '')+'帧序列.csv',2160)
 rows('花过虹桥-竖屏副歌.csv',936)
 assert min(float(x[11]) for x in rows('配解说.csv',2))>.965
 assert len(rows('场景检查.csv'))==30
 assert all(r[-1]=='通过' for r in rows('场景检查.csv'))
 assert sum(int(q[3]) for q in rows('摄影机检查.csv',27))==135
 assert all(float(q[4])==0 for q in rows('双机位比图.csv',12))
 assert float(rows('分轨与混音.csv')[0][-1])<=3
 rows('游览.csv',1170)
 rows('同机位.csv',129)
 run=json.loads((E/'转台操作.json').read_text());assert not run['错误'] and run['转台画格']==480
 for lab,file in [('离线播放','放映监看/播放核验.json'),('选镜台','选镜检查/检查.json')]:
  p=T/file
  d=json.loads(p.read_text())
  assert not d['issues'] and not d['network']
  assert len(d['tests'])>=(116 if lab=='选镜台' else 15)
  shutil.copyfile(p,E/(lab+'.json'))
 print('验收数据齐备',len(r),flush=True)
def used(a,b):
 delta=round((b.stat().st_mtime-a.stat().st_birthtime)/60)
 return ('约 %d 小时 %d 分钟'%(delta//60,delta%60)) if delta>59 else '约 %d 分钟'%delta
def create():
 film=H/'成片'
 u1=used(H/'设定'/'01-花娘-头部三视图.png',T/'明眸/修改前/成片/花娘-转身赠花.mp4')
 u2=used(T/'金线连续渲染.log',film/'花娘-金线开妆.mp4')
 prior=H/'补拍/原水面/成片'
 u3=used(T/'竖版先导.log',prior/'花过虹桥-十五秒竖屏.mp4')
 u4=used(T/'正片连续渲染.log',prior/'花过虹桥.mp4')
 u8=used(H/'补拍/测试/连续波.log',film/'花过虹桥-十五秒竖屏.mp4')
 u10=used(T/'簪花排字/lacquer.metal',T/'簪花排字/收尾.log')
 u11=used(H/'对照/街角同帧.mp4',E/'街角同帧.json')
 u9=used(T/'收字前/编译.log',T/'收字前/更新.log')
 u5=used(T/'竖屏连续渲染.log',E/'选镜台.json')
 u6=used(T/'汴河群像.log',T/'实转检查.log')
 u7=used(T/'大屏样片.log',H/'大屏'/'成片'/'花过虹桥-十五秒横屏-4K.mp4')
 md=f"""# 花过虹桥

[放 4K 先导片](成片/花过虹桥-十五秒横屏-4K.mp4)　·　[放 1080p 先导片](成片/花过虹桥-十五秒横屏.mp4)　·　[看 90 秒横屏 MV](成片/花过虹桥.mp4)　·　[看 90 秒竖屏 MV](成片/花过虹桥-竖屏.mp4)　·　[打开放映室](放映室.html)

一声卖花，天亮了。花娘把三月的花卖到黄昏，最后一枝说什么也不肯卖。船帮响过两声，她才抬起头。

## 先看哪一段

| 想看什么 | 打开 | 留意这里 |
| --- | --- | --- |
| 看清发丝和水面灯影 | [4K 大屏](成片/花过虹桥-十五秒横屏-4K.mp4) | 开场看睫毛和眼里的光。6.5 秒看月下满城的灯。播不流畅可以切回横屏预告。 |\n| 手机上一眼能看懂的预告 | [15 秒竖屏](成片/花过虹桥-十五秒竖屏.mp4) | 眼神接两声叩响，花瓣碰水后，灯市从桥下亮起来。 |
| 听副歌、看桥上桥下 | [39 秒竖屏](成片/花过虹桥-竖屏副歌.mp4) | 第 16.5 秒拉开夜景，最后的花落回画里。 |
| 看人脸从首版到成片 | [画里卖花人](成片/花娘-从首版到银幕.mp4) | 上下两栏来自同一机位的同一时刻。再看设定、素胎、上色和眼神。 |
| 看截图里的人换了什么 | [同机位逐帧对照](对照/街角.html) | 选「卖花人」或「提篮人」，并排看街角的两次游览。按 H 隐藏界面，R 从头揭开。 |\n| 看原模型 | [拖动四人转台](群像/index.html) | 拖动旋转，双击放大。选花娘后点「对照」，拖动金线比较上色与素胎。 |
| 看同一张脸怎样演 | [6 秒开妆](成片/花娘-金线开妆.mp4)　[7 秒递花](成片/花娘-转身赠花.mp4) | 注意闭眼时的上眼睑和转头时耳坠的位置。 |
| 从街上走近看 | [自由漫游](汴河一日/index.html)　[39 秒录制](汴河一日/preview.mp4) | 按 5 去花摊，拖动看侧脸，按 6 回到街景，按 3 登船。 |
| 一次看三项选题 | [从汴河到星海](成片/从汴河到星海-人物重制.mp4) | 6 秒回到花摊，17 秒听错音，约 29 秒五线谱散成星环。 |

## 正片里的四个决定

1. **沿着画中船开场。** 案上的花带出绢画。第 7 秒，船从画中的位置驶入晨光。86.5 秒后花落回卷轴。
2. **用声音连接两个人。** 14 秒开始卖花。第 42.58 和 43.63 秒两下敲船，切到花娘时先让眼睛找船，肩颈随后才转。
3. **让颜色随剧情走。** 早茶与市场偏暖，过桥时拉到夕照，花瓣触水让河面接住灯火。第 67.5 秒把灯、月亮和桥放进同一个远景。
4. **竖屏另取景。** 每个镜头都保留一台横屏和一台竖屏摄影机。放映室里互切两版正片会保留进度。建议停在 14 秒的脸、51 秒的船或 67.5 秒的灯市看构图。

## 怎样复用

- **01 看片。** 解压整个目录，用电脑浏览器打开「放映室.html」。人物转台来自四位角色的 Blender 渲染画格，每 3.75 度一张，花娘另拍一套素胎。按 1 至 4 换人物，C 换材质，H 隐藏界面，空格自动旋转。街景漫游使用 WebGL 2。
- **02 剪辑。** 在「剪辑」目录打开「选镜头.html」搜索歌词，再打开横屏或竖屏剪辑工程。时间线有 27 段无声镜头、4 条音轨和 21 条可编辑歌词。片名和调色已经烘焙在画面中。无歌词成片仍有音乐和歌声。录长版解说时可以换用「花过虹桥-环境与动作.wav」。
- **重剪《画里卖花人》。** 把 02 和 03 两个文件夹放在同一层，在 02 内运行 `python3 制作/人物特写.py`。成片会另存。`parts` 的每一行都用同一块画面截取原版和重制版。第三行最后的 19 是停在卖花人脸上的画格数。
- **交付版歌词。** 第 31 秒的「只留一枝红的」在横版移到视线前方，竖版放在发髻上方。正片在 01:13.33、短副歌在 00:22.33 的眼神特写前把「都跟你回家」收住，保留演唱尾音。03、04 的场景试片使用统一排字和演唱时值。需要重合成时，在 04 渲染好画格，回到同级的 02 运行 `python3 制作/合成交付版.py 横屏`，也可选 `竖屏` 或 `副歌`。这个命令会另存一份成片。
- **02 里的配解说底片。** 打开「剪辑 / 配解说」，两条 15 秒视频都已去掉片名、歌词和歌声，留下敲船、花落和弦音。试着在两声敲船后说第一句，花落时停一拍，等满城灯亮再接下去。旁白示例 SRT 还没配音。要换用「十五秒-桥下拟音.wav」时请先静音视频。
- **重拍 4K 先导片。** 02 与 04 整个目录并排解压，在 02 中运行 `python3 制作/大屏出片.py 看样`，先取眼神、夜景和赠花三个画格。换成 `出片` 即按原生 3840 × 2160 制作全长 15 秒。生成的画格和成片留在「大屏」下。
- **03 人物。** 在「Blender」目录打开四人转台。第 1、21、49、97 帧依次对应正面、斜侧、正侧和背面。Mac 上的 Blender 安装在应用程序目录时，可在解压目录运行 `python3 制作/重建.py 5,15`，在新目录生成卖花与回头的双机位工程。运行 `python3 制作/重建.py 人物` 则重建三个人物工程。要改 26.5 秒的人物短片，把 02 和 03 并排解压，在 03 中运行 `python3 制作/breakdown.py`。合辑和漫游另有各自的验收说明。
- **04 场景。** 打开「选镜头.html」预览 27 个场景，在 Blender 右上角切换横、竖屏。运行 `bash 制作/出片.sh 看样 22 70 竖屏` 可试渲灯市。运行 `bash 制作/出片.sh 预告 横屏` 会先生成 15 秒预告。每格从头渲染较费时，脚本会跳过已完成的编号文件。改机位后请在副本里移走要重拍的镜头缓存。

本次用 Blender 5.2.1 制作。完整编译和后期用到了 macOS、Metal、命令行编译工具、FFmpeg 和 Python 3。重新生成音乐效果还要用 NumPy 和 SciPy。压缩包附场景、音源、成片与制作脚本，工作盘的逐帧缓存和生成音乐的模型权重未放入压缩包。每个压缩包内的 SHA256SUMS.txt 可在对应目录用 `shasum -a 256 -c SHA256SUMS.txt` 核对。

## 发布与署名

[发布文案](发布/发布文案.txt)　·　[取片清单](发布/取片清单.json)　·　[横屏封面](发布/横屏封面.jpg)　·　[竖屏封面](发布/竖屏封面.jpg)　·　[副歌封面](发布/副歌封面.jpg)　·　[人物封面](发布/人物封面.jpg)

角色、唱词和故事为本片创作。虹桥、汴河与脚店取意于《清明上河图》，远山、城楼和灯市经过艺术演绎。人物参考设定、手卷、远景与题字使用 imagegen。女声与器乐由本机 [ACE-Step](https://github.com/ServeurpersoCom/acestep.cpp) 合成并进行剪辑、混音。参考影片的画面与录音没有剪入本片。

《从汴河到星海》里的《听见错音》选题由可达鸭和鸣飞共同负责。合辑用了 Alexander Holm 的 [Salamander Grand Piano v3](https://archive.org/details/SalamanderGrandPianoV3) 钢琴采样，按 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) 使用。做过裁剪、移调、编排、混响和混音。发布合辑请保留片尾和文案中的署名。

## 复核与局限

- [4K 先导片](核验/大屏成片.json)　·　[4K 逐帧与 1080p 对照](核验/大屏逐帧.csv)。两次独立渲染采用同一组镜位和相同剪点。\n- [逐文件规格、响度与画面连续性](核验/放映文件.csv)　·　[横屏逐帧](核验/花过虹桥.csv)　·　[竖屏逐帧](核验/花过虹桥-竖屏.csv)。转场和收尾淡出会引起亮度变化，自动标记只用于定位复看。
- [横屏水面补拍](核验/水面新片-横屏.json)　·　[竖屏水面补拍](核验/水面新片-竖屏.json)。花瓣刚碰到水时，倒影在相邻两帧里忽亮忽暗。加密水波的形态键，拉长波长，逐帧核对明暗后重新出片。\n- [模型场景](核验/场景检查.csv)　·　[两台摄影机](核验/摄影机检查.csv)　·　[抽帧比对](核验/双机位比图.csv)。拖动转台，从斜侧转到正侧时可检查鼻尖、眼皮和嘴角的衔接。四人转台以离散角度播放，街景近处可实时旋转。
- [横屏镜头](核验/分镜逐帧一致性-横屏.csv)　·　[竖屏镜头](核验/分镜逐帧一致性-竖屏.csv)　·　[分轨混音](核验/分轨与混音.csv)　·　[解说底片](核验/配解说.csv)。剪辑片段与无歌词版本逐帧核对，四轨从第一个采样点对齐。人声和器乐合在第一轨，不能单独调整歌手音量。
- [离线放映](核验/离线播放.json)　·　[选镜取片](核验/选镜台.json)　·　[转台操作](核验/转台操作.json)　·　[街角同帧](核验/街角同帧.json)。浏览器验证在制作机的 Chrome 完成，窄屏检查使用模拟视口。随身设备的内置预览可能不执行脚本。
- 唱词主要在开场叫卖和末段赠花做口型。再细修优先检查双唇闭合、下颌换气和手指压住花梗的位置。街市里较远的行人会重复使用造型，自由移动贴近时可能看到衣袖穿过物品。

## 轮次记录

以下为本机各段工作的起止间隔。部分渲染和检查同时进行，耗时有重叠。费用列仅记录额外付费服务。

| 轮次 | 结果 | 耗时 | 费用 | 比上次改变 |
| --- | --- | --- | --- | --- |
| 1 | 角色设定与转身试镜 | {u1} | 无额外付费 | 按三视图校正鼻唇与轮廓，增加眼睑、耳坠、头发和递花动作。 |
| 2 | 金线开妆 | {u2} | 无额外付费 | 为三维模型增加移动的材质分界，展示素胎到上妆。 |
| 3 | 竖屏先导片 | {u3} | 无额外付费 | 按两句副歌重剪，敲船后接虹桥、花瓣和月亮。 |
| 4 | 人物转台 | {u6} | 无额外付费 | 补拍四个角色和花娘素胎的 480 张角度图，可拖动查看。 |
| 5 | 横屏 MV | {u4} | 无额外付费 | 完成 27 镜及重新拍摄的叫卖表情，加入混音、字幕和无歌词版。 |
| 6 | 水面补拍 | {u8} | 无额外付费 | 把入水时的波形从每两帧一次加密到每半帧一次，横竖屏都重渲，保留原混音。 |\n| 7 | 字幕停顿 | {u9} | 无额外付费 | 「都跟你回家」在灯市淡出，尾音留到面部特写。核对[字幕和原声](核验/眼神特写字幕.csv)。 |\n| 8 | 4K 大屏先导片 | {u7} | 无额外付费 | 用 4K 机位尺寸重新渲染 360 帧，重做字形和灯光扩散。 |\n| 9 | 侧脸留白 | {u10} | 无额外付费 | 调整「只留一枝红的」的横竖位置，[检查口鼻区域](核验/簪花特写字幕.csv)。 |\n| 10 | 截图原位对照 | {u11} | 无额外付费 | 把花摊前的两次录制放入同一视频，播放和拖动都能看到同一时刻。 |\n| 11 | 竖屏 MV 和交付版 | {u5} | 无额外付费 | 用竖屏机位逐帧重拍，核对剪辑工程、素材和离线播放器。 |
"""
 import urllib.parse
 for z in re.findall(r'\]\(([^)]+)\)',md):
  if z.startswith('https://'):continue
  assert (H/urllib.parse.unquote(z)).is_file(),z
 path=H/'验收.md'
 if path.exists() and '一声卖花，天亮了。' not in path.read_text():raise RuntimeError('原有验收说明存在，需保留')
 path.write_text(md)
def update():
 qa()
 assert all((T/('已印-'+z+'.json')).is_file()for z in ('竖屏','竖屏先导','横屏','横屏先导','金线','大屏','人物篇'))
 for p in T.glob('已印-*.json'):
  for k,v in json.loads(p.read_text()).items():
   with (H/k).open('rb') as f:assert filehash(f)==v,k
 path=H/'验收.md'
 doc=path.read_text()
 assert '一声卖花，天亮了。' in doc
 from 明眸终验 import camera,validate_eyes
 camera()
 assert validate_eyes(True)==256
 assert (H/'片场/核验/摄影机检查.csv').read_bytes()==(E/'摄影机检查.csv').read_bytes()
 if '| 13 | 眼神与转台' in doc:
  assert doc.count('| 12 | 面部补拍')==doc.count('| 13 | 眼神与转台')==1
  return
 if '| 12 | 面部补拍' in doc:doc=doc.split('| 12 | 面部补拍')[0].rstrip()
 a=(T/'唇内几何.json').stat().st_mtime
 shots=json.loads((T/'唇内几何.json').read_text())
 assert len(shots)==5 and all(min(d['after'].values())>0 for row in shots.values() for d in row)
 minutes=round((datetime.datetime.now().timestamp()-a)/60)
 elapsed='约 %d 小时 %d 分钟'%(minutes//60,minutes%60) if minutes>=60 else '约 %d 分钟'%minutes
 doc=doc.rstrip()+'\n| 12 | 面部补拍 | '+elapsed+' | 无额外付费 | 收进下唇内侧的口腔壁，让口角的发音动作逐渐过渡到面颊。重拍定妆、叫卖、问价和赠花。四场戏各选一帧，分别比对单机位和双机位的横竖画面。 |\n'
 eyeElapsed=used(T/'明眸/关缓存试验.log',H/'成片/花娘-转身赠花.mp4')
 doc+='| 13 | 眼神与转台 | '+eyeElapsed+' | 无额外付费 | 关闭跨帧缓存，补拍 9 组镜头里虹膜失去颜色的 256 帧。重拍 49 张转台角度图和 7 秒赠花试镜，再检查全部 480 个角度。 |\n'
 assert doc.count('## 轮次记录')==1
 path.write_text(doc)
if __name__=='__main__':update()

