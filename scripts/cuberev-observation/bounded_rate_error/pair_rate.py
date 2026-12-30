"""Exact rate of an elimination game with two hypotheses (papers/0.30/20261230_PAIR_RATE.md).

G(s) = min over questions q of G_q(s), G_q(s) = min <p, s> over p >= 0 with <p, u> >= c_q for all replies u of q.
Bounds checked at every state r >= (1, 1) of exact cost tables:
    G(max(r - 1 - N U / 2, 0)) < D(r) if the left side is positive, and D(r) <= min_q (G_q(r - 1) + c_q).
Standard library only, exact fractions.
"""
import random
import sys
from fractions import Fraction as F


def corners(q, c):
    """Points that attain min <p, s> over {p >= 0, <p, u> >= c for u in q}; empty if some u = 0."""
    if any(not any(u) for u in q):
        return []
    lines = [(u, F(c)) for u in q] + [((1, 0), F(0)), ((0, 1), F(0))]
    out = set()
    for i, (u, a) in enumerate(lines):
        for v, b in lines[:i]:
            det = u[0] * v[1] - u[1] * v[0]
            if det:
                p = (F(a * v[1] - b * u[1]) / det, F(b * u[0] - a * v[0]) / det)
                if min(p) >= 0 and all(p[0] * w[0] + p[1] * w[1] >= c for w in q):
                    out.add(p)
    return sorted(out)


def exact_cost(game, top):
    D = {(i, j): 0 for i in range(top + 1) for j in range(top + 1) if not i or not j}
    for i in range(1, top + 1):
        for j in range(1, top + 1):
            D[i, j] = min(c + max(D[max(i - a, 0), max(j - b, 0)] for a, b in q)
                          for q, c in game if all(map(any, q)))
    return D


def check(game, top):
    """Returns (tight upper gap, tight lower gap, range of D - G, bound constant, D table)."""
    pts = [(corners(q, c), c) for q, c in game]
    pts = [(p, c) for p, c in pts if p]
    N, U = len(game), max(max(u) for q, _ in game for u in q)
    C = max(c for _, c in game)
    G_q = lambda p, s: min(x * s[0] + y * s[1] for x, y in p)
    G = lambda s: min(G_q(p, s) for p, _ in pts)
    D, lo, hi = exact_cost(game, top), None, None
    for i in range(1, top + 1):
        for j in range(1, top + 1):
            d, g = D[i, j], G((i, j))
            low = G([max(x - 1 - F(N * U, 2), 0) for x in (i, j)])
            assert d > low or low == 0, ("lower", game, i, j, d, low)
            assert d <= min(G_q(p, (i - 1, j - 1)) + c for p, c in pts), ("upper", game, i, j)
            assert -C * (2 + N * U) <= d - g <= C, ("constant", game, i, j)
            lo = d - g if lo is None else min(lo, d - g)
            hi = d - g if hi is None else max(hi, d - g)
    return lo, hi, C * (2 + N * U), D, G


def random_game(rng, U, cmax):
    while True:
        game = [([tuple(rng.randint(0, U) for _ in range(2)) for _ in range(rng.randint(1, 4))], rng.randint(1, cmax))
                for _ in range(rng.randint(1, 4))]
        if any(all(map(any, q)) for q, _ in game):
            return game


def main():
    two_kink = [([(2, 0), (0, 1)], 1), ([(1, 0), (0, 2)], 1)]
    assert corners(*two_kink[0]) == [(F(1, 2), F(1))] and corners(*two_kink[1]) == [(F(1), F(1, 2))]
    lo, hi, K, _, _ = check(two_kink, 60)
    print(f"two-kink: D - G in [{lo}, {hi}] on 3600 states, theorem constant {K}")

    below = [([(0, 1)], 1), ([(5, 0), (0, 4)], 1), ([(6, 0), (0, 3)], 1)]
    _, _, _, D, G = check(below, 40)
    assert (D[11, 4], G((11, 4))) == (2, F(19, 6))
    print("D >= G - C fails:", below, "at (11, 4): D = 2, G = 19/6")

    rng = random.Random(20261230)
    worst_lo = worst_hi = F(0)
    kinks = refuted_max = refuted_one = states = 0
    for n in range(600):
        game = random_game(rng, rng.randint(1, 4), rng.choice((1, 1, 5, 20)))
        top = 40
        lo, hi, K, D, G = check(game, top)
        states += top * top
        C = max(c for _, c in game)
        worst_lo, worst_hi = min(worst_lo, lo / C), max(worst_hi, hi / C)
        g = [G((t, 40 - t)) for t in range(41)]
        assert all(2 * g[t] >= g[t - 1] + g[t + 1] for t in range(1, 40))
        kinks += any(2 * g[t] != g[t - 1] + g[t + 1] for t in range(1, 40))
        # controls: the rate of the worst usable question, and of the first one, must fail the same bounds somewhere
        usable = [(q, c) for q, c in game if all(map(any, q))]
        for name, val in (("max", lambda s: max(min(x * s[0] + y * s[1] for x, y in corners(q, c)) for q, c in usable)),
                          ("one", lambda s: min(x * s[0] + y * s[1] for x, y in corners(*usable[0])))):
            bad = any(D[r] < val(r) - K for r in ((40, 40), (40, 10), (10, 40)))
            refuted_max += bad and name == "max"
            refuted_one += bad and name == "one"
    print(f"600 random games (1-4 questions, 1-4 replies, hits up to 4, costs up to 20), {states} states: "
          f"all bounds hold; (D - G)/C in [{float(worst_lo):.4g}, {float(worst_hi):.4g}]; {kinks} rates with a kink")
    print(f"controls refuted: worst question instead of best in {refuted_max} games, first question only in {refuted_one}")
    assert refuted_max and refuted_one

    # scaling: D(kr)/k approaches G(r)
    for game in ([([(3, 0), (0, 1), (1, 1)], 2), ([(1, 0), (0, 3)], 3)], [([(2, 1), (0, 3)], 1), ([(1, 2), (3, 0)], 1)]):
        _, _, _, D, G = check(game, 240)
        print("scaling", game, "r = (3, 5): G =", G((3, 5)), " D(kr)/k:",
              " ".join(f"{D[3 * k, 5 * k] / k:.4f}" for k in (3, 12, 48)))


if __name__ == "__main__":
    sys.exit(main())
