#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../定妆
assemble() {
  a="$1"
  z="$2"
  shift 2
  ffmpeg -nostdin -y -loglevel error -i "../测试/${a}-$1.png" -i "../测试/${a}-$2.png" -i "../测试/${a}-$3.png" -filter_complex 'hstack=inputs=3' -frames:v 1 -compression_level 6 "../定妆/$z.png"
}
for a in 花娘 茶娘 船工 罗娘 ; do
 assemble "$a-头" "$a-面部" 0 38 90
done
assemble 花娘-全身 花娘-全身 0 90 180
assemble 花娘-泥塑 花娘-泥塑 0 38 90
for a in ../定妆/*png ; do
 ffprobe -v error -show_entries stream=width,height -of compact=p=0:nk=1 "$a"
done
