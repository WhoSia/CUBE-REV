"""Theorem check: D_E(f) - (FC(f)+1)(E+1) for exact costs, and R = FC + 1 for the LP of the upper bound.
Usage: slopes.py n costs_file [n costs_file ...]. Last line: 150 random functions on 4 variables, LP values only."""
import random, sys
import numpy as np
from scipy.optimize import linprog
def FC(n, f):
    best = 0
    for x in range(1 << n):
        Y = [y for y in range(1 << n) if f[y] != f[x]]
        best = max(best, -linprog(-np.ones(len(Y)), A_ub=[[(x ^ y) >> q & 1 for y in Y] for q in range(n)], b_ub=np.ones(n)).fun)
    return best
def R(n, f):  # variables: weights on inputs with another value than w; rho[v][y], y in the class of w; alpha[v]
    best = 0
    for w in range(1 << n):
        C = [y for y in range(1 << n) if f[y] == f[w]]; V = [y for y in range(1 << n) if f[y] != f[w]]
        a, c = len(V), len(C); T = a + a * c + a; A = []; b = []
        for q in range(n):
            r = np.zeros(T); r[:a] = [(w ^ y) >> q & 1 for y in V]
            for i in range(a): r[a + i * c:a + (i + 1) * c] = [(w ^ y) >> q & 1 for y in C]
            A.append(r); b.append(1)
            for i, v in enumerate(V):
                r = np.zeros(T); r[a + i * c:a + (i + 1) * c] = [(v ^ y) >> q & 1 for y in C]; r[a + a * c + i] = -1; A.append(r); b.append(0)
        cost = np.zeros(T); cost[:a + a * c] = -1; one = np.zeros(T); one[a + a * c:] = 1
        best = max(best, -linprog(cost, A_ub=np.array(A), b_ub=b, A_eq=[one], b_eq=[1], method='highs').fun)
    return best
for n, path in zip(map(int, sys.argv[1::2]), sys.argv[2::2]):
    gaps = []; count = 0
    for line in open(path):
        t, *D = map(int, line.split()); f = [t >> y & 1 for y in range(1 << n)]; r = FC(n, f) + 1; count += 1
        assert abs(r - R(n, f)) < 1e-7, (n, t); gaps += [d - r * (E + 1) for E, d in enumerate(D)]
    assert min(gaps) > -1 - 1e-7
    print(f'n={n}: functions {count}, E<={len(D)-1}, R=FC+1 on all, D_E - (FC+1)(E+1) in [{min(gaps):.3f}, {max(gaps):.3f}]')
rng = random.Random(1); count = 0
while count < 150:
    p = rng.choice([.1, .2, .5]); f = [int(rng.random() < p) for _ in range(16)]
    if len(set(f)) < 2: continue
    assert abs(FC(4, f) + 1 - R(4, f)) < 1e-7, f; count += 1
print(f'n=4: {count} random functions, R=FC+1 on all')
