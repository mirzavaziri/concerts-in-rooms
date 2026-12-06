#!/bin/bash
# usage: symdrive.sh K N0 TIMEOUT PERM  -- lower-bound search among PERM-invariant schedules (enc2 --perm)
K=$1; N=$2; TO=$3; P=$4
W=/root/research/musicians/work; R=/root/research/musicians/runs; KS=/root/research/musicians/tools/kissat/build/kissat
mkdir -p $R/sym; cd $W
while :; do
  NAME=sym/k${K}_n${N}_p$(echo $P | tr , -)
  while pgrep -x kissat >/dev/null || pgrep -x drat-trim >/dev/null; do sleep 20; done
  python3 enc2.py $K $N $R/$NAME.cnf --perm $P > /dev/null
  ./run.sh $NAME $TO $KS $R/$NAME.cnf
  RC=$(grep -o 'rc=[0-9]*' $R/$NAME.meta | cut -d= -f2); WALL=$(grep -o 'wall=[0-9]*s' $R/$NAME.meta)
  if [ "$RC" = 10 ]; then
    python3 enc2.py decode $R/$NAME.cnf $R/$NAME.out > $R/$NAME.check
    python3 verify_dec.py $R/$NAME.check $K >> $R/$NAME.check
    echo "| $NAME | enc2.py $K $N --perm $P (invariant schedules, lower bound only) | SAT, $(head -1 $R/$NAME.check | cut -d' ' -f1-2), $(tail -1 $R/$NAME.check) | $WALL |" >> $R/STATUS.md
    rm -f $R/$NAME.cnf; N=$((N+1))
  else
    echo "| $NAME | enc2.py $K $N --perm $P | rc=$RC (20=UNSAT among invariant schedules only, 124=timeout) | $WALL |" >> $R/STATUS.md
    rm -f $R/$NAME.cnf; break
  fi
done
