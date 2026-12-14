#!/bin/bash
# flash scan inside the square: any shot shorter than 0.4 s is a bug
f=$1
ffmpeg -hide_banner -i "$f" -vf "crop=1000:1000:40:620,scale=320:-1,select='gt(scene,0.2)',showinfo" -an -f null - 2>&1 | grep -oE "pts_time:[0-9.]+" | cut -d: -f2 | awk 'NR>1 && $1-p<0.4 {printf "FLASH %.2f-%.2f\n",p,$1} {p=$1}' 
echo "scan done $f"
