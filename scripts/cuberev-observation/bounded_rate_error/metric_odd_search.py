"""Exact court for the odd-M metric-noise ratio search (2027-01-02 follow-up).

Games follow the metric-noise addendum assumptions (A1)-(A4): truthful answers x_i(q),
integer pseudometric d_q, hits d_q(x_i(q), reply), residual r_i, dead at hits >= r_i.
`build` converts reply hit vectors into the (x, d) format of metric_gap.py with the
sup-pseudometric d(p, q) = max_i |h_p(i) - h_q(i)|. Exact checks: adaptive A by
metric_gap.solve; fixed F by a cost-bounded multiset search with metric_gap.closes.
Refuted bounds on F/A: (M+2)/3 by M5 17/7; ceil(M/2) by I(5,10) 40/13 = 3.077;
M/2 by M4 35/13 and I(4,5) 15/7; M=3 5/3 probe is not the maximum (9/5, 17/9).
All samples stay <= M (cited bound M*A). Exact finite computations, not proofs."""
import os, sys
from fractions import Fraction
import metric_gap as mg

def build(M, queries):
    xs, ds, cs = [], [], []
    for cost, replies in queries:
        R = len(replies)
        d = [[max(abs(replies[p][i] - replies[q][i]) for i in range(M)) for q in range(R)]
             for p in range(R)]
        x = []
        for i in range(M):
            c = [a for a in range(R) if replies[a][i] == 0
                 and all(d[a][b] == replies[b][i] for b in range(R))]
            assert c, ("no truthful answer point", i)
            x.append(c[0])
        for a in range(R):
            for b in range(R):
                assert d[a][b] == d[b][a] and all(d[a][b] <= d[a][c] + d[c][b] for c in range(R))
                assert all(d[x[i]][a] == replies[a][i] for i in range(M))
        xs.append(x); ds.append(d); cs.append(cost)
    return xs, ds, cs

def fixed_w(x, d, cost, r, labels, cap):
    nq, counts, best = len(x), [0] * len(x), [None]
    def rec(q, rem):
        if q == nq:
            used = cap - rem
            if best[0] is None or used < best[0]:
                if mg.closes(x, d, [i for i, n in enumerate(counts) for _ in range(n)], r, labels):
                    best[0] = used
            return
        for n in range(rem // cost[q] + 1):
            counts[q] = n
            rec(q + 1, rem - n * cost[q])
        counts[q] = 0
    rec(0, cap)
    return best[0]

def iso(M, a):
    qs = []
    for j in range(1, M):
        e = [1 if k == j else 0 for k in range(M)]
        qs.append((1, [e, [1 - v for v in e]]))
    return tuple([a] + [1] * (M - 1)), qs

CASES = [
    ("M3 probe", 3, (1, 1, 3), [(1, [[0, 2, 0], [2, 0, 2]]), (1, [[0, 1, 1], [1, 0, 0]])], 3, 5),
    ("M3 (5,4,1)", 3, (5, 4, 1), [(2, [[0, 0, 1], [1, 1, 0]]), (1, [[0, 1, 0], [1, 0, 1]])], 10, 18),
    ("M3 (9,8,1)", 3, (9, 8, 1), [(2, [[0, 0, 1], [1, 1, 0]]), (1, [[0, 1, 0], [1, 0, 1]])], 18, 34),
    ("M4 (6,1,1,6)", 4, (6, 1, 1, 6), [(1, [[0, 1, 0, 1], [1, 0, 1, 0]]),
        (4, [[0, 2, 0, 0], [1, 1, 1, 1], [2, 0, 2, 2]]),
        (2, [[0, 0, 1, 0], [1, 1, 0, 1]]), (2, [[0, 1, 0, 0], [1, 0, 1, 1]])], 13, 35),
    ("M5 (3,1,1,3,1)", 5, (3, 1, 1, 3, 1), [(1, [[0, 1, 2, 1, 0], [1, 0, 1, 0, 1], [2, 1, 0, 1, 2]]),
        (2, [[0, 1, 0, 0, 0], [1, 0, 1, 1, 1]]), (2, [[0, 0, 0, 0, 1], [1, 1, 1, 1, 0]])], 7, 17),
    ("M5 (4,1,4,1,1)", 5, (4, 1, 4, 1, 1), [(1, [[0, 0, 1, 1, 0], [1, 1, 0, 0, 1]]),
        (3, [[0, 0, 0, 1, 0], [1, 1, 1, 0, 1]]), (3, [[0, 0, 0, 0, 1], [1, 1, 1, 1, 0]]),
        (2, [[0, 1, 0, 0, 0], [1, 0, 1, 1, 1]])], 13, 39),
]
ISO_CASES = [(4, 5, 7, 15), (4, 9, 11, 27), (5, 10, 13, 40)]

def main():
    out, ok = [], True
    def one(name, M, r, qs, eA, eF):
        nonlocal ok
        x, d, cost = build(M, qs)
        labels = tuple(range(M))
        A = mg.solve(x, d, cost, r, labels)[0]
        F = fixed_w(x, d, cost, r, labels, eF)
        good = A == eA and F == eF
        ok &= good
        out.append(f"{name}: M={M} r={r} A={A} F={F} ratio={Fraction(F, A)} "
                   f"({F / A:.4f}) PASS={good}")
    for name, M, r, qs, eA, eF in CASES:
        one(name, M, r, qs, eA, eF)
    for M, a, eA, eF in ISO_CASES:
        r, qs = iso(M, a)
        one(f"isolate I({M},{a})", M, r, qs, eA, eF)
    out.append("bounds refuted: (M+2)/3 by M5 17/7; ceil(M/2) by I(5,10) 40/13; M/2 by M4 35/13, "
               "I(4,5) 15/7; observed max = M-1 limit, <= M = M*A/A")
    out.append(f"PASS={ok}")
    text = "\n".join(out) + "\n"
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "metric_odd_search_receipt.txt"), "w") as f:
        f.write(text)
    print(text, end="")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
