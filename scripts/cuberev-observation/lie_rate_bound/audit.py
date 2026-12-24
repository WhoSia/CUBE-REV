#!/usr/bin/env python3
"""Exact checks for 20261224_LIE_RATE_SQUARE_ROOT_BOUND.md (parts 1 and 2 use the standard library only).

1. lip: D(r + e_y) <= D(r) + 1 for live y, on full tables of exact game values of random functions.
   Control: the same inequality for a dead y must fail.
2. sta: stationary wrong replies, S(m r) <= m S(r), by exact game values.
3. pot: the touching lemma and the potential strategy, for identification families where the rate of every state
   is the support function of P (20261223_RESTRICTED_LIAR_RATE.md). Needs numpy and scipy; floating point.
"""
import functools, itertools, random, sys


def game(words, f):
    n, M = len(words[0]), len(words)
    moves = []
    for q in range(n):
        moves.append(sorted({tuple(int(w[q] != a) for w in words) for a in {w[q] for w in words}}))

    @functools.lru_cache(None)
    def D(r):
        if len({f[y] for y in range(M) if r[y]}) <= 1:
            return 0
        best = 10**9
        for mv in moves:
            nxt = {tuple(max(a - b, 0) for a, b in zip(r, u)) for u in mv}
            if r not in nxt:
                best = min(best, 1 + max(map(D, nxt)))
        return best
    return D


def rand_function(rng, n, alph, M, vals):
    while True:
        words = rng.sample(list(itertools.product(range(alph), repeat=n)), M)
        f = [rng.randrange(vals) for _ in words]
        if len(set(f)) > 1:
            return words, f


def lip(rng):
    pairs = worst = dead = 0
    for n, alph, M, vals, top, count in [(3, 2, 4, 2, 5, 60), (4, 2, 5, 2, 3, 60), (3, 3, 5, 3, 3, 60), (4, 2, 6, 2, 2, 40), (2, 5, 4, 4, 4, 40)]:
        for _ in range(count):
            words, f = rand_function(rng, n, alph, M, vals)
            D = game(words, f)
            for r in itertools.product(range(top + 1), repeat=M):
                for y in range(M):
                    inc = D(r[:y] + (r[y] + 1,) + r[y + 1:]) - D(r)
                    if r[y]:
                        pairs += 1
                        worst = max(worst, inc)
                        assert inc <= 1, (words, f, r, y)
                    else:
                        dead = max(dead, inc)
    assert dead > 1
    print("lip: pairs", pairs, "largest increase", worst, "| control, dead y:", dead)


def sta(rng):
    checks = tight = 0
    for n, alph, M, vals, top, count in [(3, 2, 4, 2, 2, 60), (4, 2, 5, 2, 2, 25), (3, 3, 4, 3, 2, 40)]:
        for _ in range(count):
            words, f = rand_function(rng, n, alph, M, vals)

            @functools.lru_cache(None)
            def S(r, fixed):  # fixed[q]: the one reply this question gives, None if not asked yet
                if len({f[y] for y in range(M) if r[y]}) <= 1:
                    return 0
                best = 10**9
                for q in range(n):
                    opts = {w[q] for w in words} if fixed[q] is None else {fixed[q]}
                    val = 0
                    for a in opts:
                        r2 = tuple(max(x - (w[q] != a), 0) for x, w in zip(r, words))
                        g2 = fixed[:q] + (a,) + fixed[q + 1:]
                        if r2 == r and g2 == fixed:
                            val = 10**9
                            break
                        val = max(val, 1 + S(r2, g2))
                    best = min(best, val)
                return best
            for r in itertools.product(range(1, top + 1), repeat=M):
                base = S(r, (None,) * n)
                for m in (2, 3):
                    v = S(tuple(m * x for x in r), (None,) * n)
                    assert v <= m * base, (words, f, r, m)
                    checks += 1
                    tight += v == m * base
    print("sta: checks", checks, "with equality", tight)


