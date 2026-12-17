#!/bin/bash
# 花过虹桥 · 片场。运行 bash 制作/出片.sh 看样 5 59 竖屏 可从第 5 镜渲染指定帧。
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../测试 ../成片
usage(){
 cat <<'USAGE'
在片场工程的副本中运行。Mac 需安装 Blender、FFmpeg 与 Python 3。
bash 制作/出片.sh 看样 5 59 横屏      第 5 镜第 59 帧，半分辨率试光
bash 制作/出片.sh 看样 22 70 竖屏     第 22 镜第 70 帧，独立竖机位
bash 制作/出片.sh 预告 竖屏         先渲染一条十五秒预告。也可选横屏
bash 制作/出片.sh 横屏              逐格渲染并导出两份横屏成片
bash 制作/出片.sh 竖屏              逐格渲染并导出两份竖屏成片和副歌
bash 制作/出片.sh 合成 横屏          只重做字幕与后期，使用已有画格
DEVICE=cpu 可选 CPU 渲染。完整后期另需支持 Metal 的 Mac 与命令行编译工具。
连续渲染跳过已完成的编号 PNG。改完单个镜头后，先移走该镜头的旧画格再出片。原成片应另存。
USAGE
}
case "${1-}" in
 看样)
  test $# -eq 4 || { usage; exit 1; }
  arg=$(python3 - "$2" "$3" "$4" <<'PY'
import json,sys,os
from score import cuts
i=int(sys.argv[1]);x=cuts[i];f=int(sys.argv[2]);layout=sys.argv[3]
if not 1<=f<=x['frames'] or layout not in ('横屏','竖屏'):raise ValueError('检查镜号、帧数和画幅')
print(json.dumps(dict(scene=x['scene'],key=i,frames=[f],gpu=os.getenv('DEVICE')!='cpu',samples=7,min_samples=3,blur=.3,scale=50,upright=layout=='竖屏',folder='测试/试片/'+layout+'/'+x['slug']),ensure_ascii=False))
PY
 )
  bash batch.sh render.py "$arg";;
 预告)
  test $# -eq 2 || { usage; exit 1; }
  if [[ "$2" != "竖屏" && "$2" != "横屏" ]];then usage;exit 1;fi
  if [[ "$2" == "竖屏" ]];then python3 teaser.py --queue --vertical;else python3 teaser.py --queue;fi
  bash hdqueue.sh "../测试/${2}预告.json"
  bash build_film.sh
  if [[ "$2" == "竖屏" ]];then python3 teaser.py --vertical;else python3 teaser.py;fi;;
 横屏|竖屏|合成)
  if [[ "$1" == "合成" ]];then
   layout="${2-横屏}"
  else
   layout=$1
   if [[ "$layout" == "横屏" ]]; then bash hdqueue.sh 出图队列.json;else bash hdqueue.sh 竖幅队列.json;fi
  fi
  bash build_film.sh
  if [[ "$layout" == "横屏" ]]; then
    python3 finalcut.py
  elif [[ "$layout" == "竖屏" ]]; then
    python3 finalcut.py --vertical
    python3 finalcut.py --vertical --from-frame 1224 --single --name 花过虹桥-竖屏副歌
  else usage;exit 2;fi;;
 *)usage;;
esac

