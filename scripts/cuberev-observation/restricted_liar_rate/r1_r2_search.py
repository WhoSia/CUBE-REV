"""Search random question families for R1 != R2 (LP values only, no game solving). Args: seed count."""
import itertools, random, sys
import numpy as np
from scipy.optimize import linprog

def lp(Q, M, w, Z):
    n = len(Q); A = []
    for y in range(M):
        r = [0 if w[i] >> y & 1 else 1 for i in range(n)] + [1 if y == z else 0 for z in Z]
        if not any(r): return float('inf')
        A.append(r)
    return linprog(np.ones(n + len(Z)), A_ub=-np.array(A, float), b_ub=-np.ones(M), method='highs').fun

def family(rng, M):
    while True:
        Q = []
        for _ in range(rng.randint(2, M + 1)):
            k = rng.randint(2, 3); lab = [rng.randrange(k) for _ in range(M)]
            blocks = [sum(1 << y for y in range(M) if lab[y] == b) for b in range(k)]
            blocks = [b for b in blocks if b]
            if len(blocks) > 1: Q.append(blocks)
        if all(any(b >> x & 1 and not b >> y & 1 for q in Q for b in q) for x in range(M) for y in range(M) if x != y): return Q

rng = random.Random(int(sys.argv[1])); count = int(sys.argv[2]); diff = 0; seen = {}
for t in range(count):
    M = rng.choice([4, 5, 5, 6, 6, 7]); Q = family(rng, M); W = list(itertools.product(*Q))
    if len(W) > 400: continue
    r1 = max(min(lp(Q, M, w, [z]) for z in range(M)) for w in W)
    r2 = max(min(lp(Q, M, w, [y, z]) for y in range(M) for z in range(y)) for w in W)
    seen[M] = seen.get(M, 0) + 1
    if abs(r1 - r2) > 1e-7:
        diff += 1; print(f"DIFFERENT M={M} R1={r1:.4f} R2={r2:.4f} family={Q}")
print(f"families checked by number of hypotheses: {dict(sorted(seen.items()))}; R1 != R2 in {diff}")
