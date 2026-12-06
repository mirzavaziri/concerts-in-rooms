import itertools, random, sys, time
from h_search import evaluate
from verify_construct import check
k, sweeps, seeds = map(int, sys.argv[1:4])
U = [frozenset(c) for r in range(1, k) for c in itertools.combinations(range(k), r)]
lay = [p for p in U if len(p) in (k//2, (k+1)//2)]
cand = {t: [p for p in lay if t not in p] for t in range(k)}
best = (0, None); t0 = time.time()
for sd in range(seeds):
    rnd = random.Random(sd)
    while True:
        z = [rnd.choice(cand[t]) for t in range(k)]
        cur, _ = evaluate(k, z, U)
        if cur > 0: break
    for sw in range(sweeps):
        improved = False
        for t in rnd.sample(range(k), k):
            scores = []
            for p in cand[t]:
                z2 = z[:]; z2[t] = p
                v, _ = evaluate(k, z2, U)
                scores.append((v, rnd.random(), p))
            v, _, p = max(scores)
            if v > cur: improved = True
            if v >= cur: z[t] = p; cur = v
        if not improved: break
    if cur > best[0]: best = (cur, z[:])
    print(f"seed {sd}: {cur}  (best {best[0]}, {time.time()-t0:.0f}s)", flush=True)
n, fam = evaluate(k, best[1], U, want_family=True)
rounds = [{p: ('P' if t in p else 'L') for p in fam if p != best[1][t]} for t in range(k)]
print(f"k={k}: n={n} check={check(fam, rounds)[0]} absentees={[sorted(p) for p in best[1]]}")
