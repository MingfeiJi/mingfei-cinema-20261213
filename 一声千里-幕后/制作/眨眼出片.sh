#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p 检片
if [[ ! -f 声音/金线开妆.wav ]]; then
  mkdir -p 声音
  cp ../03-花过虹桥-人物建模与音乐制作/配乐/金线开妆.wav 声音/
fi
for i in {49..144};do test -s 帧/$(printf '%04d' $i).png; done
ffmpeg -nostdin -v error -y -framerate 24 -start_number 49 -threads 2 -i '帧/%04d.png' \
 -ss 1.057 -t 4 -i 声音/金线开妆.wav -map 0:v -map 1:a -filter_threads 2 \
 -vf scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p \
 -af 'afade=t=in:st=0:d=0.075,afade=t=out:st=3.31:d=0.69' \
 -c:v libx264 -threads 4 -crf 13 -maxrate 45M -bufsize 52M -preset medium -g 24 -profile:v high -level:v 4.1 \
 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -ar 48000 -b:a 256k \
 -metadata title='眨眼 · 花娘的金线' -t 4 -movflags +faststart '检片/试收.mp4'
ffmpeg -v error -nostdin -xerror -threads 2 -i 检片/试收.mp4 -f null -
ffprobe -v error -show_entries 'stream=codec_type,codec_name,r_frame_rate,nb_frames,width,height,duration' -of csv 检片/试收.mp4
test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 检片/试收.mp4)" = 96
mv 检片/试收.mp4 眨眼.mp4
ffmpeg -nostdin -loglevel error -y -threads 2 -i 眨眼.mp4 -vf "select='eq(n,0)+eq(n,23)+eq(n,39)+eq(n,45)+eq(n,49)+eq(n,58)+eq(n,70)+eq(n,95)',scale=246:438,tile=4x2" -frames:v 1 -q:v 2 检片/眨眼逐刻.jpg
