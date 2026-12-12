#!/bin/bash
# upsheet.sh OUT.png SPEC... : one row of 10 frames (every 1.5 s) per clip, for hair/hook + caption/beard checks
S=/tmp/claude-0/-home-user-Clipping-2-technically-first-repository-/fd004e73-57b9-5537-8576-9907394577c6/scratchpad
cd /tmp/claude-0/v2; out=$1; shift; ins=(); fl=""; i=0
for n in "$@"; do o=$(python3 -c "import json;print(json.load(open('$n.json'))['out'])")
  ffmpeg -loglevel error -y -i $o -vf "fps=1/1.5,scale=180:-1,tile=10x1" -frames:v 1 $S/row_$n.png; ins+=(-i $S/row_$n.png); fl="$fl[$i:v]"; i=$((i+1)); done
ffmpeg -loglevel error -y "${ins[@]}" -filter_complex "${fl}vstack=$i" $S/$out
