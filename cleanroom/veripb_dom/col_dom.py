"""Column (test) dominance on the hitting-set instance: Sep(t) subset Sep(tp).

Sep(t) is the bitmask of rows covered by column t.  Column t is dominated by
column tp when Sep(t) is a strict subset of Sep(tp): every row that t covers is
also covered by tp, so a minimum dictionary can avoid t.
"""


def sep(inst, t):
    """Row bitmask Sep(t) of column t."""
    return inst['cols'][t]


def is_dominated(inst, t, tp):
    """True iff Sep(t) is a strict subset of Sep(tp) (t != tp)."""
    a, b = inst['cols'][t], inst['cols'][tp]
    return t != tp and a != b and (a & ~b) == 0


def dominance(inst):
    """Map t -> tp for every strictly dominated column (tp = smallest strict superset)."""
    cols = inst['cols']
    sizes = [c.bit_count() for c in cols]
    dom = {}
    for i, c in enumerate(cols):
        best = None
        for j, c2 in enumerate(cols):
            if sizes[j] > sizes[i] and (c & ~c2) == 0:
                if best is None or sizes[j] < sizes[best]:
                    best = j
        dom[i] = best
    return dom


def pairs(inst, dom=None):
    """Dominance pairs (t, tp) sorted by (|Sep(t)|, t): test-dominance order."""
    dom = dominance(inst) if dom is None else dom
    out = [(t, tp) for t, tp in dom.items() if tp is not None]
    out.sort(key=lambda p: (inst['cols'][p[0]].bit_count(), p[0]))
    return out


def maximal(inst, dom=None):
    """Non-dominated columns in increasing index order."""
    dom = dominance(inst) if dom is None else dom
    return [t for t, tp in dom.items() if tp is None]
