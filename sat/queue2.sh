#!/bin/bash
# second queue (owner allowed multi-hour limits, 2026-12-06): starts after queue.sh has exited
W=/root/research/musicians/work; R=/root/research/musicians/runs; KS=/root/research/musicians/tools/kissat/build/kissat
cd $W
while pgrep -f "queue.sh$" >/dev/null || pgrep -f "/queue.sh" | grep -v $$ >/dev/null; do sleep 60; done
log(){ echo "$*" >> $R/STATUS.md; }
rc(){ grep -o 'rc=[0-9]*' $R/$1.meta | cut -d= -f2; }
log "queue2 started $(date -Is)"
# a) independent encoding N=22 again with 12 h if it timed out
if [ "$(rc e2/e2lex_7_22)" = 124 ]; then
  ./run.sh e2/e2lex_7_22_long 43200 $KS $R/e2/e2lex_7_22.cnf
  log "| e2lex_7_22_long | enc2.py 7 22 --lex; kissat, 12 h | $(grep -o 'rc=[0-9]* wall=[0-9]*s' $R/e2/e2lex_7_22_long.meta) |  |"
fi
# b) k=8: continue from the first N not shown SAT, layers 3,4,5 (lower bounds only), 6 h per N
N=49; while [ -f $R/s8_n$N.check ] && grep -q verified=True $R/s8_n$N.check; do N=$((N+1)); done
./drive.sh 8 $N 21600 --layers 3,4,5
# c) the same N with the full candidate set, 12 h (may give a better bound or UNSAT evidence)
M=$N; while [ -f $R/s8_n${M}___layers_3_4_5.check ] && grep -q verified=True $R/s8_n${M}___layers_3_4_5.check; do M=$((M+1)); done
[ $M -gt $N ] && ./drive.sh 8 $M 43200
log "queue2 finished $(date -Is)"
