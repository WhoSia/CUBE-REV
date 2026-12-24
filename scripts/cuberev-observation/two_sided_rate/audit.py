#!/usr/bin/env python3
"""Checks for 20261224_TWO_SIDED_RATE_THEOREM.md (standard library only, under three minutes).

raise     weighted games: one more residual of a live hypothesis costs at most max c_q.
adversary the protecting adversary of Theorem 2 on identification games, against every questioner:
          a reply as in Lemma 2 always exists, and the forced cost respects the proved bound.
control   the same adversary without protection finds no reply, or forces less.
gpt       independent recomputation of two formulas of the GPT notes of the same day.
"""
import functools
import itertools
import random

INF = 10**9


def cost_table(U, c, f):
    """U[q][a][y] = residual consumed, c[q] = cost of q."""
    M = len(f)

    @functools.lru_cache(None)
    def D(r):
        if len({f[y] for y in range(M) if r[y]}) <= 1:
            return 0
        best = INF
        for q, replies in enumerate(U):
            nxt = {tuple(max(x - h, 0) for x, h in zip(r, u)) for u in replies}
            if r not in nxt:
                best = min(best, c[q] + max(map(D, nxt)))
        return best
    return D


def random_game(rng, M, hit):
    while True:
        U = [[tuple(rng.randint(0, hit) * rng.randint(0, 1) for _ in range(M)) for _ in range(rng.randint(2, 3))]
             for _ in range(rng.randint(2, 4))]
        c = [rng.randint(1, 4) for _ in U]
        f = [rng.randrange(3) for _ in range(M)]
        if len(set(f)) > 1 and all(
                any(all(any(u[y] for y in L) for u in q) for q in U)
                for k in range(2, M + 1) for L in itertools.combinations(range(M), k)
                if len({f[y] for y in L}) > 1):
            return U, c, f


def weighted():
    rng = random.Random(3)
    pairs = tight = 0
    for _ in range(300):
        M = rng.randint(2, 3)
        U, c, f = random_game(rng, M, 3)
        D = cost_table(U, c, f)
        for r in itertools.product(range(6), repeat=M):
            for y in range(M):
                if r[y]:
                    up = D(r[:y] + (r[y] + 1,) + r[y + 1:]) - D(r)
                    assert 0 <= up <= max(c)
                    pairs += 1
                    tight += up == max(c)
    print(f"raise: 300 weighted games, {pairs} pairs, none above max c, {tight} equal to it")


def adversary(sides, M, protect=True):
    """Fewest questions that defeat the adversary of the proof; None if it finds no reply.

    Potential: G_K(s) = sum of the min(3, |K|) largest entries, a subsolution for separating yes/no questions.
    """
    replies = [[frozenset(y for y in range(M) if a >> y & 1), frozenset(y for y in range(M) if not a >> y & 1)]
               for a in sides]

    def normal(r, K, Z):
        Z = Z | {y for y in K - Z if r[y] <= 1} if protect else Z
        while Z and len(K) > 2:                 # dropping a protected hypothesis is free here
            y = min(Z)
            K, Z = K - {y}, Z - {y}
        return K, Z

    @functools.lru_cache(None)
    def play(r, K, Z):
        K, Z = normal(r, K, Z)
        free = K - Z
        if not free or len(K) < 2:
            return 0
        top = sorted(free, key=lambda y: (-r[y], y))[:3]   # s = r + delta on top, p = 1 there, for any delta
        best = INF
        for q in replies:
            ok = [u for u in q if not u & Z and len(u & set(top)) <= 1]
            if not ok:
                return None
            u = ok[0]
            nr = tuple(r[y] - (y in u and y in K) for y in range(M))
            live = frozenset(y for y in K if nr[y] > 0)
            if (nr, live, Z) == (r, K, Z):
                continue
            sub = play(nr, live, Z & live)
            if sub is None:
                return None
            best = min(best, 1 + sub)
        return best
    return lambda r: play(r, frozenset(y for y in range(M) if r[y]), frozenset())


