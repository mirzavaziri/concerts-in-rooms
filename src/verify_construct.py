"""Independent brute-force check of the repair construction for f(n, n-1) <= s+1.
People: all m-subsets of Z_s (m = floor(s/2)).  Round t in Z_s: performers = sets containing t,
listeners = the rest, absentee z_t = {t+g, ..., t+g+m-1} (an interval, g = gap >= 1).
Round R (repair): absentee w, listeners = absentees, performers = everybody else except w.
Everything (capacity, coverage of every ordered pair) is checked from scratch."""
import itertools, sys


def build(s, g, w_pick=None):
    m = s // 2
    P = [frozenset(c) for c in itertools.combinations(range(s), m)]
    z = {t: frozenset((t + g + j) % s for j in range(m)) for t in range(s)}
    H = set(z.values())
    # lost pairs (x hears y): y \ x = {t} with x = z_t   (derived, but only used to pick w)
    D = {(z[t] - {a}) | {t} for t in range(s) for a in z[t]}
    free = [p for p in P if p not in H and p not in D]
    if not free:
        return None
    w = free[0]
    rounds = []
    for t in range(s):
        rounds.append({p: ('P' if t in p else 'L') for p in P if p != z[t]})
    rounds.append({p: ('L' if p in H else 'P') for p in P if p != w})
    return P, z, w, rounds


def check(P, rounds):
    n = len(P)
    for r in rounds:  # capacity n-1: one room, somebody missing
        if len(r) > n - 1:
            return False, 'capacity'
    for x in P:
        for y in P:
            if x != y and not any(r.get(x) == 'L' and r.get(y) == 'P' for r in rounds):
                return False, (sorted(x), sorted(y))
    return True, None


if __name__ == '__main__':
    for s in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
        res = []
        for g in range(1, s):
            b = build(s, g)
            if b is None:
                res.append(f"g={g}:no-free")
                continue
            P, z, w, rounds = b
            ok, why = check(P, rounds)
            res.append(f"g={g}:{'OK' if ok else 'FAIL'}")
        print(f"s={s} n={len(list(itertools.combinations(range(s), s//2)))} k={s+1}: " + ' '.join(res), flush=True)
