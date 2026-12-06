#!/usr/bin/env python3
"""Second, independently written encoding of "N people, K concerts, every concert split".
Shares no code with sat_h.py.  Differences on purpose:
  * same(u,w,t) is a full equivalence  s <-> (c_u,t <-> c_w,t)   (sat_h.py: one direction only)
  * split constraints via full Tseitin  p <-> (x & c), q <-> (x & -c)
  * NO class-swap symmetry clause
  * cardinality "at least N" by a totalizer (sat_h.py: Sinz sequential counter)
  * optional --lex: lex-leader x >=lex sigma(x) for the 21 coordinate transpositions only, with
    people ordered by (|v| descending, then bitmask)  -- a different order from sat_sym.py
  * optional --perm p0,...,p(K-1): only schedules invariant under this concert permutation
    (person v -> g(v), class of g(v) at g(t) = class of v at t). LOWER BOUNDS ONLY; never with --lex.
Usage: python3 enc2.py K N out.cnf [--lex] [--perm ...]     (writes out.cnf.json with the variable map)
       python3 enc2.py decode out.cnf solver.out   -> independent verification of the model
"""
import sys, json
from itertools import combinations


def gen(K, N, lex):
    full = (1 << K) - 1
    vecs = [m for m in range(1, full)]
    if lex:
        vecs.sort(key=lambda m: (-bin(m).count('1'), m))
    n = [0]; cls = []
    def new():
        n[0] += 1; return n[0]
    X = {v: new() for v in vecs}
    C = {(v, t): new() for v in vecs for t in range(K)}
    sub = lambda a, b: a & b == a
    for u, w in combinations(vecs, 2):
        if sub(u, w) or sub(w, u):
            cls.append([-X[u], -X[w]]); continue
        S = {}
        for t in range(K):
            if (u ^ w) >> t & 1:
                s = new(); a, b = C[(u, t)], C[(w, t)]; S[t] = s
                cls += [[-s, -a, b], [-s, a, -b], [s, a, b], [s, -a, -b]]
        for (p, q) in ((u, w), (w, u)):  # p hears q: t in q \ p
            cls.append([-X[p], -X[q]] + [S[t] for t in range(K) if (q >> t & 1) and not (p >> t & 1)])
    for t in range(K):
        P, Q = [], []
        for v in vecs:
            p, q = new(), new(); x, c = X[v], C[(v, t)]
            cls += [[-p, x], [-p, c], [p, -x, -c], [-q, x], [-q, -c], [q, -x, c]]
            P.append(p); Q.append(q)
        cls.append(P); cls.append(Q)
    # totalizer over x: out[j] <-> at least j+1 true; require out[N-1]
    def tot(lits):
        if len(lits) == 1:
            return lits
        A = tot(lits[:len(lits) // 2]); B = tot(lits[len(lits) // 2:])
        R = [new() for _ in range(len(A) + len(B))]
        for i in range(len(A) + 1):
            for j in range(len(B) + 1):
                if i + j == 0:
                    continue
                # A>=i & B>=j -> R>=i+j
                cl = [R[i + j - 1]]
                if i: cl.append(-A[i - 1])
                if j: cl.append(-B[j - 1])
                cls.append(cl)
        # downward direction (needed for "at least"): R>=i+j+1 -> A>=i+1 or B>=j+1
        for i in range(len(A) + 1):
            for j in range(len(B) + 1):
                if i + j >= len(R):
                    continue
                cl = [-R[i + j]]
                if i < len(A): cl.append(A[i])
                if j < len(B): cl.append(B[j])
                cls.append(cl)
        return R
    out = tot([X[v] for v in vecs])
    cls.append([out[N - 1]])
    if lex:
        idx = {v: i for i, v in enumerate(vecs)}
        for a, b in combinations(range(K), 2):
            def sw(m):
                ba, bb = m >> a & 1, m >> b & 1
                m &= ~((1 << a) | (1 << b))
                return m | (bb << a) | (ba << b)
            prev = None
            for v in vecs:
                w = sw(v)
                if idx[w] <= idx[v]:
                    continue
                pre = [] if prev is None else [-prev]
                cls.append(pre + [X[v], -X[w]])
                e = new(); cls += [pre + [-X[v], -X[w], e], pre + [X[v], X[w], e]]
                prev = e
    if PERM:  # lower bounds only: schedule invariant under the concert permutation PERM
        g = lambda m: sum(1 << PERM[t] for t in range(K) if m >> t & 1)
        for v in vecs:
            cls += [[-X[v], X[g(v)]], [X[v], -X[g(v)]]]
            for t in range(K):
                a, b = C[(v, t)], C[(g(v), PERM[t])]
                cls += [[-a, b], [a, -b]]
    return n[0], cls, {'K': K, 'X': {str(v): X[v] for v in vecs},
                       'C': {f'{v},{t}': C[(v, t)] for v in vecs for t in range(K)}}


def decode(path, outp):
    m = json.load(open(path + '.json')); K = m['K']
    val = set()
    for l in open(outp):
        if l.startswith('v '):
            val.update(int(z) for z in l.split()[1:])
    P = [int(v) for v, x in m['X'].items() if x in val]
    col = {(v, t): int(m['C'][f'{v},{t}'] in val) for v in P for t in range(K)}
    bad = []
    for u in P:
        for w in P:
            if u != w and (u & w == u or u & w == w):
                bad.append(('comparable', u, w))
            if u != w and not any((w >> t & 1) and not (u >> t & 1) and col[(u, t)] == col[(w, t)] for t in range(K)):
                bad.append(('no hearing', u, w))
    for t in range(K):
        if len({col[(v, t)] for v in P}) < 2:
            bad.append(('unsplit', t))
    print(f'n={len(P)} problems={len(bad)} {bad[:3]}')
    for v in sorted(P, key=lambda v: (bin(v).count("1"), v)):
        print('  person', [t for t in range(K) if v >> t & 1], 'classes', ''.join(str(col[(v, t)]) for t in range(K)))


if __name__ == '__main__':
    if sys.argv[1] == 'decode':
        decode(sys.argv[2], sys.argv[3])
    else:
        K, N, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
        PERM = list(map(int, sys.argv[sys.argv.index('--perm') + 1].split(','))) if '--perm' in sys.argv else None
        nv, cls, meta = gen(K, N, '--lex' in sys.argv)
        with open(out, 'w') as f:
            f.write(f'p cnf {nv} {len(cls)}\n')
            f.write(''.join(' '.join(map(str, c)) + ' 0\n' for c in cls))
        json.dump(meta, open(out + '.json', 'w'))
        print(f'wrote {out}: {nv} vars, {len(cls)} clauses')
