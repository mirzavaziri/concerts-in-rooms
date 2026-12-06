# Computed values

## f(n, c), exact (n <= 8)

```
f(n,c), c = 2..n
n=3:  6  3
n=4:  6  6  4
n=5: 10  7  5  4
n=6: 10  8  6  6  4
n=7: 14 11  7  6  6  5
n=8: 14 12  8  7  6  6  5
```

## f(n, n-1)

| n | 4 | 5 | 6 | 7-10 | 11-20 | 21 | 22-35 | 36-50 | 51-70 |
|---|---|---|---|---|---|---|---|---|---|
| s(n) | 4 | 4 | 4 | 5 | 6 | 7 | 7 | 8 | 8 |
| f(n, n-1) | 6 | 5 | 6 | 6 | 7 | 7 | 8 | 8 | 8 or 9 (open) |

## h(k) and delta(k)

| k | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|
| C(k, floor(k/2)) | 10 | 20 | 35 | 70 | 126 |
| h(k) | 5 | 10 | 21 | >= 50 | >= 100 |
| delta(k) | 5 | 10 | 14 | <= 20 | <= 26 |
| method | exhaustive (C) | exhaustive (C) + SAT | SAT, DRAT-checked UNSAT at 22 | SAT (invariant schedules) | local search |

The DRAT certificate for h(7) < 22 (unsatisfiability at N = 22) is archived at
https://doi.org/10.5281/zenodo.24892726.
