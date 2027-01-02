"""Search for two-hypothesis metric-noise games with F_int/A > 3/2 (2027-01-02).

Model: metric-noise addendum assumptions (A1)-(A4) with M = 2 hypotheses.  Every
query has a cost c > 0 and an integer pseudometric reply space whose reply hit
vectors (u, v) on the two hypotheses contain the two truthful replies (0, D) and
(D, 0), D >= 1, and satisfy |u - v| <= D <= u + v.

The proven family (k+1, 2k), (d, c) = (1, 1), (k, k), (2k-1, 2k-1) has
A = 2k+1, F_int = 3k, ratio 3k/(2k+1) -> 3/2.  This search asks whether any
M = 2 game exceeds 3/2.  Four exhaustive sweeps and two seeded searches cover:

  (1) two replies, cost = distance, every coin set S subset of {1..9} with
      1 in S, slacks p <= q <= 12 (residuals a = p+1, b = q+1);
  (2) two replies, arbitrary costs (d, c) in {1..6}^2, every 3-query game,
      2 <= a <= b <= 10;
  (3) two replies, arbitrary costs (d, c) in {1..5}^2, every 4-query game,
      2 <= a <= b <= 9;
  (4) multi-symbol replies, D in {1, 2} with every extra reply vector and
      c in {1, 2, 3}, every 1-, 2- and 3-query game, 2 <= a <= b <= 7;
  (5) seeded random two-reply games, 2..5 queries, d, c <= 16, residuals <= 14;
  (6) seeded random multi-symbol games, 2..3 queries, D <= 3, c <= 4,
      residuals <= 8.

  (7) the three-point line-metric family of the paper section above,
      recomputed independently for n = 2..10 (A = n, F_int = 2n-2).

All values are exact finite computations (dynamic programme for A, exhaustive
multiset search for F_int); nothing here is an upper-bound proof.  No game above
3/2 appears among two-reply games in ranges (1)-(3), (5), nor in the small
multi-symbol ranges (4), (6).  The three-point line-metric family (7) exceeds
3/2 from n = 3 and tends to 2, so sup_{M=2} F_int/A = 2; the third reply point
and distances/costs growing with n lie outside ranges (4) and (6).
"""
import heapq
import os
import sys
from fractions import Fraction
from itertools import combinations
from random import Random

INF = 10 ** 9
LOG = []


def emit(line):
    LOG.append(line)


# ------------------------------------------------------------- two-reply court

def adap_table(Q, amax, bmax):
    """Q: list of (d, c).  A[a][b] by dynamic programme."""
    V = [[0] * (bmax + 1) for _ in range(amax + 1)]
    for a in range(1, amax + 1):
        for b in range(1, bmax + 1):
            best = INF
            for d, c in Q:
                w = V[max(0, a - d)][b]
                if V[a][max(0, b - d)] > w:
                    w = V[a][max(0, b - d)]
                if c + w < best:
                    best = c + w
            V[a][b] = best
    return V


def closes_interval(T, mask, a, b):
    lo, hi = max(0, T - b + 1), min(a - 1, T)
    if lo > hi:
        return True
    return ((mask >> lo) & ((1 << (hi - lo + 1)) - 1)) == 0


def fixed_two_reply(Q, a, b, ub):
    """Exact minimum closing cost (capped at ub) by count-vector search."""
    Q = sorted(Q, key=lambda q: Fraction(q[1], q[0]))
    n, best = len(Q), ub

    def rec(i, T, cost, mask):
        nonlocal best
        if cost >= best:
            return
        if closes_interval(T, mask, a, b):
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
            if closes_interval(t, m, a, b):
                best = min(best, cost + k * c)
                break
            rec(i + 1, t, cost + k * c, m)
            k += 1

    rec(0, 0, 0, 1)
    return best


def ub_two_reply(Q, a, b):
    return min(c * ((a + b - 1 + d - 1) // d) for d, c in Q)


def sweep_two_reply(games, amax, bmax, label):
    """Exhaustive sweep; returns (best Fraction, number of records beaten)."""
    best, records = Fraction(1), 0
    for Q in games:
        Q = tuple(sorted(Q))
        V = adap_table(Q, amax, bmax)
        for a in range(2, amax + 1):
            for b in range(a, bmax + 1):
                A = V[a][b]
                if A >= INF or A <= 0:
                    continue
                u = ub_two_reply(Q, a, b)
                if Fraction(u, A) <= best:
                    continue
                F = fixed_two_reply(Q, a, b, u)
                r = Fraction(F, A)
                if r > best:
                    best = r
                    records += 1
                    emit(f"  record [{label}] Q={Q} r=({a},{b}) A={A} F={F} "
                         f"ratio={r} ({float(r):.4f})")
    return best, records


# --------------------------------------------------------- multi-reply court

def adaptive_general(queries, amax, bmax):
    """queries: tuple of (c, vectors) with vectors a tuple of (u, v) hit pairs."""
    V = [[0] * (bmax + 1) for _ in range(amax + 1)]
    for a in range(1, amax + 1):
        for b in range(1, bmax + 1):
            best = INF
            for c, vecs in queries:
                w = max(V[max(0, a - u)][max(0, b - v)] for u, v in vecs)
                if c + w < best:
                    best = c + w
            V[a][b] = best
    return V


def fixed_general(queries, a, b, state_cap=200000):
    """Exact F_int by Dijkstra over sets of surviving aggregate hit pairs."""
    start = frozenset({(0, 0)})
    dist = {start: 0}
    pq = [(0, start)]
    while pq:
        cost, st = heapq.heappop(pq)
        if cost > dist.get(st, INF):
            continue
        if not st:
            return cost
        if len(dist) > state_cap:
            return INF
        for c, vecs in queries:
            ns = set()
            for U, V in st:
                for u, v in vecs:
                    if U + u < a and V + v < b:
                        ns.add((U + u, V + v))
            ns = frozenset(ns)
            nd = cost + c
            if nd < dist.get(ns, INF):
                dist[ns] = nd
                heapq.heappush(pq, (nd, ns))
    return INF


def ub_general(queries, a, b):
    return min(c * ((a + b - 1 + ms - 1) // ms)
               for c, vecs in queries for ms in [min(u + v for u, v in vecs)])


