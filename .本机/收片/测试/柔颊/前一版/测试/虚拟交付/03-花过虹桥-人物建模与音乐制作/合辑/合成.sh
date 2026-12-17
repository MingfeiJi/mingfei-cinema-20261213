#!/bin/bash
set -eu
cd "$(dirname "$0")"
if ! test -f 花娘侧听.mp4 ; then
 ffmpeg -nostdin -v error -y -threads 2 -framerate 30 -start_number 1 -i '../帧/15-听见了/%05d.png' -filter_threads 1 -vf scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p -colorspace bt709 -color_trc bt709 -color_primaries bt709 -crf 11 -preset fast -threads 2 -c:v libx264 -frames:v 73 -movflags +faststart 花娘侧听.mp4
fi
mkdir -p ../成片
bash code/compile.sh
if [[ "${1-}" == "test" ]]; then
 python3 code/cut.py test
else
 python3 code/cut.py
 python3 code/finish.py
fi
