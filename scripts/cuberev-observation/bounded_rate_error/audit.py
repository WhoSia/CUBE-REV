"""Checks for papers/0.30/20261228_BOUNDED_RATE_ERROR.md (NumPy, SciPy/HiGHS; faces and heights exact).

1. Build the layered penalty phi from a hyperplane arrangement in a box and check, for every pair of
   faces that is not nested, that the pair is never near-active together (exact constants, then LPs).
2. For three games whose rate G is known, check the one-step inequalities of the two strategies with LPs:
   w(r-u) <= w(r) - 1 for some question and all replies, v(r-u) >= v(r) - 1 for all questions and some reply.
3. The same at random kinks G = max(p1, p2) (for w) and min(p1, p2) (for v) on all of R^d, chosen so
   that every slope between p1 and p2 passes the test for a rate while G itself, used as a potential, fails.
   Controls: G itself, and w or v with heights that are far too small, must violate the inequality.
"""
import itertools
import random
import sys
from fractions import Fraction as F

import numpy as np
from scipy.optimize import linprog


def solve(A, b):
    """Exact solution of a square system, or None if singular."""
    n = len(A)
    M = [list(map(F, row)) + [F(v)] for row, v in zip(A, b)]
    for i in range(n):
        k = next((k for k in range(i, n) if M[k][i]), None)
        if k is None:
            return None
        M[i], M[k] = M[k], M[i]
        M[i] = [x / M[i][i] for x in M[i]]
        for k in range(n):
            if k != i and M[k][i]:
                M[k] = [x - M[k][i] * y for x, y in zip(M[k], M[i])]
    return [row[n] for row in M]


def penalty(normals, box, need):
    """Faces of the arrangement {<n,p> = c} inside [-box, box]^d, points p_i and heights b_i >= 0.

    Heights are scaled so that faces with slack <= need are pairwise nested.
    """
    d = len(normals[0][0])
    planes = list(normals)
    for i in range(d):
        e = [int(i == j) for j in range(d)]
        planes += [(e, F(box)), (e, F(-box))]
    val = lambda p: [sum(a * x for a, x in zip(n, p)) - c for n, c in planes]
    sign = lambda v: tuple((x > 0) - (x < 0) for x in v)
    verts = {}
    for sub in itertools.combinations(planes, d):
        p = solve([n for n, _ in sub], [c for _, c in sub])
        if p is not None and all(-box <= x <= box for x in p):
            verts[sign(val(p))] = p
    vs = list(verts)
    leq = lambda s, t: all(a == 0 or a == b for a, b in zip(s, t))
    faces, todo = set(vs), list(vs)
    while todo:
        s = todo.pop()
        for v in vs:
            if all(a * b >= 0 for a, b in zip(s, v)):
                j = tuple(a or b for a, b in zip(s, v))
                if j not in faces:
                    faces.add(j)
                    todo.append(j)
    faces = sorted(faces)
    pts, dims = [], []
    for s in faces:
        own = [verts[v] for v in vs if leq(v, s)]
        pts.append([sum(c) / len(own) for c in zip(*own)])
        dims.append(int(np.linalg.matrix_rank(np.array([[float(x - y) for x, y in zip(p, own[0])] for p in own]), tol=1e-9)))
    vals = [val(p) for p in pts]
    index = {s: i for i, s in enumerate(faces)}
    mu, gamma = {k: F(1) for k in range(1, d + 1)}, None
    for i, j in itertools.combinations(range(len(faces)), 2):
        si, sj = faces[i], faces[j]
        g = sum(min(abs(a), abs(b)) for a, b in zip(vals[i], vals[j]) if a * b < 0)
        if g:
            gamma = g if gamma is None else min(gamma, g)
            continue
        if leq(si, sj) or leq(sj, si):
            continue
        k = index[tuple(a or b for a, b in zip(si, sj))]
        assert dims[k] > max(dims[i], dims[j])
        t = min([abs(a + b) / 2 / abs(c) for a, b, c in zip(vals[i], vals[j], vals[k]) if c] + [F(1)])
        assert t > 0
        mu[dims[k]] = min(mu[dims[k]], t)
    eps = {d: gamma / 2}
    for k in range(d, 1, -1):
        eps[k - 1] = eps[k] * mu[k] / 2
    eps[0] = F(0)
    theta = min([eps[k] * mu[k] / 2 for k in range(1, d + 1)] + [gamma / 2]) * F(99, 100)
    h = [sum(abs(x) for x in v) - eps[k] for v, k in zip(vals, dims)]
    low = min(h)
    h = [(x - low) * F(need) / theta for x in h]
    return faces, pts, dims, h, leq


