#!/bin/bash
# rangecat.sh URL TOTAL [START] [END] : stream bytes START..END (default all) to stdout in bounded 32MB ranges (Drive blocks open ranges on quota)
U="$1"; T="$2"; S="${3:-0}"; E="${4:-$((T-1))}"; C=2097152
while [ "$S" -le "$E" ]; do
  B=$((S+C-1)); [ "$B" -gt "$E" ] && B=$E
  for k in $(seq 1 100000); do
    if curl -sfL --max-time 300 -r "$S-$B" "$U" -o /tmp/claude-0/v2/c8/bin/chunk.part && [ "$(stat -c %s /tmp/claude-0/v2/c8/bin/chunk.part)" -eq $((B-S+1)) ]; then break; fi
    echo "retry $S" >&2; sleep $((k<4 ? k*5 : 60))
  done
  cat /tmp/claude-0/v2/c8/bin/chunk.part; S=$((B+1))
done
