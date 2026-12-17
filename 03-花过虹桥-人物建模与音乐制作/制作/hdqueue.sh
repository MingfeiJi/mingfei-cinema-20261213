#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
# 前一条定妆镜头没有完成时，不挤占显存。没有该任务时可直接运行出图队列。
if test -n "${AFTER_PID:-}" ; then
  if kill -0 "$AFTER_PID" 2>/dev/null ; then caffeinate -i -w "$AFTER_PID"; fi
fi
export THREADS="${THREADS:-5}"
bash batch.sh queuefilm.py "${1:-出图队列.json}"
