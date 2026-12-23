"""Exact rational check of the bounded-gap theorem in papers/0.30/20261223_RESTRICTED_LIAR_RATE.md.
Usage: bounded_potential.py M E families.jsonl stride samples
Builds V, C, K and F(r) = max_{v in V} <v, r+K> - C psi(v) and checks, on random integer states (including negative
coordinates), that some question lowers F by at least 1 for every answer. Also checks f-1 <= D <= F + C m at r = (e+1,...,e+1).
Negative controls: a nonseparating family is rejected; the bare potential f (C = K = 0) fails the one-question test on
the recorded family [1,6,8],[2,4,9] at r = (9,9,9,9), where F must pass. K uses the trial value d0 = 1/60, not the
(possibly smaller) constant of the proof, so this is a test of the mechanism and not of the written constant."""
import itertools, json, random, sys
from fractions import Fraction as Fr

def solve(rows):  # M rows (a, b) of a.x = b; None if singular
    n = len(rows); A = [list(map(Fr, a)) + [Fr(b)] for a, b in rows]
    for c in range(n):
        p = next((i for i in range(c, n) if A[i][c]), None)
        if p is None: return None
        A[c], A[p] = A[p], A[c]; A[c] = [x / A[c][c] for x in A[c]]
        for i in range(n):
            if i != c and A[i][c]: k = A[i][c]; A[i] = [x - k * y for x, y in zip(A[i], A[c])]
    return tuple(r[n] for r in A)

def dot(a, b): return sum(x * y for x, y in zip(a, b))

def normal(points, M):  # primitive integer hyperplane (a, b) through M affinely independent points, else None
    A = [list(p) + [Fr(-1)] for p in points]; piv = []; r = 0
    for c in range(M + 1):
        p = next((i for i in range(r, M) if A[i][c]), None)
        if p is None: continue
        A[r], A[p] = A[p], A[r]; A[r] = [x / A[r][c] for x in A[r]]
        for i in range(M):
            if i != r and A[i][c]: k = A[i][c]; A[i] = [x - k * y for x, y in zip(A[i], A[r])]
        piv.append(c); r += 1
        if r == M: break
    if r < M: return None
    free = next(c for c in range(M + 1) if c not in piv); x = [Fr(0)] * (M + 1); x[free] = Fr(1)
    for i, c in enumerate(piv): x[c] = -A[i][free]
    k = next(abs(v) for v in x if v); return tuple(v / k for v in x[:M]), x[M] / k

class Family:
    def __init__(self, M, Q):
        self.M = M; full = range(M); unit = lambda y: tuple(int(i == y) for i in full)
        self.miss = [[tuple(int(not b >> y & 1) for y in full) for b in q] for q in Q]
        if any(all(any(b >> x & 1 and b >> y & 1 for b in q) for q in Q) for x in full for y in range(x)): raise ValueError('not separating')
        self.ell = sorted({a for q in self.miss for a in q})
        box = [(unit(y), 0) for y in full] + [(unit(y), 1) for y in full]
        P = set()
        for w in itertools.product(*self.miss):
            for rows in itertools.combinations(box + [(a, 1) for a in set(w)], M):
                x = solve(rows)
                if x and all(0 <= v <= 1 for v in x) and all(dot(a, x) <= 1 for a in w): P.add(x)
        self.P = sorted(P); self.R = max(map(sum, P)); H = set()
        for pts in itertools.combinations(self.P, M):
            h = normal(pts, M)
            if h is None: continue
            s = [dot(h[0], p) - h[1] for p in self.P]
            if all(v <= 0 for v in s): H.add(h)
            elif all(v >= 0 for v in s): H.add((tuple(-v for v in h[0]), -h[1]))
        V = set(self.P)
        for rows in itertools.combinations(sorted(H | {(a, 1) for a in self.ell}), M):
            x = solve(rows)
            if x and all(dot(a, x) <= b for a, b in H): V.add(x)
        self.V = sorted(V); m = len(self.ell); self.m = m
        self.C = 1 / min(abs(dot(a, v) - 1) for v in V for a in self.ell if dot(a, v) != 1)
        self.psi = [sum(abs(dot(a, v) - 1) for a in self.ell) for v in self.V]
    def mu(self, q, x): return min(dot(a, x) for a in self.miss[q])
    def setK(self, d0): self.K = self.C * self.m + 1 / d0
    def f(self, r): return max(dot(p, r) for p in self.P)
    def F(self, r): return max(dot(v, r) + self.K * sum(v) - self.C * p for v, p in zip(self.V, self.psi))
    def step(self, g, r):
        t = g(r) - 1
        return any(all(g(tuple(x - y for x, y in zip(r, a))) <= t for a in q) for q in self.miss)

if __name__ == '__main__':
    try: Family(3, [[1, 6]]); raise SystemExit('nonseparating family accepted')
    except ValueError: pass
    G = Family(4, [[1, 6, 8], [2, 4, 9]]); G.setK(Fr(1, 60)); assert G.f((9,) * 4) == 18
    assert not G.step(G.f, (9,) * 4) and G.step(G.F, (9,) * 4); print('controls pass')
    M, E = int(sys.argv[1]), int(sys.argv[2]); rng = random.Random(7); tot = 0; nf = 0; gap = []
    for line in list(open(sys.argv[3]))[::int(sys.argv[4])]:
        d = json.loads(line); G = Family(M, d['q']); nf += 1; G.setK(Fr(1, 60))
        for e, D in enumerate(d['D'][:E + 1]):
            r = (e + 1,) * M; assert G.f(r) == G.R * (e + 1); assert G.f(r) - 1 <= D <= G.F(r) + G.C * G.m; gap.append(D - G.f(r))
        for _ in range(int(sys.argv[5])):
            top = rng.choice([2, 5, 40, 1000]); r = [rng.randint(-top, top) for _ in range(M)]
            if rng.random() < .5: b = rng.randint(1, top); r = [b + rng.randint(-2, 2) for _ in range(M)]
            for y in rng.sample(range(M), 2): r[y] = max(1, abs(r[y]))
            r = tuple(r); tot += 1; assert G.step(G.F, r), (d['q'], r)
    print(f'M={M}: families {nf}, states {tot}, F drops by 1 on all; D - R(e+1) in [{min(gap)}, {max(gap)}]')
