"""Partial function: identify x in {100, 010, 001}. FC = 1, but D_E = 3(E+1)-1, so the slope FC+1 fails off total functions."""
from functools import lru_cache
X = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
@lru_cache(None)
def D(r):
    if sum(v > 0 for v in r) <= 1: return 0
    best = 10**9
    for q in range(3):
        nxt = [tuple(max(0, v - (x[q] != b)) for v, x in zip(r, X)) for b in (0, 1)]
        if r not in nxt: best = min(best, 1 + max(map(D, nxt)))
    return best
assert all(any(all(x[q] != y[q] for y in X if y != x) for q in range(3)) for x in X)  # one letter certifies each input: FC = 1
v = [D((E + 1,) * 3) for E in range(11)]; assert v == [3 * (E + 1) - 1 for E in range(11)]; print('partial function, FC=1:', *v)
