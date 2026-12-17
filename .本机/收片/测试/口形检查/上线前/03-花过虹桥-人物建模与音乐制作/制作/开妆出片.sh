#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../成片 ../测试
# 定妆展示保留头尾表情，适合与其他片段连剪。
ffmpeg -nostdin -y -v error -framerate 24 -start_number 1 -threads 2 -i '../帧/金线/%05d.png' -i ../配乐/金线开妆.wav -map 0:v -map 1:a -filter_threads 2 -vf scale=in_range=full:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p -preset medium -threads 4 -c:v libx264 -crf 14.0 -maxrate 38M -bufsize 52M -profile:v high -level:v 4.1 -g 24 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -metadata title="金线开妆 · 花过虹桥" -c:a aac -b:a 288k -ar 48000 -movflags +faststart ../测试/金线待验.mp4
python3 - <<'PY'
from finalcut import inspectfilm,T,OUT
p=T/'金线待验.mp4'
inspectfilm(p,144,(1080,1920))
p.replace(OUT/'花娘-金线开妆.mp4')
PY

