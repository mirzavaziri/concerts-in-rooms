import itertools
from inter import N
for k in range(4,11):
    for m in sorted({k//2,(k+1)//2}):
        L=[frozenset(c) for c in itertools.combinations(range(k),m)]
        s0=L[0]; best_ok=0; best_bad=0
        for t in range(k):
            A=N(s0,t,k)
            for s1 in L:
                for t1 in range(k):
                    if t1==t: continue
                    v=len(A&N(s1,t1,k))
                    if (s0^s1)=={t,t1}: best_bad=max(best_bad,v)
                    else: best_ok=max(best_ok,v)
        print(f"k={k} m={m}: overlap if s△s'≠{{t,t'}}: {best_ok}; if s△s'={{t,t'}}: {best_bad}")
