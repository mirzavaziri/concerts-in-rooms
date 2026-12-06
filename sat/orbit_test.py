#!/usr/bin/env python3
"""Empirical soundness test of the lex-leader constraints: enumerate ALL chosen sets X (projection
of the models) of the plain CNF and of the symmetry-broken CNF (blocking clauses, kissat), map each
X to a canonical orbit representative under S_K x <complement>, and check that the broken CNF
still meets every orbit.   Usage: python3 orbit_test.py K N SYM"""
import sys, json, subprocess, itertools, os
KISSAT = '/root/research/musicians/tools/kissat/build/kissat'
K, N, SYM = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
D = '/root/research/musicians/runs/orbit'
os.makedirs(D, exist_ok=True)

def enum(gen_cmd, path):
    subprocess.run([path if a == 'OUT' else a for a in gen_cmd], check=True, capture_output=True)
    meta = json.load(open(path + '.map'))
    base = open(path).read().split('\n', 1)
    nv, nc = map(int, base[0].split()[2:4]); body = base[1]
    blocks = []; sols = []
    while True:
        with open(path + '.b', 'w') as f:
            f.write(f'p cnf {nv} {nc + len(blocks)}\n' + body)
            for b in blocks: f.write(' '.join(map(str, b)) + ' 0\n')
        out = subprocess.run([KISSAT, '-q', path + '.b'], capture_output=True, text=True).stdout
        if 's UNSATISFIABLE' in out: return sols, meta
        val = set(int(z) for l in out.splitlines() if l.startswith('v ') for z in l.split()[1:])
        X = frozenset(frozenset(meta['V'][i]) for i, xv in enumerate(meta['x']) if xv in val)
        sols.append(X)
        blocks.append([-xv if xv in val else xv for xv in meta['x']])  # block this exact X

def canon(X):
    full = frozenset(range(K)); best = None
    for s in itertools.permutations(range(K)):
        for c in (False, True):
            Y = sorted(sorted((full - frozenset(s[t] for t in v)) if c else frozenset(s[t] for t in v)) for v in X)
            if best is None or Y < best: best = Y
    return tuple(map(tuple, best))

plain, _ = enum(['python3', 'sat_h.py', 'gen', str(K), str(N), 'OUT'], f'{D}/plain_{K}_{N}.cnf')
broken, _ = enum(['python3', 'sat_sym.py', 'gen', str(K), str(N), 'OUT', '--sym', SYM], f'{D}/sym_{K}_{N}.cnf')
op = {canon(X) for X in plain}; ob = {canon(X) for X in broken}
print(f'K={K} N>={N} sym={SYM}: plain {len(plain)} chosen sets in {len(op)} orbits; '
      f'broken {len(broken)} chosen sets in {len(ob)} orbits; all orbits kept: {op == ob}')
