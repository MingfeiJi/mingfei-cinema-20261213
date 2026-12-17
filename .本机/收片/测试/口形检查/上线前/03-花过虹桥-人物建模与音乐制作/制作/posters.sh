#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../测试 ../发布
clang++ -O2 -std=c++17 -fobjc-arc -framework AppKit -framework CoreText -framework ImageIO titles.mm -o ../测试/titles
../测试/titles
make_slate(){
 ffmpeg -hide_banner -loglevel error -nostdin -y -threads 1 -i "../测试/过片/$1.jpg" -threads 1 -i "../测试/题签/$2.png" -filter_complex_threads 1 -filter_complex "[0:v]format=rgba[img];[img][1:v]overlay=format=rgb:shortest=1,format=yuvj444p" -q:v 1 -frames:v 1 -threads 2 "../$DEST/$3.jpg"
}
DEST=发布
if [[ "${1-}" == 'test' ]]; then
 DEST=测试/封面验证;mkdir -p "../$DEST"
else
 test -f ../竖帧/23-夜问/00041.png
 test -f ../竖帧/22-汴京月/00070.png
 test -f ../竖帧/26-送你啦/00040.png
fi
CLEAN=1 STILLS=1 LAYOUT=2 python3 sample.py 15/45
cp -f ../测试/过片/H-01110.jpg "../$DEST/放映室剧照.jpg"
CLEAN=1 STILLS=1 LAYOUT=3 python3 sample.py 23/41 26/40 22/70
make_slate H-01110 横屏 横屏封面
make_slate V-02036 竖屏 竖屏封面
make_slate V-01689 灯市 副歌封面
make_slate V-01800 人物 人物封面

