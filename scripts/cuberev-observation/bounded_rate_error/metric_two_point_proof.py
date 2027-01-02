"""Exact checks for the written two-hypothesis proof (2027-01-02).

Model: metric-noise addendum assumptions (A1)-(A4).  Two hypotheses truly answer
0 and 1 to every query; replies are truthful and d_q is an integer pseudometric.
For the two-reply family each query has distance d_q between the two true
answers, cost c_q, and its two replies add (d_q, 0) or (0, d_q) hits.

Written theorem (paper section "Written proof of the two-hypothesis family"):
for every integer k >= 2, residuals (k+1, 2k) and queries (d, c) = (1, 1),
(k, k), (2k-1, 2k-1) have exact adaptive value A = 2k+1 and exact minimum
fixed cost F_int = 3k, so F_int/A = 3k/(2k+1) tends to 3/2.

This court reproduces A and F_int two independent ways:
  (1) residual dynamic programme and subset-sum count search (fast, k=2..40);
  (2) metric_gap.solve on the M=2 game and exhaustive multiset cost search with
      reply-word closure test (k=2..8), plus raw reply-word enumeration k=2..4.
It also checks the negative controls (dropping any one query collapses the
ratio to 1) and a three-reply metric game whose ratio is exactly 3/2.
"""
import os
import sys
from fractions import Fraction
from itertools import product

import metric_gap as mg


# ---------------------------------------------------------------- approach (1)

def adaptive_residual(Q, a, b):
    """A by dynamic programme on remaining residuals.  Q: list of (d, c)."""
    V = [[0] * (b + 1) for _ in range(a + 1)]
    for i in range(1, a + 1):
        for j in range(1, b + 1):
            V[i][j] = min(c + max(V[max(0, i - d)][j], V[i][max(0, j - d)])
                          for d, c in Q)
    return V[a][b]


def _closes_at(T, mask, a, b):
    """True iff no subset sum lies in [T-b+1, a-1] (mask bit s = sum s present)."""
    lo, hi = max(0, T - b + 1), min(a - 1, T)
    if lo > hi:
        return True
    return ((mask >> lo) & ((1 << (hi - lo + 1)) - 1)) == 0


def fixed_subset(Q, a, b):
    """Cheapest closing multiset (cost = sum c_q); exhaustive count-vector search."""
    Q = sorted(Q, key=lambda q: Fraction(q[1], q[0]))
    n, best = len(Q), 10 ** 9

    def rec(i, T, cost, mask):
        nonlocal best
        if cost >= best:
            return
        if _closes_at(T, mask, a, b):
            best = cost
            return
        if i == n:
            return
        d, c = Q[i]
        rec(i + 1, T, cost, mask)
        k, m, t = 1, mask, T
        while cost + k * c < best:
            m |= m << d
            t += d
            if _closes_at(t, m, a, b):
                best = min(best, cost + k * c)
                break
            rec(i + 1, t, cost + k * c, m)
            k += 1

    rec(0, 0, 0, 1)
    return best


# ---------------------------------------------------------------- approach (2)

def as_metric_game(Q):
    """Two-reply game in metric_gap format: reply 0 is truthful for hyp 0."""
    xs, ds, cs = [], [], []
    for d, c in Q:
        xs.append([0, 1])
        ds.append([[0, d], [d, 0]])
        cs.append(c)
    return xs, ds, cs


def fixed_words(Q, a, b, cap):
    """Minimum cost of a closing multiset with cost <= cap, by words via mg.closes."""
    xs, ds, cs = as_metric_game(Q)
    best, n = None, len(Q)
    counts = [0] * n

    def rec(q, spent):
        nonlocal best
        if q == n:
            if best is not None and spent >= best:
                return
            sched = [i for i, k in enumerate(counts) for _ in range(k)]
            if mg.closes(xs, ds, sched, (a, b), (0, 1)):
                best = spent
            return
        for k in range((cap - spent) // cs[q] + 1):
            counts[q] = k
            rec(q + 1, spent + k * cs[q])
        counts[q] = 0

    rec(0, 0)
    return best


def fixed_raw_words(Q, a, b, cap):
    """Raw reply-word enumeration: every multiset, every word in {0,1}^copies."""
    best, n = None, len(Q)
    counts = [0] * n

    def rec(q, spent):
        nonlocal best
        if q == n:
            if best is not None and spent >= best:
                return
            dists = [Q[i][0] for i, k in enumerate(counts) for _ in range(k)]
            for word in product((0, 1), repeat=len(dists)):
                h0 = sum(d for d, w in zip(dists, word) if w == 1)
                h1 = sum(d for d, w in zip(dists, word) if w == 0)
                if h0 < a and h1 < b:
                    return
            best = spent
            return
        for k in range((cap - spent) // Q[q][1] + 1):
            counts[q] = k
            rec(q + 1, spent + k * Q[q][1])
        counts[q] = 0

    rec(0, 0)
    return best


# ---------------------------------------------------------- multi-symbol check

def check_metric_replies(replies):
    """Validate that the reply hit vectors come from an integer pseudometric.

    Replies are hit pairs (u, v) on hypotheses 0 and 1.  The sup pseudometric
    d(p, q) = max(|u_p-u_q|, |v_p-v_q|) is a metric; hypothesis i answers by the
    unique zero-hit reply x_i, and d(x_i, a) must equal the hit of a on i.
    """
    k = len(replies)
    D = [[max(abs(replies[p][0] - replies[q][0]), abs(replies[p][1] - replies[q][1]))
          for q in range(k)] for p in range(k)]
    for p in range(k):
        for q in range(k):
            assert D[p][q] == D[q][p]
            assert all(D[p][q] <= D[p][m] + D[m][q] for m in range(k))
        assert D[p][p] == 0
    x = [next(a for a in range(k) if replies[a][i] == 0) for i in (0, 1)]
    assert x[0] != x[1]
    for i in (0, 1):
        assert all(D[x[i]][a] == replies[a][i] for a in range(k))
    return D, x


def adaptive_general(queries, a, b):
    V = [[0] * (b + 1) for _ in range(a + 1)]
    for i in range(1, a + 1):
        for j in range(1, b + 1):
            best = 10 ** 9
            for c, vecs in queries:
                w = max(V[max(0, i - u)][max(0, j - v)] for u, v in vecs)
                best = min(best, c + w)
            V[i][j] = best
    return V[a][b]


def fixed_general_words(queries, a, b, cap):
    """Exact minimum cost closing multiset with cost <= cap, raw reply enumeration."""
    best = [None]

    def ok(mult):
        for choices in product(*[queries[q][1] for q in mult]):
            h0 = sum(v[0] for v in choices)
            h1 = sum(v[1] for v in choices)
            if h0 < a and h1 < b:
                return False
        return True

    def rec(i, spent, mult):
        if i == len(queries):
            if spent and (best[0] is None or spent < best[0]) and ok(mult):
                best[0] = spent
            return
        c = queries[i][0]
        k = 0
        while spent + k * c <= cap:
            rec(i + 1, spent + k * c, mult + [i] * k)
            k += 1

    rec(0, 0, [])
    return best[0]


