"""Lower constant of the two-hypothesis rate theorem (papers/0.30/20261230_PAIR_RATE.md, open question b).

Theorem 1 there gives D(r) >= G(r) - C(2 + NU). This script checks explicit unit-cost games whose deficit
G(r) - D(r) is larger than the 7/6 C recorded by the pair note's hill climb, using exact cost tables and exact
fractions (functions reused from pair_rate.py). Standard library only.
"""
import functools
import sys
from fractions import Fraction as F

from pair_rate import corners, exact_cost

SEVEN_SIXTHS = [([(0, 1)], 1), ([(5, 0), (0, 4)], 1), ([(6, 0), (0, 3)], 1)]
FOUR_THIRDS = [([(6, 8), (3, 4), (3, 3)], 1), ([(6, 0), (0, 6)], 1), ([(0, 5), (7, 6), (7, 0)], 1)]
NINE_QUARTERS = [([(0, 6), (9, 0)], 1), ([(1, 4), (4, 2), (10, 8), (11, 11)], 1), ([(3, 4)], 1),
                 ([(0, 7), (7, 0), (6, 9), (4, 12)], 1), ([(12, 1), (0, 5), (4, 10), (5, 5)], 1),
                 ([(5, 0), (0, 9), (11, 4)], 1)]
SEVEN_THIRDS = [([(0, 6), (9, 0), (5, 8)], 1), ([(1, 2), (9, 12)], 1), ([(1, 6), (0, 11), (2, 2)], 1),
                ([(0, 7), (7, 0), (3, 6), (9, 3)], 1), ([(12, 1), (0, 5), (5, 10), (12, 8)], 1),
                ([(5, 0), (0, 10), (10, 5)], 1), ([(0, 0), (2, 2), (9, 12), (8, 11)], 1), ([(3, 0), (3, 5)], 1),
                ([(4, 4), (2, 5), (0, 4)], 1), ([(2, 0), (1, 6)], 1)]


def rate(game):
    pts = [p for p in (corners(q, c) for q, c in game) if p]
    return lambda s: min(min(x * s[0] + y * s[1] for x, y in p) for p in pts)


def worst(game, top):
    """Largest G(r) - D(r) over 1 <= r <= top and the first state attaining it; also checks Theorem 1 part 2."""
    G, D = rate(game), exact_cost(game, top)
    N, U = len(game), max(max(u) for q, _ in game for u in q)
    best, arg = None, None
    for i in range(1, top + 1):
        for j in range(1, top + 1):
            s = [max(x - 1 - F(N * U, 2), 0) for x in (i, j)]
            assert D[i, j] > G(s) or G(s) == 0, ("theorem 1 lower bound", game, i, j)
            d = G((i, j)) - D[i, j]
            if best is None or d > best:
                best, arg = d, (i, j)
    return best, arg, D, G


def recursive_cost(game, r):
    """Second implementation of D (memoised recursion, not the table of pair_rate.py)."""
    @functools.lru_cache(None)
    def d(a, b):
        if a <= 0 or b <= 0:
            return 0
        return min(c + max(d(a - x, b - y) for x, y in q) for q, c in game if all(map(any, q)))
    sys.setrecursionlimit(max(10000, 4 * sum(r)))
    return d(*r)


def main():
    # control: the pair note's game reaches exactly 7/6, so the test "deficit > 7/6" must fail on it
    d, arg, _, _ = worst(SEVEN_SIXTHS, 40)
    assert (d, arg) == (F(7, 6), (11, 4)), (d, arg)
    assert not d > F(7, 6)
    print(f"control seven-sixths: max G - D = {d} at {arg} (does not exceed 7/6)")

    d, arg, D, G = worst(FOUR_THIRDS, 100)
    assert (d, arg) == (F(4, 3), (28, 28)), (d, arg)
    ks = [k for k in range(28, 101, 3) if G((k, k)) - D[k, k] == F(4, 3)]
    assert ks == list(range(28, 101, 3)), ks
    print(f"four-thirds: max G - D = {d} at {arg}; G - D = 4/3 at (k, k) for every k = 28, 31, ..., 100")

    d, arg, D, G = worst(NINE_QUARTERS, 140)
    assert (d, arg) == (F(9, 4), (67, 89)), (d, arg)
    print(f"nine-quarters (N = 6, U = 12): max G - D = {d} at {arg} on 1..140, D = {D[arg]}, G = {G(arg)}; "
          f"so D >= G - 2C is false")
    assert recursive_cost(NINE_QUARTERS, arg) == D[arg]

    d, arg, D, G = worst(SEVEN_THIRDS, 100)
    assert (d, arg) == (F(7, 3), (73, 98)), (d, arg)
    assert recursive_cost(SEVEN_THIRDS, arg) == D[arg]
    print(f"seven-thirds (N = 10, U = 12): max G - D = {d} at {arg} on 1..100, D = {D[arg]}, G = {G(arg)}")


if __name__ == "__main__":
    sys.exit(main())
