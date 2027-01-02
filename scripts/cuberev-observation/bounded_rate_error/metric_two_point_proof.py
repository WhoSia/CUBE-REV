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


