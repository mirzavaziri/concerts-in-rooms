#!/bin/bash
# master queue (replaces queue.sh/queue2.sh, 2026-12-06 ~12:50). One heavy job at a time, low priority.
W=/root/research/musicians/work; R=/root/research/musicians/runs; KS=/root/research/musicians/tools/kissat/build/kissat
cd $W
log(){ echo "$*" >> $R/STATUS.md; }
while pgrep -f "drive.sh 8 49" >/dev/null; do sleep 30; done     # the old k=8 driver
log "queue3 started $(date -Is)"
# 1. sanity: k=7 with Z_7 invariance should reach 21 and not more (fast)
./symdrive.sh 7 19 1800 1,2,3,4,5,6,0
# 2. k=8 invariant searches from N=49 (lower bounds only), 2 h per N
for P in 1,2,3,4,5,6,7,0  1,2,3,4,5,6,0,7  1,2,3,0,5,6,7,4  1,0,3,2,5,4,7,6  2,3,4,5,6,0,1,7; do
  ./symdrive.sh 8 49 7200 $P
done
# 3. k=8 general model, layers 3,4,5 (lower bounds only), 6 h per N; start above the best known
B=48; for f in $R/sym/k8_n*.check $R/s8_n*.check; do [ -f $f ] && grep -q 'verified=True\|problems=0' $f && n=$(basename $f | grep -o '_n[0-9][0-9]*' | head -1 | tr -d _n) && [ $n -gt $B ] && B=$n; done
./drive.sh 8 $((B+1)) 21600 --layers 3,4,5
# 4. k=8 full candidate set, 12 h
B2=$B; for f in $R/s8_n*.check; do [ -f $f ] && grep -q verified=True $f && n=$(basename $f | grep -o '_n[0-9][0-9]*' | head -1 | tr -d _n) && [ $n -gt $B2 ] && B2=$n; done
./drive.sh 8 $((B2+1)) 43200
# 5. extra evidence for h(7): plain sat_h encoding, NO lex-leader, N=22, 6 h
python3 sat_h.py gen 7 22 $R/h7_n22.cnf > /dev/null
./run.sh h7_n22_plain 21600 $KS $R/h7_n22.cnf
log "| h7_n22_plain | sat_h.py gen 7 22 (no lex-leader); kissat | $(grep -o 'rc=[0-9]* wall=[0-9]*s' $R/h7_n22_plain.meta) |  |"
log "queue3 finished $(date -Is)"
