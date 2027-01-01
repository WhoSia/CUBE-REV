"""Exact court for the scaled-distance metric-noise family (2027-01-02 addendum).

Family S(m, h): hypotheses (k, b), k < m addresses, b in {0, 1}, M = 2m, residual h.
  query A: replies 0..m-1, true answer k, d(a, z) = h for a != z (scaled discrete metric);
  query B_t: replies {0, 1}, true answer b when k == t else 0, unit discrete metric.
Checks: A(r) = 2h and F_int(r) = 1 + m(2h-1) for m >= 2 (ratio -> M/2 as h -> inf);
unit-distance controls (D = 1) and the m = 1 edge; an odd-M probe with ratio 5/3.
Standard library only. Reuses solve/closes of metric_gap.py.
"""
import os
import sys

import metric_gap as mg


def family(m, h, D):
    hyps = [(k, b) for k in range(m) for b in (0, 1)]
    x = [[k for k, b in hyps]]
    d = [[[0 if a == z else D for a in range(m)] for z in range(m)]]
    for t in range(m):
        x.append([b if k == t else 0 for k, b in hyps])
        d.append([[0, 1], [1, 0]])
    return x, d, (h,) * (2 * m), tuple(range(2 * m))


def fixed_exact(x, d, r, labels, cap):
    """Smallest unit-cost count vector that closes the game, searched up to total cost cap."""
    nq = len(x)
    best = None
    counts = [0] * nq

    def rec(q, rem):
        nonlocal best
        if q == nq:
            c = cap - rem
            if best is None or c < best:
                if mg.closes(x, d, [i for i, n in enumerate(counts) for _ in range(n)], r, labels):
                    best = c
            return
        for n in range(rem + 1):
            counts[q] = n
            rec(q + 1, rem - n)
        counts[q] = 0

    rec(0, cap)
    return best


def main():
    out, ok = [], True
    for m, h in [(2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (3, 3), (4, 1), (4, 2)]:
        x, d, r, labels = family(m, h, h)
        A = mg.solve(x, d, [1] * len(x), r, labels)[0]
        F = fixed_exact(x, d, r, labels, 1 + m * (2 * h - 1))
        good = A == 2 * h and F == 1 + m * (2 * h - 1)
        ok &= good
        out.append(f"m={m} M={2*m} h={h} D=h A={A} F={F} formula={1+m*(2*h-1)} "
                   f"ratio={F}/{A} PASS={good}")
        if h >= 2:
            x1, d1, r1, l1 = family(m, h, 1)
            A1 = mg.solve(x1, d1, [1] * len(x1), r1, l1)[0]
            F1 = fixed_exact(x1, d1, r1, l1, (m + 1) * (2 * h - 1))
            ctl = A1 == 3 * h - 1 and F1 == (m + 1) * (2 * h - 1) and A1 > 2 * h
            ok &= ctl
            out.append(f"  control D=1: A={A1} (=3h-1) F={F1} (=(m+1)(2h-1)) PASS={ctl}")
    x, d, r, labels = family(1, 2, 2)
    A1 = mg.solve(x, d, [1] * len(x), r, labels)[0]
    F1 = fixed_exact(x, d, r, labels, 3)
    good = A1 == F1 == 3
    ok &= good
    out.append(f"m=1 M=2 h=2: A={A1} F={F1} (2h-1=3) PASS={good}")
    x3 = [[0, 1, 0], [0, 1, 1]]
    d3 = [[[0, 2], [2, 0]], [[0, 1], [1, 0]]]
    r3 = (1, 1, 3)
    A3 = mg.solve(x3, d3, [1, 1], r3, (0, 1, 2))[0]
    F3 = fixed_exact(x3, d3, r3, (0, 1, 2), 5)
    good = A3 == 3 and F3 == 5
    ok &= good
    out.append(f"probe M=3: A={A3} F={F3} ratio=5/3 > M/2 PASS={good}")
    out.append(f"PASS={ok}")
    text = "\n".join(out) + "\n"
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "metric_gap_sharp_receipt.txt"), "w") as f:
        f.write(text)
    print(text, end="")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
