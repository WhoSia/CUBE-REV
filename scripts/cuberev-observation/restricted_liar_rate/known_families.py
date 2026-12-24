#!/usr/bin/env python3
"""Rate R and exact game values for two classical question families.

Comparison (cut) questions on M ordered items, and bit questions on 2**n items.
R is computed from the definition of P (one LP per answer word); D(e) by exact
minimax over residual vectors. Needs numpy and scipy. Runs in a few seconds.
"""
import functools
import itertools

from scipy.optimize import linprog


def rate(m, questions):
    best = 0.0
    for word in itertools.product(*[range(len(q)) for q in questions]):
        rows = [[0 if y in questions[i][b] else 1 for y in range(m)]
                for i, b in enumerate(word)]
        res = linprog([-1] * m, A_ub=rows, b_ub=[1] * len(rows),
                      bounds=[(0, 1)] * m, method="highs")
        best = max(best, -res.fun)
    return round(best, 6)


def value(m, questions, e):
    miss = [[tuple(0 if y in b else 1 for y in range(m)) for b in q]
            for q in questions]

    @functools.lru_cache(None)
    def d(r):
        live = [y for y in range(m) if r[y] > 0]
        if len(live) <= 1:
            return 0
        best = 10 ** 9
        for q in miss:
            # skip a question with a reply that costs no live hypothesis
            if any(all(a[y] == 0 for y in live) for a in q):
                continue
            worst = 0
            for a in q:
                v = d(tuple(max(r[y] - a[y], 0) for y in range(m)))
                worst = max(worst, v)
                if worst + 1 >= best:
                    break
            best = min(best, 1 + worst)
        return best

    return d((e + 1,) * m)


def cuts(m):
    return [(frozenset(range(c)), frozenset(range(c, m))) for c in range(1, m)]


def bits(n):
    return [tuple(frozenset(x for x in range(2 ** n) if x >> i & 1 == b)
                  for b in (0, 1)) for i in range(n)]


if __name__ == "__main__":
    print("comparison questions: M, R, [D(e) for e = 0..E]")
    for m, top in [(3, 8), (4, 7), (5, 6), (6, 4)]:
        print(m, rate(m, cuts(m)), [value(m, cuts(m), e) for e in range(top + 1)])
    print("bit questions: n, R, [D(e) for e = 0..E]")
    for n, top in [(1, 6), (2, 6), (3, 4)]:
        got = [value(2 ** n, bits(n), e) for e in range(top + 1)]
        assert got == [(n + 1) * e + n for e in range(top + 1)]
        print(n, rate(2 ** n, bits(n)), got)
    print("bit questions agree with (n+1)e+n (Dhagat-Gacs-Winkler, Theorem 4)")
