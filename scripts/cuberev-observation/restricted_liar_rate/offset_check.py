"""Independent check of R(e+1) - 1 <= D(e): R from the definition of P (one LP per answer word, bounds 0..1), D from the exact game values
written by exhaustive_families / random_families. Usage: offset_check.py M file [M file ...]."""
import json, sys, itertools
import numpy as np
from scipy.optimize import linprog

def rate(Q, M):
    best = 0
    for w in itertools.product(*Q):
        A = [[0 if w[i] >> y & 1 else 1 for y in range(M)] for i in range(len(Q))]
        res = linprog(-np.ones(M), A_ub=np.array(A, float), b_ub=np.ones(len(Q)), bounds=[(0, 1)] * M, method='highs')
        best = max(best, -res.fun)
    return best

args = sys.argv[1:]; bad = 0
for M, path in zip(args[::2], args[1::2]):
    M = int(M); lo, hi, n = 99, -99, 0
    for line in open(path):
        d = json.loads(line); r = rate(d['q'], M); n += 1
        for e, De in enumerate(d['D']):
            lo, hi = min(lo, De - r * (e + 1)), max(hi, De - r * (e + 1))
    bad += lo < -1 - 1e-9
    print(f"M={M}: families {n}, D(e) - R(e+1) in [{lo:.3f}, {hi:.3f}] over all computed e")
print('lower bound violated' if bad else 'lower bound holds on all of them'); raise SystemExit(bad)
