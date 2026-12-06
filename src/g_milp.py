"""g(k) = largest antichain F in B_k such that, for EVERY coordinate t, the graph G_t on F is
disconnected, where x ~ y in G_t iff t in x, t not in y and x - {t} is a proper subset of y
(equivalently: x, y become comparable after deleting coordinate t).
Necessary condition for a schedule (pairs joined in G_t have t as their only witness in one
direction, so they must share a class at concert t).  Hence h(k) <= g(k), delta(k) >= w(k) - g(k).
Optional: --layer m restricts F to the single layer m."""
import sys, itertools, time
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import coo_matrix

k = int(sys.argv[1]); TL = float(sys.argv[2])
layer = int(sys.argv[sys.argv.index('--layer') + 1]) if '--layer' in sys.argv else None
V = [frozenset(c) for r in range(1, k) for c in itertools.combinations(range(k), r)
     if layer is None or r == layer]
N = len(V)
var = {}
def v(*key):
    if key not in var: var[key] = len(var)
    return var[key]
rows, cols, vals, lb, ub = [], [], [], [], []
r = 0
def add(co, l, u):
    global r
    for j, a in co: rows.append(r); cols.append(j); vals.append(a)
    lb.append(l); ub.append(u); r += 1
for i in range(N):
    v('x', i)
for i, j in itertools.combinations(range(N), 2):
    A, B = V[i], V[j]
    if A <= B or B <= A:
        add([(v('x', i), 1), (v('x', j), 1)], -np.inf, 1)
for t in range(k):
    for i in range(N):
        add([(v('a', i, t), 1), (v('x', i), -1)], -np.inf, 0)
        add([(v('a', i, t), 1), (v('c', i, t), -1)], -np.inf, 0)
        add([(v('b', i, t), 1), (v('x', i), -1)], -np.inf, 0)
        add([(v('b', i, t), 1), (v('c', i, t), 1)], -np.inf, 1)
        # class-swap symmetry: first chosen person has class 0
        add([(v('c', i, t), 1), (v('x', i), 1)] + [(v('b', i2, t), -1) for i2 in range(i)], -np.inf, 1)
    add([(v('a', i, t), 1) for i in range(N)], 1, np.inf)
    add([(v('b', i, t), 1) for i in range(N)], 1, np.inf)
    for i in range(N):
        if t not in V[i]: continue
        for j in range(N):
            if t in V[j]: continue
            if (V[i] - {t}) < V[j]:
                add([(v('c', i, t), 1), (v('c', j, t), -1), (v('x', i), 1), (v('x', j), 1)], -np.inf, 2)
                add([(v('c', j, t), 1), (v('c', i, t), -1), (v('x', i), 1), (v('x', j), 1)], -np.inf, 2)
nv = len(var)
A = coo_matrix((vals, (rows, cols)), shape=(r, nv)).tocsr()
c = np.zeros(nv)
for i in range(N): c[var[('x', i)]] = -1
t0 = time.time()
res = milp(c, constraints=LinearConstraint(A, lb, ub), integrality=np.ones(nv), bounds=Bounds(0, 1),
           options={'time_limit': TL, 'disp': False})
best = None if res.x is None else round(-res.fun)
print(f"k={k} layer={layer}: best={best} dual_bound={getattr(res,'mip_dual_bound',None)} "
      f"status={res.status} time={time.time()-t0:.0f}s", flush=True)
if res.x is not None:
    F = [sorted(V[i]) for i in range(N) if res.x[var[('x', i)]] > .5]
    print("  family:", F)
