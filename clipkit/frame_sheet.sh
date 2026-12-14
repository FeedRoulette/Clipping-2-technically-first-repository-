#!/bin/bash
# sheet.sh OUT.mp4 sheet.jpg t1 t2 ...
f=$1; o=$2; shift 2; i=0; rm -rf /tmp/claude-0/v2/sh_tmp; mkdir -p /tmp/claude-0/v2/sh_tmp
for t in "$@"; do ffmpeg -v error -ss $t -i $f -frames:v 1 -vf scale=360:640,drawtext=text=$t:fontcolor=red:fontsize=28:x=8:y=8 /tmp/claude-0/v2/sh_tmp/$(printf %02d $i).png; i=$((i+1)); done
ffmpeg -v error -y -pattern_type glob -i '/tmp/claude-0/v2/sh_tmp/*.png' -vf tile=${#}x1 -frames:v 1 $o
