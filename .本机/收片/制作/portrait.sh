#!/bin/bash
set -e
cd "$(dirname "$0")"
export NOHANDS=1 SAMPLES=10 W=864 H=1024 SCALE=.464 OFFSET=-.042 SMILE=.23 ANGLES=0,38,90
STEM=portrait bash test.sh > ../测试/portrait.log 2>&1
CLAY=1 SAMPLES=6 STEM=clay bash test.sh > ../测试/clay.log 2>&1
for f in portrait clay; do
 ffmpeg -nostdin -y -loglevel error -i "../测试/${f}0.png" -i "../测试/${f}38.png" -i "../测试/${f}90.png" -filter_complex 'hstack=inputs=3' -frames:v 1 "../定妆/$f.png"
done
