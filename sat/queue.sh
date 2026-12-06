#!/bin/bash
# sequential job queue (one heavy process at a time); each step logged in runs/
W=/root/research/musicians/work; R=/root/research/musicians/runs; KS=/root/research/musicians/tools/kissat/build/kissat
cd $W
log(){ echo "$*" >> $R/STATUS.md; }
st(){ grep -o 'rc=[0-9]* wall=[0-9]*s' $R/$1.meta; }
# 1. independent encoding, different lex order, N=22
./run.sh e2/e2lex_7_22 7200 $KS $R/e2/e2lex_7_22.cnf
log "| e2lex_7_22 | enc2.py 7 22 --lex (independent encoding, transposition lex-leader, other order); kissat | $(st e2/e2lex_7_22) (20=UNSAT) | |"
# 2. DRAT check of the sat_sym proof
./run.sh s7_n22_dratcheck 28800 ../tools/drat-trim/drat-trim $R/s7_n22.cnf $R/s7_n22.drat -t 28000
log "| s7_n22_dratcheck | drat-trim s7_n22.cnf s7_n22.drat (196 MB binary DRAT from kissat) | $(st s7_n22_dratcheck); $(grep -E '^s ' $R/s7_n22_dratcheck.out | head -1) | |"
# 3. k=8 lower bounds, full candidate set, 1 h per N
./drive.sh 8 49 3600
# 4. plain encoding (no lex-leader at all) N=22, 4 h
python3 sat_h.py gen 7 22 $R/h7_n22.cnf > /dev/null
./run.sh h7_n22_plain 14400 $KS $R/h7_n22.cnf
log "| h7_n22_plain | sat_h.py gen 7 22 (no lex-leader); kissat | $(st h7_n22_plain) | |"
log "queue finished $(date -Is)"
