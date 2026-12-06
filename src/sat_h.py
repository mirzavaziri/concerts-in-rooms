#!/usr/bin/env python3
"""SAT encoding for h(k): can n musicians be served by k concerts when EVERY concert is split
into two nonempty rooms (= capacity n-1 model)?

  person  <-> vector v in B_k \\ {empty, full}   (bit t = 1: performs in concert t)
  concert t splits the chosen people into class 0 / class 1 (both nonempty)
  x hears y  <=> exists t in v_y \\ v_x with x, y in the same class at t

Usage
  python3 sat_h.py gen   K N out.cnf [--layers 2,3,4]   -> DIMACS file (+ out.cnf.map)
  python3 sat_h.py check out.cnf solver_output.txt        -> decode a SAT model and verify it
  python3 sat_h.py selftest                               -> plugs a known k=5,n=5 schedule into the CNF

h(k) = largest N with gen(K,N) satisfiable.  Known: h(5)=5, h(6)=10.  Open: h(7) (>= 21)."""
import sys, itertools, json


class CNF:
    def __init__(self):
        self.nv = 0; self.clauses = []; self.names = {}
    def var(self, *key):
        if key not in self.names:
            self.nv += 1; self.names[key] = self.nv
        return self.names[key]
    def add(self, cl):
        self.clauses.append(list(cl))


def at_most(cnf, lits, K, tag):
    """Sinz sequential counter: at most K of lits are true."""
    N = len(lits)
    if K >= N:
        return
    if K == 0:
        for l in lits: cnf.add([-l])
        return
    s = lambda i, j: cnf.var('s', tag, i, j)
    cnf.add([-lits[0], s(0, 1)])
    for j in range(2, K + 1): cnf.add([-s(0, j)])
    for i in range(1, N - 1):
        cnf.add([-lits[i], s(i, 1)])
        cnf.add([-s(i - 1, 1), s(i, 1)])
        for j in range(2, K + 1):
            cnf.add([-lits[i], -s(i - 1, j - 1), s(i, j)])
            cnf.add([-s(i - 1, j), s(i, j)])
        cnf.add([-lits[i], -s(i - 1, K)])
    cnf.add([-lits[N - 1], -s(N - 2, K)])


def build(K, N, layers=None):
    V = [frozenset(c) for r in range(1, K) for c in itertools.combinations(range(K), r)
         if layers is None or r in layers]
    cnf = CNF()
    x = [cnf.var('x', i) for i in range(len(V))]
    c = [[cnf.var('c', i, t) for t in range(K)] for i in range(len(V))]
    for i, j in itertools.combinations(range(len(V)), 2):
        A, B = V[i], V[j]
        if A <= B or B <= A:
            cnf.add([-x[i], -x[j]]); continue
        for t in sorted(A ^ B):
            e = cnf.var('e', i, j, t)
            cnf.add([-e, -c[i][t], c[j][t]]); cnf.add([-e, c[i][t], -c[j][t]])
        for W in (B - A, A - B):
            cnf.add([-x[i], -x[j]] + [cnf.var('e', i, j, t) for t in sorted(W)])
    for t in range(K):
        a = [cnf.var('a', i, t) for i in range(len(V))]   # chosen and class 1
        b = [cnf.var('b', i, t) for i in range(len(V))]   # chosen and class 0
        for i in range(len(V)):
            cnf.add([-a[i], x[i]]); cnf.add([-a[i], c[i][t]])
            cnf.add([-b[i], x[i]]); cnf.add([-b[i], -c[i][t]])
            # symmetry (swap of the two classes): the first chosen person is in class 0
            cnf.add([-x[i], -c[i][t]] + b[:i])
        cnf.add(a); cnf.add(b)
    at_most(cnf, [-l for l in x], len(V) - N, 'card')   # at least N chosen
    return cnf, V


def write(cnf, path, V, K):
    with open(path, 'w') as f:
        f.write(f"p cnf {cnf.nv} {len(cnf.clauses)}\n")
        for cl in cnf.clauses: f.write(' '.join(map(str, cl)) + ' 0\n')
    meta = {'K': K, 'V': [sorted(v) for v in V],
            'x': [cnf.names[('x', i)] for i in range(len(V))],
            'c': [[cnf.names[('c', i, t)] for t in range(K)] for i in range(len(V))]}
    json.dump(meta, open(path + '.map', 'w'))


