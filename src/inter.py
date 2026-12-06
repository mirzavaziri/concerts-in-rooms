import itertools
def N(s,t,k):
    if t in s: return {(s-{t})|{a} for a in range(k) if a not in s}
    return {(s-{b})|{t} for b in s}
if __name__ == "__main__":
    for k in range(4,11):
        for m in sorted({k//2,(k+1)//2}):
            L=[frozenset(c) for c in itertools.combinations(range(k),m)]
            s0=L[0]  # by symmetry fix s
            best=0; arg=None
            for t in range(k):
                A=N(s0,t,k)
                for s1 in L:
                    if s1 in A: continue
                    for t1 in range(k):
                        if t1==t: continue
                        B=N(s1,t1,k)
                        if s0 in B: continue
                        v=len(A&B)
                        if v>best: best=v; arg=(sorted(s0),t,sorted(s1),t1)
            print(f"k={k} m={m}: max |N_t(s) ∩ N_t'(s')| = {best}   e.g. {arg}")
