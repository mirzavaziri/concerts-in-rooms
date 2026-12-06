"""Lower bounds for h(k) in the one-absentee model by local search.
Given absentees z_t (any proper nonempty subsets, repeats allowed), a person y can join iff
y is incomparable with every absentee and no ordered pair between y and an absentee is lost
(pair (x hears y) is lost iff y\\x ⊆ T_x ∪ T_y, T = rounds of absence).  Non-absentees never
lose pairs among themselves, so the best family = absentees + a maximum antichain of the
admissible people (Dilworth via bipartite matching)."""
import itertools, random, sys
import networkx as nx
from networkx.algorithms import bipartite
from verify_construct import check


def lost(x, y, Tx, Ty):  # x hears y lost?
    return (y - x) <= (Tx | Ty)


def comparable(a, b):
    return a <= b or b <= a


def evaluate(k, z, U, want_family=False):
    T = {}
    for t, p in enumerate(z):
        T.setdefault(p, set()).add(t)
    Z = list(T)
    for a, b in itertools.combinations(Z, 2):
        if comparable(a, b) or lost(a, b, T[a], T[b]) or lost(b, a, T[b], T[a]):
            return -1, None
    adm = [y for y in U if y not in T and all(
        not comparable(y, x) and not lost(x, y, T[x], set()) and not lost(y, x, set(), T[x]) for x in Z)]
    G = nx.Graph()
    G.add_nodes_from((('L', i) for i in range(len(adm))))
    G.add_nodes_from((('R', i) for i in range(len(adm))))
    for i, a in enumerate(adm):
        for j, b in enumerate(adm):
            if a < b:
                G.add_edge(('L', i), ('R', j))
    M = bipartite.hopcroft_karp_matching(G, top_nodes=[('L', i) for i in range(len(adm))])
    msize = len(M) // 2
    width = len(adm) - msize
    fam = None
    if want_family:
        cover = bipartite.to_vertex_cover(G, M, top_nodes=[('L', i) for i in range(len(adm))])
        anti = [adm[i] for i in range(len(adm)) if ('L', i) not in cover and ('R', i) not in cover]
        fam = Z + anti
    return len(Z) + width, fam


def search(k, iters, seed):
    rnd = random.Random(seed)
    U = [frozenset(c) for r in range(1, k) for c in itertools.combinations(range(k), r)]
    mid = [p for p in U if abs(len(p) - k / 2) <= 0.5]
    z = [rnd.choice([p for p in mid if t not in p]) for t in range(k)]
    cur, _ = evaluate(k, z, U)
    best = (cur, list(z))
    for it in range(iters):
        z2 = list(z)
        t = rnd.randrange(k)
        pool = mid if rnd.random() < 0.8 else U
        z2[t] = rnd.choice(pool) if rnd.random() < 0.3 else rnd.choice(z)  # sometimes reuse an absentee
        v, _ = evaluate(k, z2, U)
        if v >= cur or rnd.random() < 0.02:
            z, cur = z2, v
            if v > best[0]:
                best = (v, list(z2))
    return best, U


if __name__ == '__main__':
    k, iters, seeds = map(int, sys.argv[1:4])
    overall = (0, None)
    for sd in range(seeds):
        (v, z), U = search(k, iters, sd)
        if v > overall[0]:
            overall = (v, z)
    v, z = overall
    n, fam = evaluate(k, z, U, want_family=True)
    rounds = [{p: ('P' if t in p else 'L') for p in fam if p != z[t]} for t in range(k)]
    print(f"k={k}: best one-absentee family n={n}, independent check: {check(fam, rounds)[0]}")
    print("  absentees by round:", [sorted(p) for p in z])
