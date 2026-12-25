#!/bin/zsh
# 渲染.sh Y1 Y2 … 片头 —— 一段接一段出正式画质 parts/<名>/out.mp4，再抽一张对照图 sheet.jpg
cd ${0:a:h}; HF=(npx --yes hyperframes@0.10.8)
for p in $@; do
  python3 build.py $p > parts_$p.txt || { echo "$p 生成失败"; continue; }
  ( cd parts/$p; rm -f out.mp4; $HF lint 2>&1 | grep -E "✗|error\(s\)" > lint.txt; $HF render --quality delivery --fps 30 -o out.mp4 > render.log 2>&1
    [ -s out.mp4 ] && ffmpeg -v error -y -ss 1.8 -i out.mp4 -vf "fps=2.5,scale=216:-1,tile=8x2" -frames:v 1 sheet.jpg
    echo "$p $(ffprobe -v error -show_entries format=duration -of csv=p=0 out.mp4) $(grep -o '[0-9]* error(s)' lint.txt)" )
done
