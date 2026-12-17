#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"/../制作
python3 finalcut.py --single
python3 audit.py ../成片/花过虹桥.mp4
THREADS=3 bash batch.sh editing.py
python3 finalcut.py --vertical --from-frame 1224 --single --name 花过虹桥-竖屏副歌
python3 audit.py ../成片/花过虹桥-竖屏副歌.mp4 1224 2160
python3 mediaaudit.py --ready
echo "两条成片已更新 $(date)"

