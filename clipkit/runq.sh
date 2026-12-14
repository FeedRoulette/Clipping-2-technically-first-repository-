#!/bin/bash
# render the given specs, 2 at a time
cd "${C4:-/tmp/claude-0/v2/c4}"
run(){ python3 brief3.py specs/$1.json > out/$1.log 2>&1; echo EXIT $? >> out/$1.log; }
set -- "$@"
while [ $# -gt 0 ]; do
  run $1 & p1=$!; shift
  if [ $# -gt 0 ]; then run $1 & p2=$!; shift; fi
  wait
done
echo ALLDONE
