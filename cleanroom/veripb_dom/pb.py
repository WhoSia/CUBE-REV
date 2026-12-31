"""Pseudo-Boolean constraint arithmetic for the clean-room VeriPB dom checker.

Normal form (VeriPB literal normal form): a pair (terms, deg) where terms maps
literal (var, sign) to a positive integer coefficient, sign +1 for x_var and
-1 for ~x_var, and deg is the integer degree (right-hand side).  Adding two
constraints cancels x_var + ~x_var = 1 and moves the constant to the degree.
"""


def make(terms, deg):
    """Normalize raw terms {literal: coeff}: cancel x + ~x = 1, drop zero coeffs."""
    pos, neg = {}, {}
    for (v, s), a in terms.items():
        if a <= 0:
            continue
        if s == 1:
            pos[v] = pos.get(v, 0) + a
        else:
            neg[v] = neg.get(v, 0) + a
    out = {}
    for v in sorted(set(pos) | set(neg)):
        a, b = pos.get(v, 0), neg.get(v, 0)
        m = a if a < b else b
        deg += m
        if a > m:
            out[(v, 1)] = a - m
        if b > m:
            out[(v, -1)] = b - m
    return out, deg


def add(c1, c2):
    terms = dict(c1[0])
    for l, a in c2[0].items():
        terms[l] = terms.get(l, 0) + a
    return make(terms, c1[1] + c2[1])


def scale(c, k):
    if k <= 0:
        raise ValueError('scale factor must be positive')
    return ({l: a * k for l, a in c[0].items()}, c[1] * k)


def weaken(c, var):
    """VeriPB w: drop the literal of var, lowering the degree by its coefficient."""
    for s in (1, -1):
        if (var, s) in c[0]:
            a = c[0][(var, s)]
            return ({l: x for l, x in c[0].items() if l != (var, s)}, c[1] - a)
    raise ValueError('weaken: variable %d not present' % var)


def lit_axiom(var, sign=1):
    """Literal axiom: x_var >= 0 (sign 1) or ~x_var >= 0 (sign -1)."""
    return ({(var, sign): 1}, 0)


def negate(c):
    total = sum(c[0].values())
    return ({(v, -s): a for (v, s), a in c[0].items()}, total - c[1] + 1)


def slack(c):
    return sum(c[0].values()) - c[1]


def is_contradiction(c):
    return slack(c) < 0


def is_tautology(c):
    return c[1] <= 0


def implies(x, goal):
    """Sufficient syntactic test: x implies goal iff x + ~goal is contradictory."""
    return is_contradiction(add(x, negate(goal)))


def assign_const(c, consts):
    """Substitute constants {var: 0/1}; returns the constraint on remaining vars."""
    out, deg = {}, c[1]
    for (v, s), a in c[0].items():
        if v in consts:
            if (consts[v] == 1) if s == 1 else (consts[v] == 0):
                deg -= a
        else:
            out[(v, s)] = a
    return out, deg


def holds(c, values):
    """True iff constraint c is satisfied by the truth assignment dict values."""
    t, d = assign_const(c, values)
    return not t and d <= 0
