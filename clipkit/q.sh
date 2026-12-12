#!/bin/bash
# render queue: keeps at most 2 renders running; picks specs listed in /tmp/claude-0/v2/queue.txt
cd /tmp/claude-0/v2
while true; do
  n=$(pgrep -fc "python3 [^ ]*make3[.]py")
  if [ "$n" -lt 2 ] && [ -s queue.txt ]; then
    s=$(head -1 queue.txt); sed -i 1d queue.txt
    nohup python3 code/render_clear.py $s.json > r70_$s.log 2>&1 &
    echo "$(date +%T) started $s"; sleep 5
  fi
  sleep 10
done