def adversaries():
    rng = random.Random(4)
    games = states = lost = 0
    margin = gap = None
    while games < 60:
        M = rng.randint(3, 4)
        sides = [rng.randrange(1, (1 << M) - 1) for _ in range(rng.randint(2, 5))]
        if len({tuple(a >> y & 1 for a in sides) for y in range(M)}) < M:
            continue
        games += 1
        D = cost_table([[tuple(a >> y & 1 for y in range(M)), tuple(1 - (a >> y & 1) for y in range(M))]
                        for a in sides], [1] * len(sides), list(range(M)))
        good, bad = adversary(sides, M), adversary(sides, M, protect=False)
        for r in itertools.product((0, 2, 5, 9), repeat=M):
            if sum(map(bool, r)) < 2:
                continue
            states += 1
            g, rate = good(r), sum(sorted(r)[-3:])
            assert g is not None and g <= D(r)
            bound = max((rate - M * (1 + d)) / (1 + M / (2 * d)) for d in (.5, 1, 2, 3, 4, 6))
            margin = min(g - bound, margin if margin is not None else g - bound)
            gap = max(rate - g, gap or 0)
            b = bad(r)
            lost += b is None or b < g
    print(f"adversary: {games} games, {states} states, a reply always exists, forced cost - bound >= {margin:.2f}, "
          f"largest (rate - forced cost) = {gap}")
    print(f"control: without protection the adversary fails or does worse at {lost} states")
    assert margin >= 0 and lost


def stationary(U, c, f):
    M = len(f)

    @functools.lru_cache(None)
    def S(r, w):
        if len({f[y] for y in range(M) if r[y]}) <= 1:
            return 0
        best = INF
        for q, replies in enumerate(U):
            worst = 0
            for a in ([w[q]] if w[q] is not None else range(len(replies))):
                n = tuple(max(x - h, 0) for x, h in zip(r, replies[a]))
                v = w[:q] + (a,) + w[q + 1:]
                worst = max(worst, INF if (n, v) == (r, w) else c[q] + S(n, v))
            best = min(best, worst)
        return best
    return lambda r: S(r, (None,) * len(U))


def gpt():
    rng = random.Random(5)
    for _ in range(150):                        # weighted stationary: I <= S <= I + C - c_min
        U, c, f = random_game(rng, rng.randint(2, 3), 2)
        r = tuple(rng.randint(1, 4) for _ in f)
        if len(set(f)) < 2:
            continue
        S = stationary(U, c, f)(r)
        covers = []
        for w in itertools.product(*(range(len(q)) for q in U)):
            best = INF
            for x in itertools.product(range(5), repeat=len(U)):
                cost = sum(a * b for a, b in zip(c, x))
                if cost < best and len({f[y] for y in range(len(f)) if r[y] > sum(
                        n * U[q][w[q]][y] for q, n in enumerate(x))}) <= 1:
                    best = cost
            covers.append(best)
        assert max(covers) <= S <= max(covers) + sum(c) - min(c)
    count = 0
    for n in (2, 3, 4):                         # unit words: changing cost min_B (T - R_B + m_B) - 1
        U = [[tuple(int(j == i) for j in range(n)), tuple(int(j != i) for j in range(n))] for i in range(n)]
        for f in itertools.product(range(n), repeat=n):
            if len(set(f)) < 2:
                continue
            D, S = cost_table(U, [1] * n, f), stationary(U, [1] * n, f)
            for r in itertools.product((1, 2, 4), repeat=n):
                cls = [[r[i] for i in range(n) if f[i] == b] for b in set(f)]
                assert D(r) == min(sum(r) - sum(b) + max(b) for b in cls) - 1
                slope = max(sum(r) - max(map(sum, cls)), max(r))
                assert slope <= S(r) <= slope + n - 2
                count += 1
    print(f"gpt: 150 weighted stationary games and {count} unit-word states agree")


if __name__ == "__main__":
    weighted()
    adversaries()
    gpt()
