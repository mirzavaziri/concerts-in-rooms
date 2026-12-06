import sys, time
from exact import solve
from table import lb, sperner

N0, N1 = int(sys.argv[1]), int(sys.argv[2])
for n in range(N0, N1 + 1):
    row = []
    for c in range(2, n + 1):
        L = lb(n, c); k = L
        t = time.time()
        while not solve(n, c, k)[0]:
            k += 1
        row.append(k)
        print(f"n={n} c={c} LB={L} f={k} ({time.time()-t:.1f}s)", flush=True)
    print(f"ROW n={n}: " + ' '.join(map(str, row)), flush=True)
