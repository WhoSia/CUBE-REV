#!/usr/bin/env python3
"""Two-hypothesis metric-noise games whose fixed/adaptive ratio is 2 - 2/n.

Model: hypothesis 0 truly answers x0(q) and hypothesis 1 truly answers x1(q); reply a adds
d_q(x_i(q), a) hits to hypothesis i, which dies at r_i hits. A query is (cost, replies),
each reply being its pair of hits. Every metric below is a metric on points of a line.

Family (n >= 2), residuals (n+1, n):
  U: cost 1,   points x0=0, x1=1
  B: cost n-1, points x0=0, x1=n
  E: cost n-1, points x0=0, x1=n+1 and a third reply at 2, hits (2, n-1)
"""
import itertools
from functools import lru_cache


def line_query(cost, x0, x1, others=()):
    return cost, tuple((abs(p - x0), abs(p - x1)) for p in (x0, x1, *others))


def family(n):
    u = line_query(1, 0, 1)
    b = line_query(n - 1, 0, n)
    e = line_query(n - 1, 0, n + 1, (2,))
    return [u, b, e], n + 1, n


def adaptive(queries, a, b):
    @lru_cache(None)
    def value(a, b):
        if a <= 0 or b <= 0:
            return 0
        return min(c + max(value(a - x, b - y) for x, y in replies) for c, replies in queries)
    return value(a, b)


def closes(chosen, a, b):
    """True if every reply word kills a hypothesis (reachable living hit pairs are empty)."""
    alive = {(0, 0)}
    for _, replies in chosen:
        alive = {(s + x, t + y) for s, t in alive for x, y in replies if s + x < a and t + y < b}
    return not alive


def fixed(queries, a, b):
    """Cheapest closing multiset, by exhaustive search."""
    best = float("inf")

    def search(index, chosen, cost):
        nonlocal best
        if cost >= best:
            return
        if closes(chosen, a, b):
            best = cost
            return
        for j in range(index, len(queries)):
            search(j, chosen + [queries[j]], cost + queries[j][0])

    search(0, [], 0)
    return best


def brute_fixed_lower(queries, a, b, limit):
    """Independent check: every multiset of cost < limit has a surviving reply word."""
    stack = [(0, [], 0)]
    while stack:
        index, chosen, cost = stack.pop()
        if not any(
            sum(x for x, _ in word) < a and sum(y for _, y in word) < b
            for word in itertools.product(*(replies for _, replies in chosen))
        ):
            return False
        for j in range(index, len(queries)):
            if cost + queries[j][0] < limit:
                stack.append((j, chosen + [queries[j]], cost + queries[j][0]))
    return True


def main():
    for n in range(2, 41):
        queries, a, b = family(n)
        x, y = adaptive(queries, a, b), fixed(queries, a, b)
        assert (x, y) == (n, 2 * n - 2), (n, x, y)
        _, bq, eq = queries
        assert closes([bq, eq], a, b), n
        if n <= 7:
            assert brute_fixed_lower(queries, a, b, y), n
        if n in (2, 3, 5, 10, 20, 40):
            print(f"n={n} residuals=({a},{b}) A={x} F={y} ratio={y / x:.6f}")
    print("family A=n F=2n-2 verified for n=2..40; reply-word enumeration agrees for n=2..7")

    # Negative controls: the gap needs both the third reply of E and the unit query U.
    u, bq, eq = family(10)[0]
    for name, queries in (("without third reply", [u, bq, (eq[0], eq[1][:2])]),
                          ("without U", [bq, eq])):
        x, y = adaptive(queries, 11, 10), fixed(queries, 11, 10)
        assert x == y, (name, x, y)
        print(f"control n=10 {name}: A=F={x}")


if __name__ == "__main__":
    main()
