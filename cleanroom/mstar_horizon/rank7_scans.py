"""Combinatorial rank-7 scans: P13 t=6 / t=7 cases and P12 high-rank R5 cases."""
from itertools import combinations


def t7_scan(hi, fivemask):
    """P13 T5_7 case t=7: all 7-subsets of the rank-7 masks."""
    cases = best_all = best_five = 0
    for chosen in combinations(range(len(hi)), 7):
        cases += 1
        union = 0
        for i in chosen:
            union |= hi[i]
        best_all = max(best_all, union.bit_count())
        best_five = max(best_five, (union & fivemask).bit_count())
    return {'cases': cases, 'best_full_covered': best_all, 'best_five_covered': best_five}


def t6_scan(hi, uni, fivemask):
    """P13 T5_7 case t=6: six rank-7 masks plus one low word."""
    cases = r5_open = 0
    full_sat = None
    for chosen in combinations(range(len(hi)), 6):
        cases += 1
        union = 0
        for i in chosen:
            union |= hi[i]
        if uni.one_cover(fivemask & ~union) is not None:
            r5_open += 1
        if uni.one_cover(uni.full & ~union) is not None and full_sat is None:
            full_sat = list(chosen)
    return {'cases': cases, 'r5_completable_by_one_low': r5_open, 'full_sat': full_sat}


def p12_search(hi5, uni5):
    """P12 R5 high-rank finite cases: 4 rank-7 + 2 low (lowest missing row
    pivot, as in the receipt's trial count), 5 rank-7 + 1 low, and 6 rank-7."""
    t4_cases = t4_trials = 0
    t4_sat = None
    for chosen in combinations(range(len(hi5)), 4):
        t4_cases += 1
        union = 0
        for i in chosen:
            union |= hi5[i]
        missing = uni5.full & ~union
        if not missing:
            t4_sat = list(chosen)
            break
        pivot = (missing & -missing).bit_length() - 1
        avail = uni5.support[pivot]
        while avail:
            b = avail & -avail
            w = b.bit_length() - 1
            avail -= b
            t4_trials += 1
            rest = missing & ~uni5.low[w]
            if not rest or uni5.one_cover(rest) is not None:
                t4_sat = (list(chosen), w)
                break
        if t4_sat:
            break
    t5_cases = 0
    t5_sat = None
    for chosen in combinations(range(len(hi5)), 5):
        t5_cases += 1
        union = 0
        for i in chosen:
            union |= hi5[i]
        if uni5.one_cover(uni5.full & ~union) is not None:
            t5_sat = list(chosen)
            break
    t6_cases = t6_best = 0
    t6_sat = None
    for chosen in combinations(range(len(hi5)), 6):
        t6_cases += 1
        union = 0
        for i in chosen:
            union |= hi5[i]
        t6_best = max(t6_best, union.bit_count())
        if union == uni5.full:
            t6_sat = list(chosen)
    return {'t4_cases': t4_cases, 't4_first_low_trials': t4_trials, 't4_sat': t4_sat,
            't5_cases': t5_cases, 't5_sat': t5_sat,
            't6_cases': t6_cases, 't6_best_covered': t6_best, 't6_sat': t6_sat}
