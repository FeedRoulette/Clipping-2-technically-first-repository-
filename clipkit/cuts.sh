#!/bin/bash
# cuts.sh SRC START END -> source times of camera cuts
ffmpeg -v info -ss $2 -to $3 -i "$1" -an -vf "scale=320:-1,select='gt(scene,0.1)',showinfo" -f null - 2>&1 | grep -o "pts_time:[0-9.]*" | awk -F: -v o=$2 '{printf "%.2f ", $2+o}'; echo
