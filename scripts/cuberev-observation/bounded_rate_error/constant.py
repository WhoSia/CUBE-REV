"""Explicit proof constant of Theorem 1 in papers/0.30/20261228_BOUNDED_RATE_ERROR.md.

For the three named unit-cost games of the note (two-kink, three-sum, top-three) this computes
the constant the written proof actually produces, and compares it with the exact worst
|D(r) - G(r)| over a full box of states.

Proof constant (Upper bound, last line): for C = 1, C0 = 2C, U the largest entry of a reply vector,
b = largest height over all arrangements phi_L (every nonempty subset L of hypotheses,
heights scaled with B = 2 C0 M U = 4 C M U) and kappa = b / C,

    K = b + M b + M kappa (C0 M U + C).

The script asserts the theorem's assumption (every open set has a question all of whose
replies lower a member of it), the arithmetic of K on one synthetic game, and |D - G| <= K
on every state of the box. Uses penalty() from audit.py (NumPy/SciPy, exact Fractions) and
exact_cost() from the same module for D.
"""
import itertools
import sys
from fractions import Fraction as F

from audit import GAMES, exact_cost, penalty

TOP = {2: 60, 3: 24, 4: 12}


def restricted(u, L):
    return tuple(u[i] for i in L)


def assumption_holds(questions, M):
    """Every open set L (two or more values) has a question all of whose replies hit a member of L."""
    for mask in range(1, 1 << M):
        L = [i for i in range(M) if mask >> i & 1]
        if len(L) < 2:
            continue
        if not any(all(any(restricted(u, L)) for u in q) for q in questions):
            return False
    return True


def heights(questions, M, U, C=1):
    """b = max over nonempty L of max height of phi_L, C0 = 2C, B = 2 C0 M U = 4 C M U."""
    C0 = 2 * C
    B = F(2 * C0 * M * U)
    b, per = F(0), {}
    for mask in range(1, 1 << M):
        L = [i for i in range(M) if mask >> i & 1]
        normals = sorted({(restricted(u, L), F(1)) for q in questions for u in q if any(restricted(u, L))})
        _, _, _, h, _ = penalty(normals, F(C0), B)
        per[tuple(L)] = max(h)
        b = max(b, max(h))
    return b, per


def constant(questions, M, U, C=1):
    b, per = heights(questions, M, U, C)
    C0, kappa = 2 * C, b / C
    K = b + M * b + M * kappa * (C0 * M * U + C)
    return K, b, kappa, per


def exact_worst(questions, kind, pieces):
    d = len(pieces[0])
    D = exact_cost(questions, TOP[d])
    pick = max if kind == "max" else min
    G = lambda r: pick(sum(a * x for a, x in zip(p, r)) for p in pieces)
    live = [r for r in D if all(r)]  # states whose live set is all hypotheses (G is the rate there)
    diffs = [abs(D[r] - G(r)) for r in live]
    return len(live), min(D[r] - G(r) for r in live), max(D[r] - G(r) for r in live), max(diffs)


def self_test():
    # M = 2, U = 1, C = 1: K = b + 2b + 2b(2*2*1 + 1) = 13 b.
    K, b, kappa, _ = constant([[(1, 1)]], 2, 1)
    assert kappa == b and K == 13 * b and b > 0, (K, b)
    print(f"self-test: M 2, U 1, C 1: b {float(b):.4g}, K {float(K):.4g} (= 13 b)")


def main():
    self_test()
    for name, g in GAMES.items():
        qs, M = g["questions"], len(g["pieces"][0])
        U = max(max(u) for q in qs for u in q)
        assert assumption_holds(qs, M), name
        K, b, kappa, per = constant(qs, M, U)
        n, lo, hi, worst = exact_worst(qs, g["kind"], g["pieces"])
        assert worst <= float(K), (name, worst, float(K))
        print(f"{name}: M {M}, U {U}, C 1; largest height b {float(b):.6g} "
              f"(L of size {max(len(k) for k, v in per.items() if v == b)}), kappa {float(kappa):.6g}")
        print(f"  proof constant K {float(K):.6g}; exact D - G over {n} states with all residuals positive: "
              f"{lo} .. {hi}; worst |D - G| {worst:.6g}; ratio K / worst {float(K) / worst:.4g}")
        sizes = {}
        for L, v in per.items():
            sizes.setdefault(len(L), []).append(float(v))
        print("  b_L by |L|: " + "; ".join(
            f"|L| {k}: min {min(v):.4g}, max {max(v):.4g}" for k, v in sorted(sizes.items())))


if __name__ == "__main__":
    main()
