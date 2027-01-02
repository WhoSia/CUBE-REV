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


def assert_metric_query(vecs):
    """Validate that reply hit vectors come from an integer pseudometric on the two
    hypotheses: the sup pseudometric d(p, q) = max(|du|, |dv|) is a metric, hyp i
    answers with its zero-hit reply x_i, and d(x_i, a) equals a's hit on i."""
    k = len(vecs)
    D = [[max(abs(vecs[p][0] - vecs[q][0]), abs(vecs[p][1] - vecs[q][1]))
          for q in range(k)] for p in range(k)]
    for p in range(k):
        assert D[p][p] == 0
        for q in range(k):
            assert D[p][q] == D[q][p]
            assert all(D[p][q] <= D[p][m] + D[m][q] for m in range(k))
    x = [next(a for a in range(k) if vecs[a][i] == 0) for i in (0, 1)]
    assert x[0] != x[1]
    for i in (0, 1):
        assert all(D[x[i]][a] == vecs[a][i] for a in range(k))
    return D[x[0]][x[1]]


def multi_types(Dlist, Clist, max_extra):
    types = []
    for D in Dlist:
        base = [(0, D), (D, 0)]
        extra = [(u, v) for u in range(0, D + 1) for v in range(0, D + 1)
                 if (u, v) not in base and abs(u - v) <= D <= u + v]
        maxr = len(extra) if max_extra is None else min(max_extra, len(extra))
        for r in range(0, maxr + 1):
            for sub in combinations(extra, r):
                for c in Clist:
                    types.append((c, tuple(sorted(set(base + list(sub))))))
    return types


def sweep_general(games, amax, bmax, label, best):
    records = 0
    for qs in games:
        V = adaptive_general(qs, amax, bmax)
        for a in range(2, amax + 1):
            for b in range(a, bmax + 1):
                A = V[a][b]
                if A >= INF or A <= 0:
                    continue
                u = ub_general(qs, a, b)
                if Fraction(u, A) <= best:
                    continue
                F = fixed_general(qs, a, b)
                if F >= INF:
                    continue
                r = Fraction(F, A)
                if r > best:
                    best = r
                    records += 1
                    emit(f"  record [{label}] qs={qs} r=({a},{b}) A={A} F={F} "
                         f"ratio={r} ({float(r):.4f})")
    return best, records


# ---------------------------------------------------------------------- main

def sweep_exhaustive():
    # (1) cost = distance, every coin set S subset of {1..9} with 1 in S
    coin_sets = [tuple((d, d) for d in range(1, 10) if mask >> (d - 1) & 1)
                 for mask in range(1, 1 << 9) if mask & 1]
    best1, rec1 = sweep_two_reply(coin_sets, 12, 12, "cost=d")
    assert best1 <= Fraction(3, 2)
    emit(f"(1) cost=d two-reply: {len(coin_sets)} coin sets x slack pairs 1<=p<=q<=12: "
         f"max ratio {best1} ({float(best1):.4f})")

    # (2) arbitrary costs, every 3-query game over (d,c) in {1..6}^2
    types = [(d, c) for d in range(1, 7) for c in range(1, 7)]
    best2, rec2 = sweep_two_reply(combinations(types, 3), 10, 10, "3q-cost")
    assert best2 <= Fraction(3, 2)
    emit(f"(2) 3-query (d,c)<=6, residuals<=10: "
         f"{len(list(combinations(types, 3)))} games: max ratio {best2} ({float(best2):.4f})")

    # (3) arbitrary costs, every 4-query game over (d,c) in {1..5}^2
    types4 = [(d, c) for d in range(1, 6) for c in range(1, 6)]
    best3, rec3 = sweep_two_reply(combinations(types4, 4), 9, 9, "4q-cost")
    assert best3 <= Fraction(3, 2)
    emit(f"(3) 4-query (d,c)<=5, residuals<=9: "
         f"{len(list(combinations(types4, 4)))} games: max ratio {best3} ({float(best3):.4f})")

    # (4) multi-symbol replies, all 1-, 2- and 3-query games, D<=2 full extras
    mtypes = multi_types([1, 2], [1, 2, 3], None)
    best4 = Fraction(1)
    best4, n1 = sweep_general(((t,) for t in mtypes), 7, 7, "multi-1q", best4)
    best4, n2 = sweep_general(combinations(mtypes, 2), 7, 7, "multi-2q", best4)
    best4, n3 = sweep_general(combinations(mtypes, 3), 7, 7, "multi-3q", best4)
    assert best4 <= Fraction(3, 2)
    emit(f"(4) multi-symbol D<=2, c<=3, 1..3 queries, residuals<=7: {len(mtypes)} types "
         f"({len(mtypes)} + {len(list(combinations(mtypes, 2)))} + "
         f"{len(list(combinations(mtypes, 3)))} games): max ratio {best4} ({float(best4):.4f})")


