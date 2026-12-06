"""h(k) in the general two-class model as a MILP (HiGHS): maximize the number of chosen
vectors v in B_k; each round t splits chosen people into two nonempty classes; every ordered
pair (x hears y) needs a round t in y\\x where x, y are in the same class."""
import sys, itertools, time
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import coo_matrix

k = int(sys.argv[1]); TL = float(sys.argv[2])
lo = int(sys.argv[3]) if len(sys.argv) > 3 else 1
V = [frozenset(c) for r in range(1, k) for c in itertools.combinations(range(k), r)]
N = len(V)
var = {}
def v(*key):
    if key not in var: var[key] = len(var)
    return var[key]
for i in range(N):
    v('x', i)
    for t in range(k): v('c', i, t); v('a', i, t); v('b', i, t)
rows, cols, vals, lb, ub = [], [], [], [], []
r = 0
def add(coefs, l, u):
    global r
    for j, a in coefs: rows.append(r); cols.append(j); vals.append(a)
    lb.append(l); ub.append(u); r += 1
for i, j in itertools.combinations(range(N), 2):
    A, B = V[i], V[j]
    if A <= B or B <= A:
        add([(v('x', i), 1), (v('x', j), 1)], -np.inf, 1)
        continue
    Ts = sorted((B - A) | (A - B))
    for t in Ts:
        e = v('e', i, j, t)
        add([(e, 1), (v('c', i, t), 1), (v('c', j, t), -1)], -np.inf, 1)
        add([(e, 1), (v('c', i, t), -1), (v('c', j, t), 1)], -np.inf, 1)
    for W in (B - A, A - B):
        add([(v('e', i, j, t), 1) for t in sorted(W)] + [(v('x', i), -1), (v('x', j), -1)], -1, np.inf)
for t in range(k):
    for i in range(N):
        add([(v('a', i, t), 1), (v('x', i), -1)], -np.inf, 0)
        add([(v('a', i, t), 1), (v('c', i, t), -1)], -np.inf, 0)
        add([(v('b', i, t), 1), (v('x', i), -1)], -np.inf, 0)
        add([(v('b', i, t), 1), (v('c', i, t), 1)], -np.inf, 1)
    add([(v('a', i, t), 1) for i in range(N)], 1, np.inf)
    add([(v('b', i, t), 1) for i in range(N)], 1, np.inf)
# symmetry: the empty-ish choice -- at least lo people
add([(v('x', i), 1) for i in range(N)], lo, np.inf)
nv = len(var)
A = coo_matrix((vals, (rows, cols)), shape=(r, nv)).tocsr()
c = np.zeros(nv)
for i in range(N): c[var[('x', i)]] = -1
print(f"k={k}: {nv} vars, {r} constraints", flush=True)
t0 = time.time()
res = milp(c, constraints=LinearConstraint(A, lb, ub), integrality=np.ones(nv), bounds=Bounds(0, 1),
           options={'time_limit': TL, 'disp': False, 'mip_rel_gap': 0})
print(f"status={res.status} {res.message!r} time={time.time()-t0:.0f}s")
if res.x is not None:
    print("best found n =", round(-res.fun))
print("dual bound  =", getattr(res, 'mip_dual_bound', None))
