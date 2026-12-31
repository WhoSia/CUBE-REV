"""Deep finite rank-7 searches for the P13 T4 and T5_7 cases (independent).

Each routine walks symmetry-orbit representatives of rank-7 k-subsets and
tests, on the fresh 1,192-row census, whether the missing sources can be
completed by the remaining free low-rank (rank 5/6) words.  The helper
Universe (rank7_support.py) indexes the 3,439 low masks.
"""


def t4_search(reps, hi, uni):
    """P13 T4: four rank-7 masks; try each first low word of the rarest row,
    then require the residual to be coverable by at most two low words."""
    trials, found = 0, None
    for rep in reps:
        union = 0
        for i in rep:
            union |= hi[i]
        missing = uni.full & ~union
        first = uni.rarest(missing)
        while first:
            b = first & -first
            i = b.bit_length() - 1
            first -= b
            trials += 1
            rest = missing & ~uni.low[i]
            if not rest:
                found = (list(rep), i)
                break
            pair = uni.pair_cover(rest)
            if pair is not None:
                found = (list(rep), i, list(pair))
                break
        if found:
            break
    return trials, found


def t5_search(reps, hi, uni):
    """P13 T5: five rank-7 masks; each first low word, then one more low word."""
    trials, sat = 0, None
    for rep in reps:
        union = 0
        for i in rep:
            union |= hi[i]
        missing = uni.full & ~union
        first = uni.rarest(missing)
        while first:
            b = first & -first
            i = b.bit_length() - 1
            first -= b
            trials += 1
            rest = missing & ~uni.low[i]
            if not rest:
                sat = (list(rep), i, None)
                break
            k = uni.one_cover(rest)
            if k is not None:
                sat = (list(rep), i, k)
                break
        if sat:
            break
    return trials, sat
