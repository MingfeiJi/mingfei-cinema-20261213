#!/bin/bash
set -u
cd "$(dirname "$0")"/..
log=测试/明眸
export THREADS=3
result=0
run(){
 local title="$1"
 shift
 echo "开始 $title $(date +%T)"
 for n in 1 2; do
  if nice -n 14 "$@" >>"$log/$title.log" 2>&1; then echo "完成 $title $(date +%T)";return 0;fi
  tail -7 "$log/$title.log"|cut -c1-152
 done
 echo "须复核 $title $(date +%T)"
 result=1
}
run 第二组 bash 制作/batch.sh ../测试/眼神补片.py 竖屏08:19-72 横屏08:19-72
run 补转台 bash 制作/batch.sh ../测试/新灯转台.py
run 赠花 bash 制作/batch.sh render.py 镜头/定妆渲染.json
exit $result