def lp_pair_check(faces, pts, h, leq, need, count, rng):
    """Smallest achievable max-slack over sampled non-nested pairs, by LP; must exceed need."""
    P, H, d = np.array(pts, float), np.array(h, float), len(pts[0])
    pairs = [(i, j) for i, j in itertools.combinations(range(len(faces)), 2)
             if not leq(faces[i], faces[j]) and not leq(faces[j], faces[i])]
    if len(pairs) > count:
        pairs = rng.sample(pairs, count)
    worst, scale = np.inf, H.max()
    for i, j in pairs:
        # variables z, t: l_k(z) <= l_i(z) + t and the same for j
        A = np.vstack([np.c_[P - P[i], -np.ones(len(P))], np.c_[P - P[j], -np.ones(len(P))]])
        b = np.r_[H - H[i], H - H[j]] / scale
        res = linprog(np.r_[np.zeros(d), 1], A_ub=A, b_ub=b, bounds=[(None, None)] * (d + 1), method="highs")
        assert res.status == 0
        worst = min(worst, res.fun * scale)
    return len(pairs), worst


class Rate:
    """w = min G(s)+phi(r-s) and v = max G(s)-phi(s-r); G = max or min of linear pieces."""

    def __init__(self, pieces, kind, pts, h, free=False):
        self.g, self.kind, self.free = np.array(pieces, float), kind, free  # free: no condition s >= 0
        self.P, self.H = np.array(pts, float), np.array(h, float)
        self.d = self.P.shape[1]

    def _lp(self, r, upper, rows):
        """Shift s = r + x; variables x, a (=G part), f (=phi part). upper: min a+f; lower: max a-f."""
        d, sgn = self.d, (1 if upper else -1)
        A = [np.c_[-sgn * self.P, np.zeros(len(self.P)), -np.ones(len(self.P))]]
        b = [self.H]
        g = self.g[rows]
        # upper: a >= g(x) - offset ; lower: a <= g(x)
        off = self.g @ r - self.base
        A.append(np.c_[sgn * g, -sgn * np.ones(len(g)), np.zeros(len(g))])
        b.append(-sgn * off[rows])
        res = linprog(np.r_[np.zeros(d), sgn, 1], A_ub=np.vstack(A), b_ub=np.concatenate(b),
                      bounds=[(None if self.free else -ri, None) for ri in r] + [(None, None)] * 2, method="highs")
        assert res.status == 0, res.message
        return sgn * res.fun

    def value(self, r, upper):
        """All pieces in one LP when G is convex (upper) or concave (lower); else best single piece."""
        joint = (self.kind == "max") == upper
        if joint:
            return self._lp(r, upper, list(range(len(self.g))))
        vals = [self._lp(r, upper, [i]) for i in range(len(self.g))]
        return min(vals) if upper else max(vals)

    def steps(self, r, questions):
        """(best guaranteed fall of w, worst unavoidable fall of v) at r."""
        self.base = float((self.g @ r).max() if self.kind == "max" else (self.g @ r).min())
        w0, v0 = self.value(r, True), self.value(r, False)
        up = max(min(w0 - self.value(r - np.array(u), True) for u in q) for q in questions)
        lo = max(min(v0 - self.value(r - np.array(u), False) for u in q) for q in questions)
        return up, lo


def pair_splits():
    """Three 2|2 splits of four hypotheses."""
    return [[(1, 1, 0, 0), (0, 0, 1, 1)], [(1, 0, 1, 0), (0, 1, 0, 1)], [(1, 0, 0, 1), (0, 1, 1, 0)]]


GAMES = {
    "two-kink": dict(questions=[[(2, 0), (0, 1)], [(1, 0), (0, 2)]], pieces=[(.5, 1), (1, .5)], kind="min", box=F(3, 2), C=1),
    "three-sum": dict(questions=[[(1, 0, 0), (0, 1, 1)], [(0, 1, 0), (1, 0, 1)], [(0, 0, 1), (1, 1, 0)]],
                      pieces=[(1, 1, 1)], kind="max", box=F(3, 2), C=1),
    "top-three": dict(questions=pair_splits(), pieces=[(1, 1, 1, 0), (1, 1, 0, 1), (1, 0, 1, 1), (0, 1, 1, 1)],
                      kind="max", box=F(3, 2), C=1),
}


def exact_cost(questions, top):
    """Exact D for all states with residuals <= top (all values different)."""
    d = len(questions[0][0])
    D = {}
    for r in sorted(itertools.product(range(top + 1), repeat=d), key=sum):
        if sum(x > 0 for x in r) <= 1:
            D[r] = 0
            continue
        D[r] = 1 + min(max(D[tuple(max(x - y, 0) for x, y in zip(r, u))] if any(x and y for x, y in zip(r, u)) else 10**9
                           for u in q) for q in questions)
    return D


