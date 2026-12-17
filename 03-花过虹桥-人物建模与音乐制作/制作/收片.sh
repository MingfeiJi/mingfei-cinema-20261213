#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"/..
ffmpeg -hide_banner -nostats -y -framerate 24 -start_number 1 -i 帧/花娘/%05d.png -ss 0.38 -t 7.0 -i 配乐/花过虹桥-人声与伴奏.wav -map 0:v -map 1:a -vf "scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p" -af "afade=t=in:d=0.15,afade=t=out:st=6.27:d=0.73,volume=-2dB" -c:a aac -ar 48000 -b:a 256k -c:v libx264 -crf 14 -preset fast -threads 5 -t 7 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart 成片/花娘-转身赠花.mp4
