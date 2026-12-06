#!/bin/bash
# usage: run.sh NAME TIMEOUT_SEC solver-cmd...   (runs niced, 1.5 GB cap, logs to runs/NAME.out)
NAME=$1; TO=$2; shift 2
R=/root/research/musicians/runs
echo "start $(date -Is) cmd: $*" > $R/$NAME.meta
S=$(date +%s)
( ulimit -v 1500000; exec nice -n 10 timeout $TO "$@" ) > $R/$NAME.out 2>&1
RC=$?
echo "end $(date -Is) rc=$RC wall=$(( $(date +%s)-S ))s" >> $R/$NAME.meta
