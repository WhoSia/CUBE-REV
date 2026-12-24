"""Exact certificates for three-phase lower bounds D(k r) >= (T + G) k - 1, for every k >= 1.

The adversary answers the word FIRST for T k questions, letter q being asked k t_q times (t >= 0, sum t = T).
Hypothesis y keeps at least k a_y(t), a_y(t) = r_y - (sum of t_q over the letters where y differs from FIRST).
Then it uses the last-rival bound with a second word w that may depend on t. By LP duality that bound is below
G k for the rival v only if there is a plan z = (z', z'') >= 0 of size < G with
    sum_{y_q != w_q} z'_q + [f(y) != f(v)] sum_{y_q != v_q} z''_q >= a_y(t) for every y, with equality for y = v.
A tree branches on the rival v for one word at a time. A leaf is a list of pairs (w, v) for which the linear
program "t and one plan per pair" has no solution with all plans smaller than G. HiGHS proposes the
multipliers of each leaf; they are checked in exact fractions."""
import itertools, sys
from fractions import Fraction as F
from scipy.optimize import linprog
CASES = {
 "seven": ("0001 0010 0011 0101 0111 1100 1111", "1011001", (1,2,1,1,1,2,1), "0111", 2, F(9,4)),
 "nine":  ("0000 0011 0110 1000 1001 1010 1101 1110 1111", "100110110", (2,1,1,2,2,1,2,1,1), "1110", 2, F(7,3)),
}
def frac(v, D=27720): return [F(-t).limit_denominator(D) for t in v]
class Cert:
    def __init__(s, words, f, r, first, T, G):
        s.X, s.f, s.r, s.first, s.T, s.G = words.split(), f, r, first, T, G
        s.Y, s.Q = range(len(s.X)), range(len(first)); s.n = len(first); s.W = ["".join(z) for z in itertools.product("01", repeat=s.n)]
        s.leaves = s.empty = 0; s.used = set(); s.low = None
    def miss(s, y, w): return [int(s.X[y][q] != w[q]) for q in s.Q]
    def rows(s, pairs):
        n, m = s.n, len(pairs); size, U, E = [], [], [([1]*n + [0]*(2*n*m), s.T)]
        for i, (w, v) in enumerate(pairs):
            size.append([0]*(n + 2*n*i) + [1]*(2*n) + [0]*(2*n*(m-1-i)))
            for y in s.Y:
                plan = s.miss(y, w) + [int(s.f[y] != s.f[v] and s.X[y][q] != s.X[v][q]) for q in s.Q]
                (E if y == v else U).append(([-c for c in s.miss(y, s.first)] + [0]*(2*n*i) + [-c for c in plan] + [0]*(2*n*(m-1-i)), -s.r[y]))
            U.append((s.miss(v, s.first) + [0]*(2*n*m), s.r[v]))
        return size, U, E
    def solve(s, pairs):
        """Least possible size g of the largest plan, with an exact proof of g >= returned value (None: no such t)."""
        size, U, E = s.rows(pairs); N = s.n*(1 + 2*len(pairs))
        A = [a + [-1] for a in size] + [a + [0] for a, _ in U]; b = [0]*len(size) + [c for _, c in U]
        o = linprog([0]*N + [1], A_ub=A, b_ub=b, A_eq=[a + [0] for a, _ in E], b_eq=[c for _, c in E], bounds=[(0, None)]*(N+1), method="highs")
        if o.status == 2: return None, None
        assert o.status == 0
        u, e = frac(o.ineqlin.marginals), frac(o.eqlin.marginals)
        ok = all(t >= 0 for t in u) and sum(u[:len(size)]) <= 1 and all(sum(u[i]*A[i][j] for i in range(len(A))) + sum(e[i]*E[i][0][j] for i in range(len(E))) >= 0 for j in range(N))
        return (-sum(x*y for x, y in zip(u, b)) - sum(x*y[1] for x, y in zip(e, E)) if ok else F(-1)), o.x[:s.n]
    def never(s, pairs):
        """Exact Farkas proof that no t and no plans of any size exist: the rival cannot be the last one alive."""
        _, U, E = s.rows(pairs); N = s.n*(1 + 2*len(pairs)); M = U + E; k = len(U)
        o = linprog([c for _, c in M], A_ub=[[-a[j] for a, _ in M] for j in range(N)], b_ub=[0]*N, bounds=[(0, 1)]*k + [(-1, 1)]*len(E), method="highs")
        z = [F(t).limit_denominator(5040) for t in o.x]
        return all(t >= 0 for t in z[:k]) and all(sum(x*a[j] for x, (a, _) in zip(z, M)) >= 0 for j in range(N)) and sum(x*c for x, (_, c) in zip(z, M)) < 0
    def value(s, t, w):
        a = [s.r[y] - sum(c*x for c, x in zip(s.miss(y, s.first), t)) for y in s.Y]; best = 99
        for v in s.Y:
            if a[v] < -1e-9: continue
            A = [[-c for c in s.miss(y, w) + [int(s.f[y] != s.f[v] and s.X[y][q] != s.X[v][q]) for q in s.Q]] for y in s.Y]
            o = linprog([1]*(2*s.n), A_ub=[A[y] for y in s.Y if y != v], b_ub=[-a[y] for y in s.Y if y != v], A_eq=[A[v]], b_eq=[-max(a[v], 0)], method="highs")
            if o.status == 0: best = min(best, o.fun)
        return best
    def branch(s, pairs, t):
        rest = [w for w in s.W if w not in [p[0] for p in pairs]]
        w = max(rest, key=lambda w: (round(s.value(t, w), 6), w in s.used)); s.used.add(w)
        for v in s.Y:
            q = pairs + [(w, v)]; g, x = s.solve(q)
            if g is None:
                assert s.never(q) , ("no Farkas proof", q); s.empty += 1
            elif g >= s.G: s.leaves += 1; s.low = g if s.low is None else min(s.low, g)
            elif len(q) == len(s.W): raise SystemExit(f"NOT PROVED at t = {x}, bound {g}")
            else: s.branch(q, x)
    def alive(s):
        """Both values stay possible: for no t are all residuals of one value <= 0 (largest residual, minimised over t)."""
        for c in sorted(set(s.f)):
            M = [y for y in s.Y if s.f[y] == c]
            o = linprog([0]*s.n + [1], A_ub=[[-z for z in s.miss(y, s.first)] + [-1] for y in M], b_ub=[-s.r[y] for y in M], A_eq=[[1]*s.n + [0]], b_eq=[s.T], bounds=[(0, None)]*s.n + [(None, None)], method="highs")
            u, l = frac(o.ineqlin.marginals), frac(o.eqlin.marginals)[0]
            assert min(u) >= 0 and sum(u) == 1 and all(l - sum(u[i]*s.miss(y, s.first)[q] for i, y in enumerate(M)) >= 0 for q in s.Q)
            g = sum(u[i]*s.r[y] for i, y in enumerate(M)) - l*s.T; assert g > 0, ("value may die", c, g)
            print(f"  value {c}: some residual stays >= {g} k")
if __name__ == "__main__":
    name = sys.argv[1]; W, f, r, first, T, G = CASES[name]
    if len(sys.argv) > 2: G = F(sys.argv[2])
    c = Cert(W, f, r, first, T, G); print(name, "residuals", r, "first word", first); c.alive(); c.branch([], [T/c.n]*c.n)
    print(f"  {c.leaves} leaves proved, {c.empty} impossible, second words {sorted(c.used)}, least plan {c.low}\n  D(k r) >= {T+G} k - 1 for every k >= 1")
