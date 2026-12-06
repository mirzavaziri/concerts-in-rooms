#!/usr/bin/env python3
"""Re-verify an enc2 decode listing with sat_h.verify (second independent checker)."""
import sys, re
from sat_h import verify
vecs, cls = [], []
for l in open(sys.argv[1]):
    m = re.match(r'\s*person \[(.*)\] classes (\d+)', l)
    if m:
        vecs.append(frozenset(int(z) for z in m.group(1).split(',') if z.strip()))
        cls.append(tuple(int(ch) for ch in m.group(2)))
print(f'n={len(vecs)} sat_h.verify={verify(vecs, cls, int(sys.argv[2]))}')
