import sys, random, time
from nminus1 import split_exists
n, k, T = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
def comparable(a,b): return (a&b)==a or (a&b)==b
random.seed(1); t0=time.time(); tries=0
layers = sorted(range(1<<k), key=lambda v: abs(bin(v).count('1')-k/2))
while time.time()-t0 < T:
    tries += 1
    els = list(range(1, (1<<k)-1)); random.shuffle(els)
    # bias to middle layers
    els.sort(key=lambda v: abs(bin(v).count('1')-k/2) + random.random()*1.5)
    F=[]
    for e in els:
        if all(not comparable(e,f) for f in F):
            F.append(e)
            if len(F)==n: break
    if len(F)<n: continue
    s = split_exists(F, k)
    if s:
        print(f"n={n} k={k} FOUND after {tries} tries", F, s); break
else:
    print(f"n={n} k={k} none found in {tries} tries")
