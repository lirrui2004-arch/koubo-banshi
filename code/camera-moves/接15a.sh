#!/bin/zsh
# Z1 用的人像：01 + 09 接成一段，第二段正好从 6.000 秒开始，对得上字幕
cd ${0:a:h}/clips
ffmpeg -v error -y -i 01.mp4 -i 09.mp4 -filter_complex "[0:v]fps=30,tpad=stop_mode=clone:stop_duration=0.2,trim=0:6,setpts=PTS-STARTPTS[v0];[0:a]apad,atrim=0:6,asetpts=PTS-STARTPTS[a0];[1:v]fps=30,setpts=PTS-STARTPTS[v1];[1:a]asetpts=PTS-STARTPTS[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p -c:a aac -b:a 192k 15a.mp4