def verify(vecs, cls, K):
    """Independent check. vecs: list of frozensets, cls: list of K-tuples of 0/1."""
    n = len(vecs)
    for a, b in itertools.combinations(vecs, 2):
        if a <= b or b <= a: return False, 'not an antichain'
    for t in range(K):
        if len({cl[t] for cl in cls}) < 2: return False, f'concert {t} not split'
    for i in range(n):
        for j in range(n):
            if i != j and not any(t in vecs[j] and t not in vecs[i] and cls[i][t] == cls[j][t] for t in range(K)):
                return False, f'{sorted(vecs[i])} never hears {sorted(vecs[j])}'
    return True, 'ok'


def check(cnf_path, out_path):
    meta = json.load(open(cnf_path + '.map'))
    val = set()
    for line in open(out_path):
        if line.startswith('v '):
            val.update(int(z) for z in line.split()[1:] if z != '0')
        if line.startswith('s '):
            print(line.strip())
    K = meta['K']
    chosen = [i for i, xv in enumerate(meta['x']) if xv in val]
    vecs = [frozenset(meta['V'][i]) for i in chosen]
    cls = [tuple(1 if meta['c'][i][t] in val else 0 for t in range(K)) for i in chosen]
    ok, why = verify(vecs, cls, K)
    print(f"n={len(vecs)} verified={ok} ({why})")
    for v_, c_ in zip(vecs, cls):
        print('  person', sorted(v_), 'classes', ''.join(map(str, c_)))


def selftest():
    # known optimum k=5, n=5 (found by exhaustive search): vectors as bitmasks, class bitmasks
    K = 5; masks = [3, 5, 10, 20, 24]; cm = [0, 24, 20, 18, 17]
    vecs = [frozenset(t for t in range(K) if m >> t & 1) for m in masks]
    cls = [tuple(m >> t & 1 for t in range(K)) for m in cm]
    print('independent verify:', verify(vecs, cls, K))
    cnf, V = build(K, 5)
    idx = {v: i for i, v in enumerate(V)}
    val = {}
    for key, var in cnf.names.items(): val[var] = False
    ch = {idx[v]: cl for v, cl in zip(vecs, cls)}
    # normalise class names (the CNF breaks the class-swap symmetry: first chosen person in class 0)
    first = min(ch)
    for t in range(K):
        if ch[first][t] == 1:
            ch = {i: tuple(1 - c[s] if s == t else c[s] for s in range(K)) for i, c in ch.items()}
    for i in range(len(V)):
        val[cnf.names[('x', i)]] = i in ch
        for t in range(K):
            val[cnf.names[('c', i, t)]] = bool(ch[i][t]) if i in ch else False
    for key, var in cnf.names.items():
        if key[0] == 'e':
            _, i, j, t = key; val[var] = val[cnf.names[('c', i, t)]] == val[cnf.names[('c', j, t)]]
        if key[0] == 'a':
            _, i, t = key; val[var] = val[cnf.names[('x', i)]] and val[cnf.names[('c', i, t)]]
        if key[0] == 'b':
            _, i, t = key; val[var] = val[cnf.names[('x', i)]] and not val[cnf.names[('c', i, t)]]
    # sequential counter: s(i,j) = at least j of the first i+1 literals (-x) true
    lits = [-cnf.names[('x', i)] for i in range(len(V))]
    for key, var in cnf.names.items():
        if key[0] == 's':
            _, _, i, j = key
            cnt = sum(1 for l in lits[:i + 1] if not val[-l])
            val[var] = cnt >= j
    lit = lambda l: val[l] if l > 0 else not val[-l]
    bad = [cl for cl in cnf.clauses if not any(lit(l) for l in cl)]
    print(f'CNF with {cnf.nv} vars / {len(cnf.clauses)} clauses; violated by the known schedule: {len(bad)}')
    print('  (this shows soundness on one example only; completeness is argued in the paper and')
    print('   cross-checked by an independent encoding)')


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'gen':
        K, N, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        layers = None
        if '--layers' in sys.argv:
            layers = set(map(int, sys.argv[sys.argv.index('--layers') + 1].split(',')))
        cnf, V = build(K, N, layers)
        write(cnf, out, V, K)
        print(f"wrote {out}: {cnf.nv} vars, {len(cnf.clauses)} clauses, {len(V)} candidate vectors")
    elif cmd == 'check':
        check(sys.argv[2], sys.argv[3])
    elif cmd == 'selftest':
        selftest()