def kink(rng, d, upper):
    """Random questions and slopes p1, p2 as in point 3; returns (questions, slopes, bad state offset)."""
    dot = lambda p, u: sum(a * b for a, b in zip(p, u))
    while True:
        qs = [[tuple(rng.randint(0, 3 if d == 2 else 2) for _ in range(d)) for _ in range(rng.randint(2, 3))] for _ in range(2)]
        if any(not any(u) for q in qs for u in q):
            continue
        p1, p2 = ([F(rng.randint(0, 6), 6) for _ in range(d)] for _ in range(2))
        if p1 == p2:
            continue
        cuts = {F(0), F(1)}
        for u in {u for q in qs for u in q}:
            a, b = dot(p1, u), dot(p2, u)
            if a != b and 0 < (1 - a) / (b - a) < 1:
                cuts.add((1 - a) / (b - a))
        cuts = sorted(cuts)
        mids = [[x + (a + b) / 2 * (y - x) for x, y in zip(p1, p2)] for a, b in zip(cuts, cuts[1:])]
        if upper:
            ok = all(any(all(dot(p, u) >= 1 for u in q) for q in qs) for p in mids)
        else:
            ok = all(any(dot(p, u) <= 1 for u in q) for p in mids for q in qs)
        if not ok:
            continue
        pick = max if upper else min
        g = lambda r: pick(dot(p1, r), dot(p2, r))
        for r in itertools.product(range(-3, 4), repeat=d):
            falls = [[g(r) - g([a - b for a, b in zip(r, u)]) for u in q] for q in qs]
            if (max(map(min, falls)) < 1) if upper else (max(map(min, falls)) > 1):
                return qs, (p1, p2), r


def kink_test(rng, d, upper, games, states):
    """One-step inequality of w (upper) or v at random kinks, with the small-height control."""
    good, control, failed = [], [], 0
    while len(good) < games:
        qs, slopes, bad = kink(rng, d, upper)
        normals = sorted({(u, 1) for q in qs for u in q})
        need = 3 * max(sum(u) for q in qs for u in q)
        _, pts, _, h, _ = penalty(normals, F(3, 2), need)
        scale = float(max(h))
        if scale > 1e7:  # beyond the accuracy of the floating-point LPs
            continue
        fl = [tuple(map(float, p)) for p in slopes]
        phi = Rate(fl, "max" if upper else "min", pts, h, True)
        tiny = Rate(fl, "max" if upper else "min", pts, [x / max(h) / 100 for x in h], True)
        worst, worst_tiny = [], []
        for i in range(states):
            off = np.array(bad if i == 0 else [rng.randint(-6, 6) for _ in range(d)], float)
            fall = [m.steps(off, qs)[0 if upper else 1] for m in (phi, tiny)]
            worst.append(fall[0]), worst_tiny.append(fall[1])
        pick = min if upper else max
        good.append(pick(worst)), control.append(pick(worst_tiny))
        failed += (control[-1] < 1 - 1e-3) if upper else (control[-1] > 1 + 1e-3)
    pick, name = (min, "w falls by >=") if upper else (max, "v falls by <=")
    print(f"kinks in dimension {d}, {games} games, {states} states each: {name} {pick(good):.6f}; "
          f"control fails in {failed} games, extreme {pick(control):.6f}", flush=True)
    assert (min(good) >= 1 - 1e-4) if upper else (max(good) <= 1 + 1e-4)
    assert failed == games


def main():
    rng = random.Random(20261228)
    if sys.argv[1:] in ([], ["kinks"]):
        for d, games, states in ((2, 25, 12), (3, 3, 6)):
            for upper in (True, False):
                kink_test(rng, d, upper, games, states)
        if sys.argv[1:]:
            return
    only = sys.argv[1:] or list(GAMES)
    for name in only:
        g = GAMES[name]
        d = len(g["pieces"][0])
        normals = sorted({(u, 1) for q in g["questions"] for u in q})
        umax = max(sum(u) for q in g["questions"] for u in q)
        need = 2 * g["box"] * umax
        faces, pts, dims, h, leq = penalty(normals, g["box"], need)
        kappa = float(max(h) / (g["box"] - g["C"]))
        n, worst = lp_pair_check(faces, pts, h, leq, need, 300, rng)
        assert worst > float(need), (name, worst, need)
        print(f"{name}: {len(faces)} faces, need {need}, max height {float(max(h)):.4g}, kappa {kappa:.4g}; "
              f"{n} non-nested pairs, smallest joint slack {worst:.4g}", flush=True)
        D = exact_cost(g["questions"], {2: 60, 3: 24, 4: 12}[d])
        G = (lambda r: max(sum(a * x for a, x in zip(p, r)) for p in g["pieces"])) if g["kind"] == "max" else \
            (lambda r: min(sum(a * x for a, x in zip(p, r)) for p in g["pieces"]))
        diff = [D[r] - G(r) for r in D if all(r)]
        print(f"  exact D - G over {len(diff)} states with all residuals positive: {min(diff)} .. {max(diff)}")
        good = Rate(g["pieces"], g["kind"], pts, h)
        up, lo = [], []
        trials = {2: 300, 3: 60, 4: 25}[d]
        for i in range(trials):
            base = 4 * kappa
            spread = [0, 1, 5, 50, kappa][i % 5]
            r = np.array([round(base + rng.uniform(-spread, spread)) for _ in range(d)], float)
            a, b = good.steps(r, g["questions"])
            up.append(a), lo.append(b)
        tol = 1e-4
        assert min(up) >= 1 - tol and max(lo) <= 1 + tol, (name, min(up), max(lo))
        print(f"  {trials} states: w falls by >= {min(up):.6f}, v falls by <= {max(lo):.6f}")


if __name__ == "__main__":
    main()
