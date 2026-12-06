# Concerts in rooms of bounded capacity

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24893214.svg)](https://doi.org/10.5281/zenodo.24893214)

Code, SAT encodings and certificates for the paper

> M. Mirzavaziri and D. Yaqubi, *Concerts in rooms of bounded capacity* (working draft).

## The problem

`n` musicians give concerts. In each concert some perform and the rest listen, and a performer hears nobody.
How many concerts are needed until everybody has heard everybody? With one hall the answer is Sperner's
`s(n) = min{k : C(k, floor(k/2)) >= n}`. Here the hall seats at most `c` people, so concerts are split into rooms and a
listener only hears performers in his own room. `f(n, c)` is the minimum number of concerts.

For `c = n-1` every concert must be split into two nonempty classes. `h(k)` is the largest number of musicians served by
`k` split concerts and `delta(k) = C(k, floor(k/2)) - h(k)`.

## Main results (see `paper/`)

* `1 <= delta(k) <= k*floor(k/2)`; `f(n, n-1) = s(n)` or `s(n)+1`, the latter exactly for `h(s) < n <= C(s, floor(s/2))` (`s = s(n) >= 7`).
* `delta = slack + layer price` (an exact identity from the LYM inequality).
* `delta = Theta(k^2)` for one-layer schedules with small minorities, and quadratic lower bounds for two-layer families
  (odd `k`); the general case is conjectured.
* Computed: `h(5), h(6), h(7) = 5, 10, 21`, `h(8) >= 50`; exact table of `f(n, c)` for `n <= 8`.

## Layout

| path | content |
|---|---|
| `paper/` | LaTeX source and PDF of the current draft |
| `src/sat_h.py` | SAT encoding of "`N` musicians, `k` split concerts" (DIMACS) with an independent verifier; `selftest` |
| `src/c/full.c` | exhaustive search over all antichains of `B_k` (capacity `n-1`) |
| `src/c/g6.c` | antichains in which every concert is splittable (necessary condition) |
| `src/c/absent.c` | exhaustive search, one absentee per concert |
| `src/c/twin.c`, `src/c/grp.c` | twin / triplet merge tests (negative results) |
| `src/exact.py`, `src/table2.py` | exact `f(n, c)` by set-cover search (`n <= 8`) |
| `src/table.py`, `src/milp.py` | counting lower bounds and a MILP model (HiGHS via SciPy) |
| `src/verify_construct.py` | brute-force verifier and the interval construction behind `delta(k) <= k*floor(k/2)` and `f(n,n-1) <= s(n)+1` |
| `src/s6.py`, `src/sk.py` | search for the repair construction (`s = 6`) |
| `src/big.py`, `src/h_search.py`, `src/h_climb.py` | lower bounds for `h(k)` by local search (one absentee per concert) |
| `src/h_milp.py`, `src/g_milp.py` | MILP models for `h(k)` and for the splittability bound |
| `src/inter.py`, `src/inter2.py` | checks of the overlap lemma |
| `src/nminus1.py`, `src/lemma_test.py`, `src/lemma_all.py`, `src/rand_ub.py` | experiments with the two-class reformulation |
| `results/` | summary of computed values |

The SAT runs for `k = 7, 8` (kissat 4.0.4, drat-trim, a second independent encoding and lex-leader symmetry breaking)
were made on a separate server; their scripts are added in `sat/`, and the DRAT proof for `h(7) < 22` (about 196 MB) is
archived on Zenodo with its SHA-256 hash:
[doi:10.5281/zenodo.24892726](https://doi.org/10.5281/zenodo.24892726).

## Quick start

```
cd src
python3 sat_h.py selftest
python3 sat_h.py gen 6 11 f.cnf && kissat f.cnf > out.txt; python3 sat_h.py check f.cnf out.txt   # UNSAT: h(6) = 10
gcc -O2 -o full c/full.c && ./full 10 6                                                             # 10 musicians, 6 split concerts
python3 verify_construct.py 7 9                                                                     # interval construction
```

Python 3 (NumPy, SciPy, NetworkX for some scripts) and a C compiler are enough; any DIMACS SAT solver works for `sat_h.py`.

## Citing

Code (v0.1.0): [doi:10.5281/zenodo.24893214](https://doi.org/10.5281/zenodo.24893214). DRAT certificate for `h(7) < 22`: [doi:10.5281/zenodo.24892726](https://doi.org/10.5281/zenodo.24892726).

## License

MIT (see `LICENSE`).
