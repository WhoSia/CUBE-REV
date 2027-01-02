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


