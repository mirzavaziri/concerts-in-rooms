#!/usr/bin/env python3
"""Independent brute force for h(k), small k (no SAT, shares no code with sat_h.py).

For every antichain A of B_k \\ {empty, full} (people = vectors), decide whether there are
class assignments (one 2-colouring of A per concert, both colours used) such that every ordered
pair (x, y) has some t in v_y \\ v_x with x, y in the same class at t.
Search: backtrack concert by concert over all 2-colourings (colour of the first person fixed to 0).
Usage: python3 brute_h.py K  -> prints, for each n, whether some n-person schedule exists, and h(K).
"""
import sys, itertools

def feasible(vecs, K):
    n = len(vecs)
    if n < 2:
        return False
    need = {(i, j) for i in range(n) for j in range(n) if i != j}
    # colourings per concert t: masks over n people, person 0 colour 0, both colours used
    cols = [m for m in range(1 << n) if not (m & 1) and m != 0]
    def covered(t, m):
        s = set()
        for i in range(n):
            for j in range(n):
                if i != j and (vecs[j] >> t & 1) and not (vecs[i] >> t & 1) \
                        and ((m >> i) & 1) == ((m >> j) & 1):
                    s.add((i, j))
        return frozenset(s)
    opts = [list({covered(t, m) for m in cols}) for t in range(K)]
    # every pair must be coverable at all
    for p in need:
        if not any(p in o for os in opts for o in os):
            return False
    def rec(t, left):
        if not left:
            return True
        if t == K:
            return False
        # pairs that only concerts >= t can still cover
        for o in opts[t]:
            if rec(t + 1, left - o):
                return True
        return False
    return rec(0, frozenset(need))

def main():
    K = int(sys.argv[1])
    full = (1 << K) - 1
    vs = [m for m in range(1, full)]
    best = 0; exists = {}
    # enumerate antichains by DFS
    def comparable(a, b):
        return (a & b) == a or (a & b) == b
    def dfs(start, cur):
        nonlocal best
        n = len(cur)
        if n >= 2 and not exists.get(n) and feasible(cur, K):
            exists[n] = list(cur)
            best = max(best, n)
        for idx in range(start, len(vs)):
            v = vs[idx]
            if all(not comparable(v, u) for u in cur):
                cur.append(v); dfs(idx + 1, cur); cur.pop()
    dfs(0, [])
    for n in sorted(exists):
        print(f"n={n}: exists, e.g. {[bin(v)[2:].zfill(K)[::-1] for v in exists[n]]}")
    print(f"h({K}) = {best}")

if __name__ == '__main__':
    main()
