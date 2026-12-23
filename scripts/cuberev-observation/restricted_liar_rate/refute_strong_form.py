"""D(0) for all binary questions on 9 hypotheses against f = R = 3: refutes D <= f. Exact rational primal/dual, no LP solver."""
from fractions import Fraction as Fr
from functools import lru_cache
M = 9
@lru_cache(None)
def depth(n): return 0 if n <= 1 else 1 + min(max(depth(a), depth(n - a)) for a in range(1, n))
# R >= 3: lambda = 1 on three hypotheses; every S or its complement then has weight <= 1.
lam = [Fr(1)] * 3 + [Fr(0)] * 6
assert all(min(sum(l for i, l in enumerate(lam) if S >> i & 1), sum(lam) - sum(l for i, l in enumerate(lam) if S >> i & 1)) <= 1 for S in range(1 << M))
# R <= 3: if the sum exceeded 3 with all lambda <= 1, add coordinates until the partial sum first exceeds 1; it is <= 2, its complement > 1.
print(f'all binary questions, {M} hypotheses: D(0) = {depth(M)}, f = R = 3'); assert depth(M) == 4
