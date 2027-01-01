#!/usr/bin/env python3
"""Two-hypothesis metric-noise games where the best fixed schedule costs more than adaptive play.

Model: hypothesis 1 truly answers 0 and hypothesis 2 truly answers 1 to every query.
Query q has metric distance d_q >= 1 between the two replies and cost c_q, so each
reply adds d_q hits to exactly one hypothesis. Hypothesis i dies at r_i hits.
"""
import itertools
from functools import lru_cache


def adaptive(queries, a, b):
    @lru_cache(None)
    def value(a, b):
        if a <= 0 or b <= 0:
            return 0
        return min(c + max(value(a - d, b), value(a, b - d)) for d, c in queries)
    return value(a, b)


def closes(hits, a, b):
    """True if no split of the replies leaves both hypotheses alive."""
    sums = {0}
    for d in hits:
        sums |= {s + d for s in sums}
    total = sum(hits)
    return not any(s < a and total - s < b for s in sums)


def fixed(queries, a, b):
    """Cheapest closing multiset of queries, by exhaustive search."""
    best = float("inf")

    def search(index, hits, cost):
        nonlocal best
        if cost >= best:
            return
        if closes(hits, a, b):
            best = cost
        elif index < len(queries):
            d, c = queries[index]
            search(index + 1, hits, cost)
            search(index, hits + [d], cost + c)

    search(0, [], 0)
    return best


def brute(queries, a, b):
    """Independent check: all reply words for every ordered multiset, no subset-sum set."""
    limit = fixed(queries, a, b)
    best = None
    stack = [(0, (), 0)]
    while stack:
        index, hits, cost = stack.pop()
        if cost > limit:
            continue
        if all(
            sum(d for d, side in zip(hits, word) if side == 0) >= a
            or sum(d for d, side in zip(hits, word) if side == 1) >= b
            for word in itertools.product((0, 1), repeat=len(hits))
        ):
            best = cost if best is None else min(best, cost)
            continue
        for j in range(index, len(queries)):
            stack.append((j, hits + (queries[j][0],), cost + queries[j][1]))
    return best


def family(k):
    """Residuals (k+1, 2k), query distances 1, k, 2k-1, cost equal to distance."""
    return [(d, d) for d in sorted({1, k, 2 * k - 1})], k + 1, 2 * k


def main():
    for k in range(2, 41):
        queries, a, b = family(k)
        x, y = adaptive(queries, a, b), fixed(queries, a, b)
        assert (x, y) == (2 * k + 1, 3 * k), (k, x, y)
        if k <= 4:
            assert brute(queries, a, b) == y, k
        if k in (2, 3, 4, 10, 20, 40):
            print(f"k={k} residuals=({a},{b}) A={x} F={y} ratio={y / x:.6f}")
    print("family A=2k+1 F=3k verified for k=2..40; brute force agrees for k=2..4")

    # Negative controls: without either large query the gap disappears.
    queries, a, b = family(2)
    for drop in (2, 3):
        rest = [q for q in queries if q[0] != drop]
        x, y = adaptive(rest, a, b), fixed(rest, a, b)
        assert x == y, (drop, x, y)
        print(f"control without d={drop}: A=F={x}")

    # A larger ratio found by hill climbing (a lower bound, no completeness claim).
    queries, a, b = [(1, 1), (23, 23), (12, 12)], 13, 24
    assert (adaptive(queries, a, b), fixed(queries, a, b)) == (25, 36)
    print("k=12 instance A=25 F=36")


if __name__ == "__main__":
    main()
