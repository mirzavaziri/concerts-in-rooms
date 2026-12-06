"""One-absentee schedules with NO repair: choose absentees z_t (t not in z_t) in the middle layer,
drop every person who would lose a pair; count survivors. Lost pair (x hears y) <=> y\\x ⊆ T_x
where T_x = rounds x is absent.  Survivors must keep all absentees."""
import itertools, random, sys
from verify_construct import check
def run(k, m, iters, seed=0):
    rnd = random.Random(seed)
    L = [frozenset(c) for c in itertools.combinations(range(k), m)]
    best = (0, None)
    for _ in range(iters):
        z = [rnd.choice([p for p in L if t not in p]) for t in range(k)]
        T = {}
        for t, p in enumerate(z): T.setdefault(p, set()).add(t)
        F = [y for y in L if not any((y - x) <= T[x] for x in T if x != y)]
        if any(x not in F for x in T): continue
        # also y's absences: lost (x hears y) needs witness t in y\x with neither absent; y absent at t needs t not in y: ok
        if len(F) > best[0]: best = (len(F), (z, F))
    return best
k, m, it = map(int, sys.argv[1:4])
n, (z, F) = run(k, m, it)
rounds = [{p: ('P' if t in p else 'L') for p in F if p != z[t]} for t in range(k)]
print(f"k={k} layer {m}: best n={n} (w(k-1)={len(list(itertools.combinations(range(k-1),(k-1)//2)))}) verified={check(F, rounds)[0]}")
print("  absentees:", [sorted(p) for p in z])
