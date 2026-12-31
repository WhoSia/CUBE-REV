"""Coverage sets for the deep rank-7 finite re-checks (fresh 18^5 census).

Each row of the fresh census (mstar_core.rs mode l5) is one observation
partition with its rank and its 1,192-bit source-coverage mask.  The rank
5/6 masks form the low set; the rank-7 masks are the 32 high masks.  The 16
signed coordinate automorphisms of the 12 slots permute the frozen sources
and therefore the coverage masks; closure of the low and high sets under
all 16 is asserted, and the induced action on the 32 high masks gives the
symmetry orbits of their k-subsets.  R5 is the 480 five-slot sources
(basis bits 712..1191).
"""
from collections import Counter
from itertools import combinations

FULL1192 = (1 << 1192) - 1
FULL480 = (1 << 480) - 1
FIVEMASK = FULL480 << 712
R5_SHIFT = 712


def load_census(path):
    rows = []
    for line in open(path):
        if not line.strip():
            continue
        r, b, c = line.rstrip('\n').split('\t')
        rows.append((int(r), int(b, 16), int(c, 16)))
    return rows


def induced(bases, slot_perm):
    """Source-index permutation of the frozen family under a slot permutation."""
    index = {m: i for i, m in enumerate(bases)}
    arr = [0] * len(bases)
    for i, m in enumerate(bases):
        mm = 0
        for s in range(12):
            if (m >> s) & 1:
                mm |= 1 << slot_perm[s]
        arr[i] = index[mm]
    return arr


def _act(mask, arr):
    out = 0
    while mask:
        b = mask & -mask
        out |= 1 << arr[b.bit_length() - 1]
        mask -= b
    return out


def orbit_reps(n, maps, k):
    """Lexicographic orbit representatives of k-subsets and orbit-size histogram."""
    seen = set()
    reps = []
    hist = Counter()
    for tup in combinations(range(n), k):
        if tup in seen:
            continue
        orb = {tuple(sorted(g[i] for i in tup)) for g in maps}
        seen |= orb
        reps.append(tup)
        hist[len(orb)] += 1
    return reps, dict(hist)


def build(rows, bases, slot_perms, shift=R5_SHIFT):
    by = {}
    for r, _, c in rows:
        by.setdefault(r, set()).add(c)
    hi = sorted(by[7])
    low = sorted(by[5] | by[6])
    r5 = {r: sorted({c >> shift for c in by[r]}) for r in (5, 6, 7)}
    src = [induced(bases, p) for p in slot_perms]
    src5 = [[v - shift for v in a[shift:]] for a in src]
    low_r5 = sorted(set(r5[5]) | set(r5[6]))
    low_set, low5_set = set(low), set(low_r5)
    hi_idx = {m: i for i, m in enumerate(hi)}
    hi5_idx = {m: i for i, m in enumerate(r5[7])}
    hi_maps = [[hi_idx.get(_act(x, a), len(hi)) for x in hi] for a in src]
    hi5_maps = [[hi5_idx.get(_act(x, a), len(r5[7])) for x in r5[7]] for a in src5]
    return {
        'low': low, 'hi': hi, 'low_r5': low_r5, 'hi_r5': r5[7],
        'partitions': len(rows),
        'rank_sizes': {str(r): len(by[r]) for r in sorted(by)},
        'r5_rank_sizes': {str(r): len(r5[r]) for r in (5, 6, 7)},
        'r5_total_types': len(set(r5[5]) | set(r5[6]) | set(r5[7])),
        'group_order': len({tuple(g) for g in hi_maps}),
        'low_closed': all(_act(x, a) in low_set for x in low for a in src),
        'low5_closed': all(_act(x, a) in low5_set for x in low_r5 for a in src5),
        'hi_closed': all(sorted(g) == list(range(len(hi))) for g in hi_maps),
        'hi5_closed': all(sorted(g) == list(range(len(r5[7]))) for g in hi5_maps),
        'hi_maps': hi_maps, 'hi5_maps': hi5_maps,
    }
