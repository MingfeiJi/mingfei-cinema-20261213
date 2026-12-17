#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../测试 ../成片
python3 verses.py
clang++ -O3 -std=c++17 -fobjc-arc -framework Metal -framework AppKit -framework CoreText -framework ImageIO lacquer.mm -o ../测试/lacquer