def pot(M, delta, top):
    import numpy as np
    from scipy.optimize import minimize
    qs = [c for k in range(1, M // 2 + 1) for c in itertools.combinations(range(M), k) if k * 2 < M or 0 in c]
    moves = [[np.array([float(y not in c) for y in range(M)]), np.array([float(y in c) for y in range(M)])] for c in qs]

    @functools.lru_cache(None)
    def vertices(L):
        rows = [np.vstack([m[i][list(L)] for m, i in zip(moves, w)]) for w in itertools.product((0, 1), repeat=len(qs))]
        out, k = set(), len(L)
        for A in {tuple(sorted({tuple(x) for x in R if x.any()})) for R in rows}:
            H = np.array(list(A) + [tuple(-np.eye(k)[i]) for i in range(k)] + [tuple(np.eye(k)[i]) for i in range(k)])
            b = np.array([1.0] * len(A) + [0.0] * k + [1.0] * k)
            for idx in itertools.combinations(range(len(H)), k):
                if abs(np.linalg.det(H[list(idx)])) > 1e-9:
                    x = np.linalg.solve(H[list(idx)], b[list(idx)])
                    if (H @ x <= b + 1e-9).all():
                        out.add(tuple(np.round(x, 9)))
        return np.array([v for v in out if not any(v != u and all(a <= b for a, b in zip(v, u)) for u in out)])

    def G(r):
        L = tuple(y for y in range(M) if r[y] > 0)
        return 0.0 if len(L) < 2 else float((vertices(L) @ np.array([r[y] for y in L])).max())

    worst = [9.0]

    @functools.lru_cache(None)
    def move(r):
        L = tuple(y for y in range(M) if r[y] > 0)
        V, x = vertices(L), np.array([float(r[y]) for y in L])
        k = len(L)
        res = minimize(lambda z: z[-1] + ((x - z[:k]) ** 2).sum() / (2 * delta), np.append(x, (V @ x).max()),
                       jac=lambda z: np.append((z[:k] - x) / delta, 1.0), method="SLSQP", bounds=[(0, None)] * k + [(None, None)],
                       constraints={"type": "ineq", "fun": lambda z: z[-1] - V @ z[:k], "jac": lambda z: np.hstack([-V, np.ones((len(V), 1))])},
                       options={"ftol": 1e-13, "maxiter": 500})
        s, p = res.x[:k], (x - res.x[:k]) / delta
        assert p.max() <= 1 + 1e-4, (r, p)
        def score(q):  # smallest drop p.u over replies that do not hit a hypothesis with s_y = 0
            return min([9.0] + [float(p @ u[list(L)]) for u in moves[q] if not any(u[y] and s[i] < 1e-5 for i, y in enumerate(L))])
        q = max(range(len(qs)), key=score)
        worst[0] = min(worst[0], score(q))
        return q

    @functools.lru_cache(None)
    def cost(r):
        if sum(x > 0 for x in r) < 2:
            return 0
        u = moves[move(r)]
        nxt = [tuple(int(max(a - b, 0)) for a, b in zip(r, v)) for v in u]
        assert r not in nxt, r
        return 1 + max(map(cost, nxt))
    exact = game(tuple(tuple(int(y in c) for c in qs) for y in range(M)), list(range(M)))
    for k in range(4, top + 1, 4):
        r = (k,) * M
        g = G(r)
        bound = g / (1 - M / (2 * delta)) + M * delta
        assert g - 1 <= exact(r) <= cost(r) <= bound
        print(f"pot: M={M} delta={delta} r={k}: rate {g:g}, exact {exact(r)}, potential strategy {cost(r)}, bound {bound:.1f}")
    print(f"pot: states {move.cache_info().currsize}, smallest guaranteed drop {worst[0]:.5f} (lemma: 1)")
    assert worst[0] > 1 - 1e-3


if __name__ == "__main__":
    rng = random.Random(20261224)
    lip(rng)
    sta(rng)
    if "pot" in sys.argv[1:]:
        pot(3, 2.0, 12)
        pot(4, 3.0, 12)
