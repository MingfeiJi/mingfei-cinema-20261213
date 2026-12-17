"""从 04 的相机画格重做交付版字幕和后期，在 02 下另存。与片场按词尾收声的版本相比，
这里在第 23 镜的大特写前让上一句淡出，保留声音和演唱节奏。编辑现成片段也可直接开 .blend。
并排解压 02、04，先在 04 生成所选方向的画格。在 02 运行 python3 制作/合成交付版.py 横屏
可选 横屏、竖屏、副歌。需要 Mac、命令行编译工具、FFmpeg 与 Python 3。
"""
import sys,os,tempfile,shutil,subprocess as sp
from pathlib import Path
from score import H,cuts
def build(mode):
 if mode not in ('横屏','竖屏','副歌'):raise SystemExit(__doc__)
 scope='帧' if mode=='横屏' else '竖帧'
 stage=H if (H/scope/'27-花落画心').is_dir() else H.with_name('04-花过虹桥-27个双机位场景')
 src=stage/scope
 png=[src/e['slug']/('%05d.png'%f) for e in cuts.values() if mode!='副歌' or e['start']>=1224 for f in range(1,e['frames']+1)]
 missing=[p for p in png if not p.is_file()]
 if missing:raise SystemExit('还缺 %d 帧，请先在 04 渲染%s画格。第一张缺少的画格是 %s'%(len(missing),'横屏' if mode=='横屏' else '竖屏',missing[0]))
 root=Path(tempfile.mkdtemp(prefix='重合成-'+mode+'-',dir=H))
 D=root/'制作';D.mkdir()
 for f in ['score.py','finalcut.py','verses.py','build_film.sh','lacquer.mm','lacquer.metal']:
  shutil.copy2(H/'制作'/f,D/f)
 (root/scope).symlink_to(src,target_is_directory=True)
 (root/'设定').symlink_to(stage/'设定',target_is_directory=True)
 (root/'配乐').symlink_to(H/'配乐',target_is_directory=True)
 sp.run(['bash','build_film.sh'],cwd=D,check=True)
 args={'横屏':[],'竖屏':['--vertical'],'副歌':['--vertical','--from-frame','1224','--name','花过虹桥-竖屏副歌']}[mode]
 sp.run([sys.executable,'finalcut.py','--single']+args,cwd=D,check=True)
 print(root/'成片',flush=True)
if __name__=='__main__':build(sys.argv[1] if len(sys.argv)==2 else None)

