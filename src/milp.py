"""Exact f(n,c): min number of rounds; each round = rooms of capacity c,
each person in at most one room as performer (P) or listener (L).
Ordered pair (x,y) is covered when x listens and y performs in the same room.
Feasibility MILP for a given k, solved with HiGHS via scipy."""
import sys, math, time, itertools
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix


def feasible(n, c, k, R=None, time_limit=600, sym=True):
    if R is None:
        R = max(1, min(n // 2, math.ceil(2 * n / c) + 1))
    idx = {}
    def v(*key):
        if key not in idx:
            idx[key] = len(idx)
        return idx[key]
    for t in range(k):
        for x in range(n):
            for r in range(R):
                v('p', t, x, r); v('l', t, x, r)
    pairs = [(x, y) for x in range(n) for y in range(n) if x != y]
    for t in range(k):
        for r in range(R):
            for (x, y) in pairs:
                v('y', t, x, y, r)
    N = len(idx)
    rows = []  # (coeff dict, lb, ub)
    for t in range(k):
        for x in range(n):
            rows.append(({v('p', t, x, r): 1 for r in range(R)} | {v('l', t, x, r): 1 for r in range(R)}, -np.inf, 1))
        for r in range(R):
            d = {}
            for x in range(n):
                d[v('p', t, x, r)] = 1; d[v('l', t, x, r)] = 1
            rows.append((d, -np.inf, c))
            for (x, y) in pairs:
                rows.append(({v('y', t, x, y, r): 1, v('l', t, x, r): -1}, -np.inf, 0))
                rows.append(({v('y', t, x, y, r): 1, v('p', t, y, r): -1}, -np.inf, 0))
    for (x, y) in pairs:
        rows.append(({v('y', t, x, y, r): 1 for t in range(k) for r in range(R)}, 1, np.inf))
    if sym:
        # rooms within a round ordered by size (weakly decreasing)
        for t in range(k):
            for r in range(R - 1):
                d = {}
                for x in range(n):
                    d[v('p', t, x, r)] = d.get(v('p', t, x, r), 0) + 1
                    d[v('l', t, x, r)] = d.get(v('l', t, x, r), 0) + 1
                    d[v('p', t, x, r + 1)] = d.get(v('p', t, x, r + 1), 0) - 1
                    d[v('l', t, x, r + 1)] = d.get(v('l', t, x, r + 1), 0) - 1
                rows.append((d, 0, np.inf))
        # person 0 performs in round 0 room 0 (wlog by relabeling? only partially valid) -> skip
    A = lil_matrix((len(rows), N))
    lb = np.empty(len(rows)); ub = np.empty(len(rows))
    for i, (d, l, u) in enumerate(rows):
        for j, a in d.items():
            A[i, j] = a
        lb[i] = l; ub[i] = u
    res = milp(c=np.zeros(N), constraints=LinearConstraint(A.tocsr(), lb, ub),
               integrality=np.ones(N), bounds=Bounds(0, 1),
               options={'time_limit': time_limit, 'disp': False})
    if res.status == 0:
        sol = res.x
        sched = []
        for t in range(k):
            rooms = []
            for r in range(R):
                P = [x for x in range(n) if sol[idx[('p', t, x, r)]] > .5]
                L = [x for x in range(n) if sol[idx[('l', t, x, r)]] > .5]
                if P or L:
                    rooms.append((P, L))
            sched.append(rooms)
        return True, sched
    if res.status == 2 or 'infeasible' in res.message.lower():
        return False, None
    return None, res.message


if __name__ == '__main__':
    n, c, k = map(int, sys.argv[1:4])
    t0 = time.time()
    ok, s = feasible(n, c, k)
    print(n, c, k, ok, round(time.time() - t0, 1))
    if ok:
        for rd in s:
            print('  ', ' | '.join(f"P{''.join(map(str,P))}/L{''.join(map(str,L))}" for P, L in rd))
