#!/bin/bash
# Clips provisionales grises para revisar el montaje antes de tener todas las tomas. Lista en out/falsos.txt
cd "$(dirname "$0")/.."; mkdir -p out; : > out/falsos.txt
python3 -c "
import json
for x in json.load(open('src/data/tomas.json')): print(x['id'], x['clip'])" | while read id d; do
  case $id in ceramica|isotopos) continue;; esac
  [ -f public/clips/$id.mp4 ] || { ffmpeg -nostdin -y -v error -f lavfi -i "color=c=0x3a4a48:s=1080x1920:r=30:d=$d" -c:v libx264 -preset ultrafast public/clips/$id.mp4; echo $id >> out/falsos.txt; }
done; wc -l out/falsos.txt
