"""Compare the measured slope of D(e) with the LP values R1 and R2 (see the paper note). Input: JSON lines {q: partitions as bitmasks, D: [D(0..E)]}."""
import json, sys, itertools
from fractions import Fraction as Fr
from collections import Counter
import numpy as np
from scipy.optimize import linprog

def lp(Q, M, w, Z):
    n = len(Q); A = []
    for y in range(M):
        r = [0 if w[i] >> y & 1 else 1 for i in range(n)] + [1 if y == z else 0 for z in Z]
        if not any(r): return float('inf')
        A.append(r)
    return linprog(np.ones(n + len(Z)), A_ub=-np.array(A, float), b_ub=-np.ones(M), method='highs').fun

M, path, h = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
C = Counter(); bad = 0
for line in open(path):
    d = json.loads(line); Q, D = d['q'], d['D']; n = len(D) - 1; W = list(itertools.product(*Q))
    slope = Fr(D[n] - D[n - h], h)
    r1 = max(min(lp(Q, M, w, [z]) for z in range(M)) for w in W)
    r2 = max(min(lp(Q, M, w, [y, z]) for y in range(M) for z in range(y)) for w in W)
    ok = abs(float(slope) - r1) < 1e-6 and abs(r1 - r2) < 1e-6; bad += not ok
    C[(str(slope), round(r1, 4), round(r2, 4), 'ok' if ok else 'DIFFERENT')] += 1
for k, v in sorted(C.items()): print('slope', k[0], 'R1', k[1], 'R2', k[2], k[3], 'families', v)
print('families where slope, R1 and R2 differ:', bad)
