#!/bin/bash
set -e
clang++ -O3 -std=c++17 -fobjc-arc -framework Metal -framework AppKit -framework CoreText code/Prism.mm -o prism