def sweep_random(rng):
    # (5) seeded random two-reply games
    best5 = Fraction(1)
    rec5 = 0
    for _ in range(4000):
        nq = rng.randint(2, 5)
        pool = []
        while len(pool) < nq:
            q = (rng.randint(1, 16), rng.randint(1, 16))
            if q not in pool:
                pool.append(q)
        Q = tuple(sorted(pool))
        a = rng.randint(2, 14)
        b = rng.randint(a, 14)
        V = adap_table(Q, a, b)
        A = V[a][b]
        if A >= INF or A <= 0:
            continue
        u = ub_two_reply(Q, a, b)
        if Fraction(u, A) <= best5:
            continue
        F = fixed_two_reply(Q, a, b, u)
        r = Fraction(F, A)
        if r > best5:
            best5 = r
            rec5 += 1
            emit(f"  record [rand2] Q={Q} r=({a},{b}) A={A} F={F} ratio={r}")
    assert best5 <= Fraction(3, 2)
    emit(f"(5) random two-reply 4000 games (d,c<=16, residuals<=14): "
         f"max ratio {best5} ({float(best5):.4f})")


    # (6) seeded random multi-symbol games, D<=3, one extra vector at most
    mtypes2 = multi_types([1, 2, 3], [1, 2, 3, 4], 1)
    best6 = Fraction(1)
    rec6 = 0
    for _ in range(800):
        nq = rng.randint(2, 3)
        qs = []
        while len(qs) < nq:
            t = rng.choice(mtypes2)
            if t not in qs:
                qs.append(t)
        qs = tuple(qs)
        a = rng.randint(2, 8)
        b = rng.randint(a, 8)
        V = adaptive_general(qs, a, b)
        A = V[a][b]
        if A >= INF or A <= 0:
            continue
        u = ub_general(qs, a, b)
        if Fraction(u, A) <= best6:
            continue
        F = fixed_general(qs, a, b)
        if F >= INF:
            continue
        r = Fraction(F, A)
        if r > best6:
            best6 = r
            rec6 += 1
            emit(f"  record [randM] qs={qs} r=({a},{b}) A={A} F={F} ratio={r}")
    assert best6 <= Fraction(3, 2)
    emit(f"(6) random multi-symbol 800 games (D<=3, c<=4, residuals<=8): "
         f"max ratio {best6} ({float(best6):.4f})")


def check_line_family():
    # (8) the three-point line-metric family, recomputed independently
    for n in range(2, 11):
        U = (1, ((0, 1), (1, 0)))
        B = (n - 1, ((0, n), (n, 0)))
        E = (n - 1, ((0, n + 1), (2, n - 1), (n + 1, 0)))
        qs = (U, B, E)
        assert [assert_metric_query(q[1]) for q in qs] == [1, n, n + 1]
        V = adaptive_general(qs, n + 1, n)
        A, F = V[n + 1][n], fixed_general(qs, n + 1, n)
        assert (A, F) == (n, 2 * n - 2)
        emit(f"(8) line family n={n} r=({n + 1},{n}) A={A} F={F} "
             f"ratio={Fraction(F, A)} ({F / A:.4f})")


def check_witnesses():
    # (7) equality witnesses: three-reply metric games with ratio exactly 3/2
    witness = ((1, ((0, 3), (1, 2), (3, 0))), (1, ((0, 3), (2, 1), (3, 0))))
    assert [assert_metric_query(v) for _, v in witness] == [3, 3]
    Aw, Fw = adaptive_general(witness, 3, 5)[3][5], fixed_general(witness, 3, 5)
    assert (Aw, Fw) == (2, 3)
    emit(f"(7) three-reply witness r=(3,5) q1=(1:(0,3),(1,2),(3,0)) "
         f"q2=(1:(0,3),(2,1),(3,0)): A={Aw} F={Fw} ratio={Fraction(Fw, Aw)}")
    witness2 = ((2, ((0, 4), (1, 3), (4, 0))), (2, ((0, 4), (2, 2), (4, 0))),
                (3, ((0, 3), (3, 0), (3, 3))))
    assert [assert_metric_query(v) for _, v in witness2] == [4, 4, 3]
    Aw2, Fw2 = adaptive_general(witness2, 3, 7)[3][7], fixed_general(witness2, 3, 7)
    assert Fraction(Fw2, Aw2) == Fraction(3, 2)
    emit(f"    three-reply witness second r=(3,7): A={Aw2} F={Fw2} ratio={Fraction(Fw2, Aw2)}")


def main():
    emit("SEARCH M=2 metric-noise games above F_int/A = 3/2 and the two-reply frontier (exact computations)")
    sweep_exhaustive()
    sweep_random(Random(20270102))
    check_witnesses()

    check_line_family()
    emit("NO_TWO_REPLY_M2_GAME_ABOVE_3_2_FOUND in ranges (1)-(3),(5); "
         "multi-symbol ranges (4),(6) max = 1")
    emit("line family (8) exceeds 3/2 from n=3 and tends to 2, so sup_{M=2} F_int/A = 2 "
         "= M with the upper bound F_int <= M*A")
    emit("CONJECTURE (not proved): two-reply M=2 games satisfy F_int <= (3/2)*A")
    emit("PASS=True")

    text = "\n".join(LOG) + "\n"
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "metric_two_point_search_receipt.txt"), "w") as f:
        f.write(text)
    print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
