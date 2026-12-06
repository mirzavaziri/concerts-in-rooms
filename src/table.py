import math, sys, time, json
from milp import feasible


def sperner(n):
    k = 0
    while math.comb(k, k // 2) < n:
        k += 1
    return k


def max_arcs(n, c):
    # best partition of n into parts <= c maximizing sum floor(s/2)*ceil(s/2)
    best = [0] * (n + 1)
    for m in range(1, n + 1):
        best[m] = max(best[m - s] + (s // 2) * ((s + 1) // 2) for s in range(1, min(c, m) + 1))
    return best[n]


def lb(n, c):
    a = max_arcs(n, c)
    pairs_per_round = (n // c) * math.comb(c, 2) + math.comb(n % c, 2)
    return max(sperner(n), math.ceil(n * (n - 1) / a), math.ceil(n * (n - 1) / pairs_per_round))


if __name__ == '__main__':
    N = int(sys.argv[1]); TL = int(sys.argv[2])
    out = {}
    for n in range(3, N + 1):
        for c in range(2, n + 1):
            L = lb(n, c)
            k = L; status = None
            while True:
                ok, s = feasible(n, c, k, time_limit=TL)
                if ok:
                    break
                k += 1
                if k > L + 3:
                    break
            print(f"n={n} c={c} LB={L} UB={k if ok else '?'}", flush=True)
            out[f"{n},{c}"] = (L, k if ok else None, s if ok else None)
    json.dump(out, open(f'table_{N}.json', 'w'))
