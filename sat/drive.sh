#!/bin/bash
# usage: drive.sh K N0 TIMEOUT [extra gen args...]  -- walks N = N0, N0+1, ... until a non-SAT answer
K=$1; N=$2; TO=$3; shift 3; EXTRA="$*"
W=/root/research/musicians/work; R=/root/research/musicians/runs; KS=/root/research/musicians/tools/kissat/build/kissat
cd $W
TAG=$(echo "$EXTRA" | tr -c 'a-z0-9\n' '_' | sed 's/_*$//')
while :; do
  NAME=s${K}_n${N}${TAG:+_$TAG}
  while pgrep -x kissat >/dev/null || pgrep -x cadical >/dev/null; do sleep 20; done   # one solver at a time
  if [ ! -f $R/$NAME.meta ] || ! grep -q '^end' $R/$NAME.meta; then
    python3 sat_sym.py gen $K $N $R/$NAME.cnf --sym trans+comp $EXTRA > $R/$NAME.gen
    ./run.sh $NAME $TO $KS $R/$NAME.cnf
  fi
  RC=$(grep -o 'rc=[0-9]*' $R/$NAME.meta | cut -d= -f2); WALL=$(grep -o 'wall=[0-9]*s' $R/$NAME.meta)
  RES=$(grep '^s ' $R/$NAME.out | head -1)
  if [ "$RC" = 10 ]; then
    python3 sat_h.py check $R/$NAME.cnf $R/$NAME.out > $R/$NAME.check
    V=$(grep -o 'verified=[A-Za-z]*' $R/$NAME.check)
    echo "| $NAME | kissat (sat_sym.py gen $K $N --sym trans+comp $EXTRA) | SAT, $V | $WALL |" >> $R/STATUS.md
    rm -f $R/$NAME.cnf  # regenerable; keep .map/.out/.check
    N=$((N+1))
  else
    echo "| $NAME | kissat (sat_sym.py gen $K $N --sym trans+comp $EXTRA) | rc=$RC ${RES:-no answer} | $WALL |" >> $R/STATUS.md
    break
  fi
done
echo "driver K=$K $EXTRA finished at N=$N $(date -Is)" >> $R/STATUS.md
