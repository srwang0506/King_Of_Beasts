#!/bin/sh
set -eu
cd "$(dirname "$0")"
clang++ -O3 -ffast-math -std=c++17 -pthread cut.cpp -o ./cut
./cut "${1:-2}" > render.ppm
cjpeg -quality 98 -sample 1x1 -optimize -outfile '粉钻.jpg' render.ppm
rm render.ppm cut
