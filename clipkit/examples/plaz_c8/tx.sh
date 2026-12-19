#!/bin/bash
cd /tmp/claude-0/v2/code
V="Plaz, Steve Da Stoner, Milwaukee, Kai Cenat, IShowSpeed, Speed, Kehlani, Ludacris, Ciara, Jim Jones, Fabolous, Chuck E. Cheese, Crowley, Packers"
for n in "$@"; do
  src=/tmp/claude-0/v2/c8/src/$n.mp4; d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $src)
  CLIP_SRC=$src CLIP_VOCAB="$V" python3 tx.py $n 0 $d > /dev/null 2>&1
  python3 align.py $src /tmp/claude-0/v2/$n.words.json /tmp/claude-0/v2/c8/w2/$n.aligned.json > /tmp/claude-0/v2/c8/w2/$n.alog 2>&1
  mv /tmp/claude-0/v2/$n.words.json /tmp/claude-0/v2/c8/w2/; echo "$n aligned $?"
done
echo TXDONE
