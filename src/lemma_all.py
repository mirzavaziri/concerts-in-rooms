import sys
from nminus1 import antichains, split_exists
from lemma_test import disconnected
s = int(sys.argv[1])
for n in range(2, 40):
    acs = antichains(s, n)
    if not acs: break
    allsplit = [F for F in acs if all(disconnected(F, s, t) for t in range(s))]
    full = next((F for F in allsplit if split_exists(list(F), s)), None)
    print(f"s={s} n={n}: all-rounds-disconnected={len(allsplit)}  full schedule={full}", flush=True)
