"""Test: for an antichain F in B_s and a coordinate t, let G_t be the graph on F with
x~y iff x and y become comparable after deleting coordinate t.
Find the largest |F| for which some G_t is disconnected (a nontrivial split exists)."""
import sys, itertools
from nminus1 import antichains


def disconnected(F, s, t):
    mask = ((1 << s) - 1) & ~(1 << t)
    P = [v & mask for v in F]
    n = len(F)
    comp = list(range(n))
    def find(a):
        while comp[a] != a:
            comp[a] = comp[comp[a]]; a = comp[a]
        return a
    for i in range(n):
        for j in range(i + 1, n):
            a, b = P[i], P[j]
            if (a & b) == a or (a & b) == b:
                comp[find(i)] = find(j)
    return len({find(i) for i in range(n)}) > 1


if __name__ == "__main__":
  s = int(sys.argv[1])
  for n in range(2, 40):
      acs = antichains(s, n)
      if not acs:
          break
      hit = next((F for F in acs if disconnected(F, s, 0)), None)
      print(f"s={s} n={n} antichains={len(acs)} split-at-t possible={hit is not None}", hit if hit else "", flush=True)
      if hit is None and n > 3:
          pass
