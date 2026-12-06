import itertools
from verify_construct import check
import sys
s=int(sys.argv[1]); m=s//2
P=[frozenset(c) for c in itertools.combinations(range(s),m)]
cand={t:[p for p in P if t not in p] for t in range(s)}
def nb(z,t): return {(z-{a})|{t} for a in z}
def rec(t,chosen,H,D):
    if t==s:
        # repair round: classes = {touched} vs {rest}; need rest nonempty
        rest=[p for p in P if p not in H and p not in D]
        if rest: return chosen,rest[0]
        return None
    for z in cand[t]:
        if z in chosen: continue
        N=nb(z,t)
        H2=H|{z}; D2=D|N
        if H2&D2: continue
        r=rec(t+1,chosen+[z],H2,D2)
        if r: return r
    return None
r=rec(0,[],set(),set())
print("found" if r else "none")
if r:
    z,w=r; H=set(z)
    rounds=[{p:('P' if t in p else 'L') for p in P if p!=z[t]} for t in range(s)]
    rounds.append({p:('L' if p in H else 'P') for p in P if p!=w})
    print(check(P,rounds)); print([sorted(x) for x in z], sorted(w))
