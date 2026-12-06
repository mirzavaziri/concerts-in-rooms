#!/bin/bash
# master queue v2 (replaces queue3.sh at ~13:05 on 2026-12-06). One heavy job at a time, low priority.
W=/root/research/musicians/work; R=/root/research/musicians/runs; KS=/root/research/musicians/tools/kissat/build/kissat
cd $W
log(){ echo "$*" >> $R/STATUS.md; }
best(){ B=48; for f in $R/sym/k8_n*.check $R/s8_n*.check; do [ -f $f ] || continue
  grep -q "verify=(True\|verified=True" $f || continue
  n=$(basename $f | grep -o '_n[0-9][0-9]*' | head -1 | tr -d _n); [ "$n" -gt $B ] && B=$n; done; echo $B; }
while pgrep -f "symdrive.sh 8" >/dev/null; do sleep 30; done
log "queue5 started $(date -Is), best k=8 so far $(best)"
# 1. more invariant k=8 searches (lower bounds only), 4 h per N
for P in 1,0,3,2,5,4,6,7  1,2,3,0,5,4,7,6  1,0,3,2,4,5,6,7  1,2,0,4,5,3,6,7  1,0,2,3,4,5,6,7; do
  ./symdrive.sh 8 $(( $(best) + 1 )) 14400 $P
done
# 2. general model, layers 3,4,5 (lower bounds only), 6 h per N
./drive.sh 8 $(( $(best) + 1 )) 21600 --layers 3,4,5
# 3. full candidate set, 12 h
./drive.sh 8 $(( $(best) + 1 )) 43200
# 4. extra evidence for h(7): plain sat_h encoding, NO lex-leader, N=22, 6 h
python3 sat_h.py gen 7 22 $R/h7_n22.cnf > /dev/null
./run.sh h7_n22_plain 21600 $KS $R/h7_n22.cnf
log "| h7_n22_plain | sat_h.py gen 7 22 (no lex-leader); kissat | $(grep -o 'rc=[0-9]* wall=[0-9]*s' $R/h7_n22_plain.meta) |  |"
log "queue5 finished $(date -Is)"
