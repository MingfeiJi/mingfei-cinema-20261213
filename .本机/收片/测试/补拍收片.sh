#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"/../制作
side="${1:-横屏}"
if [[ "$side" == 横屏 ]];then
 python3 ../测试/水面抽检.py --final
 python3 ../测试/水面落版.py 画格
 python3 teaser.py
 python3 ../测试/补拍预告核对.py
 python3 finalcut.py
 python3 解说底片.py 横屏
 bash ../测试/收整片.sh 横屏
else
 python3 ../测试/水面抽检.py --final --vertical
 python3 teaser.py --vertical
 python3 ../测试/补拍预告核对.py --vertical
 python3 解说底片.py 竖屏
 python3 ../测试/查解说.py
fi
echo "补拍已同步 $side $(date)"

