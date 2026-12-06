"""Exact decision: can k rounds (rooms of capacity c) cover all ordered pairs of [n]?
Column enumeration of maximal rounds + DFS set cover with pruning."""
import sys, itertools, time
from functools import lru_cache


def set_partitions(elems, c):
    if not elems:
        yield []
        return
    first, rest = elems[0], elems[1:]
    for size in range(0, min(c, len(elems)) - 1 + 1):
        for others in itertools.combinations(rest, size):
            block = (first,) + others
            remaining = [e for e in rest if e not in others]
            for p in set_partitions(remaining, c):
                yield [block] + p


def columns(n, c):
    aid = {(x, y): i for i, (x, y) in enumerate((x, y) for x in range(n) for y in range(n) if x != y)}
    cols = set()
    for part in set_partitions(list(range(n)), c):
        blocks = [b for b in part if len(b) >= 2]
        choices = []
        for b in blocks:
            opts = []
            for r in range(1, len(b)):
                for P in itertools.combinations(b, r):
                    L = [x for x in b if x not in P]
                    m = 0
                    for x in L:
                        for y in P:
                            m |= 1 << aid[(x, y)]
                    opts.append(m)
            choices.append(opts)
        for combo in itertools.product(*choices):
            m = 0
            for q in combo:
                m |= q
            cols.add(m)
    cols = sorted(cols, key=lambda m: -bin(m).count('1'))
    # remove dominated
    keep = []
    for m in cols:
        if not any((m | k) == k for k in keep):
            keep.append(m)
    return keep, len(aid)


def solve(n, c, k):
    cols, A = columns(n, c)
    full = (1 << A) - 1
    maxa = max(bin(m).count('1') for m in cols)
    by_arc = [[m for m in cols if m >> a & 1] for a in range(A)]
    seen = set()
    sol = []

    def dfs(cov, left):
        if cov == full:
            return True
        unc = full & ~cov
        if bin(unc).count('1') > left * maxa:
            return False
        key = (cov, left)
        if key in seen:
            return False
        # pick uncovered arc with fewest useful options
        best = None
        a = unc
        while a:
            low = a & -a
            i = low.bit_length() - 1
            cnt = len(by_arc[i])
            if best is None or cnt < best[0]:
                best = (cnt, i)
            a ^= low
        for m in by_arc[best[1]]:
            sol.append(m)
            if dfs(cov | m, left - 1):
                return True
            sol.pop()
        seen.add(key)
        return False

    ok = dfs(0, k)
    return ok, len(cols)


if __name__ == '__main__':
    n, c, k = map(int, sys.argv[1:4])
    t = time.time()
    ok, nc = solve(n, c, k)
    print(f"n={n} c={c} k={k} feasible={ok} cols={nc} time={time.time()-t:.1f}s", flush=True)
