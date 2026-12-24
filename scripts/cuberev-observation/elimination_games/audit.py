#!/usr/bin/env python3
"""Exact checks for 20261224_GENERAL_ELIMINATION_GAMES.md (standard library only).

A reply to a question is an arbitrary set of hypotheses for which it is wrong. On random games:
one more residual of a live hypothesis costs at most one question; D(m r) + 1 <= m (D(r) + 1) is
counted and does fail. Then the game of the Lean counterexample is evaluated for multiples of its state,
and the example of the lower certificate is compared with exact costs.
"""
import functools
import itertools
import random


def game(U, f):
    M = len(f)

    @functools.lru_cache(None)
    def D(r):
        if len({f[y] for y in range(M) if r[y]}) <= 1:
            return 0
        best = 10**6
        for q in U:
            nxt = {tuple(max(r[y] - (u >> y & 1), 0) for y in range(M)) for u in q}
            if r not in nxt:
                best = min(best, 1 + max(map(D, nxt)))
        return best
    return D


def main():
    rng = random.Random(1)
    games = pairs = states = fails = worst = excess = 0
    while games < 400:
        M = rng.randint(2, 4)
        U = [[rng.randrange(1 << M) for _ in range(rng.randint(2, 3))] for _ in range(rng.randint(1, 4))]
        f = [rng.randrange(rng.randint(2, 3)) for _ in range(M)]
        if len(set(f)) < 2:
            continue
        D = game(U, f)
        if D((6,) * M) >= 10**6:
            continue
        games += 1
        for r in itertools.product(range(4), repeat=M):
            d = D(r)
            if not d:
                continue
            for m in (2, 3, 4):
                states += 1
                over = D(tuple(m * x for x in r)) + 1 - m * (d + 1)
                fails += over > 0
                excess = max(excess, over)
            for y in range(M):
                if r[y]:
                    pairs += 1
                    worst = max(worst, D(r[:y] + (r[y] + 1,) + r[y + 1:]) - d)
    print(f"raise: games {games}, pairs {pairs}, largest increase {worst}")
    print(f"scaling: states {states}, violations {fails}, largest excess {excess}")
    assert worst <= 1 and fails
    # costs of the two replies to the three questions, as bit sets
    D = game([[6, 5], [13, 2], [8, 8]], [0, 1, 0, 0])
    values = [D(tuple(k * x for x in (1, 3, 2, 1))) for k in range(1, 17)]
    print("counterexample: D(k r), k = 1..16:", values)
    assert values == [5 * k - 2 for k in range(1, 17)]
    # every hypothesis has at least one correct reply, and scaling still fails
    U = [[15, 14, 1], [8, 5], [2, 4, 12], [11, 0]]
    assert all(any(not u >> y & 1 for u in q) for q in U for y in range(4))
    D = game(U, [0, 1, 0, 1])
    print("at least one correct reply: D(r), D(2r) =", D((2, 3, 2, 2)), D((4, 6, 4, 4)))



def lower():
    """Theorem 4, example: identification with any separating yes/no questions."""
    rng = random.Random(2)
    games = states = 0
    low = 10**6
    while games < 300:
        M = rng.randint(3, 5)
        sides = [rng.randrange(1, (1 << M) - 1) for _ in range(rng.randint(2, 6))]
        if len({tuple(a >> y & 1 for a in sides) for y in range(M)}) < M:
            continue
        games += 1
        D = game([[a, (1 << M) - 1 - a] for a in sides], list(range(M)))
        for r in itertools.product(range(5), repeat=M):
            if sum(map(bool, r)) >= 2:
                states += 1
                low = min(low, D(r) - sum(sorted(r)[-3:]))
    print(f"lower: games {games}, states {states}, smallest D(r) - (three largest) = {low}")
    assert low >= -1


if __name__ == "__main__":
    main()
    lower()
