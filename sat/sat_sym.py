#!/usr/bin/env python3
"""sat_h.py encoding + sound lex-leader symmetry breaking on the chosen-set indicator X.

Group G = S_K (coordinate permutations) x <complement>. Each g in G maps solutions to solutions:
  * sigma in S_K: vector v -> sigma(v), concert t -> sigma(t), class of person sigma(v) at sigma(t)
    := class of v at t.  Hearing "t in v_y \\ v_x, same class at t" is relabelled, antichain and
    splits are preserved.
  * complement: v -> [K] \\ v, same classes.  x hears y in the image iff y hears x in the original;
    since ALL ordered pairs are required, the image is again a solution.  Antichain preserved.
For g in a subset S of G we add  X >=_lex g(X)  (X = 0/1 indicator over the fixed order of V).
Soundness: given any solution, take an element of its G-orbit whose X is lex-maximal among the
orbit (finite).  It satisfies X >= g(X) for EVERY g in G, hence for every g in S.  These constraints
mention only X, so we can afterwards re-normalise the classes of each concert (swap the two classes
where the first chosen person is in class 1) without changing X: the class-swap clause of sat_h.py
is then also satisfied.  So the constraints never remove all solutions.

Usage: python3 sat_sym.py gen K N out.cnf [--sym trans|trans+comp|all] [--layers ...]
       (out.cnf.map is written in the same format, so `sat_h.py check` works unchanged)
"""
import sys, os, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))  # sat_h.py lives in src/
from sat_h import build, write


def lex_geq(cnf, x, perm, tag):
    """x >=_lex y where y[p] = x[perm[p]] (perm an involution on positions)."""
    prev = None  # literal 'all earlier positions equal' (None = true)
    for p in range(len(x)):
        q = perm[p]
        if q <= p:
            continue  # fixed point, or second half of a 2-cycle (equal automatically)
        a, b = x[p], x[q]          # need: prev -> (a >= b)
        pre = [] if prev is None else [-prev]
        cnf.add(pre + [a, -b])
        e = cnf.var('lexeq', tag, p)
        cnf.add(pre + [-a, -b, e])
        cnf.add(pre + [a, b, e])
        prev = e


def group_elements(K, kind):
    ids = list(range(K))
    out = []
    if kind in ('trans', 'trans+comp'):
        for a, b in itertools.combinations(range(K), 2):
            s = ids[:]; s[a], s[b] = b, a
            out.append((tuple(s), False))
        if kind == 'trans+comp':
            out.append((tuple(ids), True))
            out += [(s, True) for s, _ in list(out[:-1])]
    elif kind == 'all':
        for s in itertools.permutations(range(K)):
            for c in (False, True):
                if s == tuple(ids) and not c:
                    continue
                out.append((s, c))
    return out


def main():
    K, N, outp = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    layers = None
    if '--layers' in sys.argv:
        layers = set(map(int, sys.argv[sys.argv.index('--layers') + 1].split(',')))
    kind = sys.argv[sys.argv.index('--sym') + 1] if '--sym' in sys.argv else 'trans+comp'
    cnf, V = build(K, N, layers)
    idx = {v: i for i, v in enumerate(V)}
    x = [cnf.names[('x', i)] for i in range(len(V))]
    full = frozenset(range(K))
    n_el = 0
    for s, comp in group_elements(K, kind):
        img = []
        for v in V:
            w = frozenset(s[t] for t in v)
            if comp:
                w = full - w
            img.append(idx.get(w))
        if any(j is None for j in img):
            continue  # g does not preserve the candidate set (only possible with --layers)
        # y = g(X): y[img[i]] = x[i]  =>  y[p] = x[inv[p]]
        inv = [0] * len(V)
        for i, j in enumerate(img):
            inv[j] = i
        if any(inv[inv[p]] != p for p in range(len(V))):
            # general permutation: use the generic (non-involution) encoding
            prev = None
            for p in range(len(V)):
                q = inv[p]
                if q == p:
                    continue
                a, b = x[p], x[q]
                pre = [] if prev is None else [-prev]
                cnf.add(pre + [a, -b])
                e = cnf.var('lexeq', n_el, p)
                cnf.add(pre + [-a, -b, e]); cnf.add(pre + [a, b, e])
                prev = e
        else:
            lex_geq(cnf, x, inv, n_el)
        n_el += 1
    write(cnf, outp, V, K)
    print(f"wrote {outp}: {cnf.nv} vars, {len(cnf.clauses)} clauses, {len(V)} vectors, "
          f"{n_el} lex-leader constraints ({kind})")


if __name__ == '__main__':
    main()
