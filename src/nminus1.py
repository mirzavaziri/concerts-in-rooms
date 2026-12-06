"""f(n, n-1) via the reformulation:
k rounds; person x has vector v_x in {0,1}^k (1 = performs); every round t is split
into two nonempty classes (A_t, B_t).  Ordered pair (x,y) [x hears y] is covered
iff there is t with v_x(t)=0, v_y(t)=1 and x, y in the same class at t.
(Capacity n-1 <=> every round has at least two classes; merging classes only helps.)
Vectors must form an antichain in B_k."""
import sys, itertools, time


def antichains(k, n):
    elems = list(range(1 << k))
    def comparable(a, b):
        return (a & b) == a or (a & b) == b
    out = []
    def rec(start, cur):
        if len(cur) == n:
            out.append(tuple(cur)); return
        for i in range(start, len(elems)):
            e = elems[i]
            if all(not comparable(e, f) for f in cur):
                cur.append(e); rec(i + 1, cur); cur.pop()
    rec(0, [])
    return out


def canon(ac, k):
    best = None
    for perm in itertools.permutations(range(k)):
        img = tuple(sorted(sum(((v >> i) & 1) << perm[i] for i in range(k)) for v in ac))
        if best is None or img < best:
            best = img
    return best


def split_exists(vecs, k):
    n = len(vecs)
    W = {}
    for x in range(n):
        for y in range(n):
            if x != y:
                W[(x, y)] = [t for t in range(k) if not (vecs[x] >> t) & 1 and (vecs[y] >> t) & 1]
    cls = [None] * n  # cls[x] = bitmask over rounds: class of x at round t
    cls[0] = 0
    def ok_pair(x, y):
        same = ~(cls[x] ^ cls[y])
        return any((same >> t) & 1 for t in W[(x, y)]) and any((same >> t) & 1 for t in W[(y, x)])
    def rec(x):
        if x == n:
            # every round must have both classes nonempty
            for t in range(k):
                if all(((cls[z] >> t) & 1) == 0 for z in range(n)):
                    return False
            return True
        for m in range(1 << k):
            cls[x] = m
            if all(ok_pair(x, y) for y in range(x)):
                if rec(x + 1):
                    return True
        cls[x] = None
        return False
    if rec(1):
        return list(cls)
    return None


def feasible(n, k):
    seen = set()
    for ac in antichains(k, n):
        c = canon(ac, k)
        if c in seen:
            continue
        seen.add(c)
        s = split_exists(list(c), k)
        if s is not None:
            return c, s
    return None


if __name__ == '__main__':
    n, k = int(sys.argv[1]), int(sys.argv[2])
    t = time.time()
    r = feasible(n, k)
    print(f"n={n} k={k} feasible={r is not None} ({time.time()-t:.1f}s)")
    if r:
        vecs, cls = r
        for t_ in range(k):
            P = [x for x in range(n) if (vecs[x] >> t_) & 1]
            A = [x for x in range(n) if not (cls[x] >> t_) & 1]
            print(f"  round {t_}: performers {P}, class A {A}")
