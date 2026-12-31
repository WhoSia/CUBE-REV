"""General R(T) family verifier: subsets separable by a length-L0 word.

For a tracked-piece transducer T (state set S, 18 actions, radix-valued
readout) the family R_L0(T) collects every subset A of S, 3 <= |A| <= 5,
that some word of length exactly L0 separates (pairwise distinct
observation histories).  Histories only grow with length, so separability
at length L0 equals separability at any shorter length.

Enumerative checks on two clean-room transducers:
  * edge12 (flip readout): R_4 equals the frozen 1,192-source family
    exactly (220 + 492 + 480); L0=3 and L0=5 give the boundary counts.
  * corner8 (twist readout): R_4 is all 182 3..5-subsets of the 8 slots.
"""
from itertools import combinations

import corner_model as cn
import cube_model as cm

# (family size, split by subset size) of R_L0(T) for each L0.
EDGE_L0 = {3: (510, {3: 212, 4: 298, 5: 0}),
           4: (1192, {3: 220, 4: 492, 5: 480}),
           5: (1491, {3: 220, 4: 495, 5: 776})}
CORNER_L0 = {3: (104, {3: 56, 4: 48, 5: 0}),
             4: (182, {3: 56, 4: 70, 5: 56}),
             5: (182, {3: 56, 4: 70, 5: 56})}


def _at_most_one(mask):
    return mask & (mask - 1) == 0


def candidate_subsets(n):
    out = []
    for k in (3, 4, 5):
        out.extend(sum(1 << i for i in c) for c in combinations(range(n), k))
    return out


def partitions_at(maps, states, length, radix):
    """Observation partitions of the states over all 18^length words."""
    n = len(states)
    bits = 1 if radix == 2 else 2
    seen = set()

    def walk(depth, cur, code):
        if depth == length:
            blocks = {}
            for i in range(n):
                blocks[code[i]] = blocks.get(code[i], 0) | (1 << i)
            seen.add(tuple(sorted(blocks.values())))
            return
        shift = bits * depth
        for mp in maps:
            nxt = tuple(mp[x] for x in cur)
            walk(depth + 1, nxt,
                 tuple(code[i] | ((nxt[i] % radix) << shift) for i in range(n)))

    walk(0, tuple(states), (0,) * n)
    return seen


def family_at(maps, states, length, radix):
    subsets = candidate_subsets(len(states))
    hit = 0
    for blocks in partitions_at(maps, states, length, radix):
        for i, m in enumerate(subsets):
            if (hit >> i) & 1:
                continue
            if all(_at_most_one(b & m) for b in blocks):
                hit |= 1 << i
    return {subsets[i] for i in range(len(subsets)) if (hit >> i) & 1}


def _sizes(family):
    return {k: sum(1 for m in family if m.bit_count() == k) for k in (3, 4, 5)}


def _one_run(maps, states, radix, table, frozen=None):
    out = {}
    for l0 in sorted(table):
        fam = family_at(maps, states, l0, radix)
        want_size, want_split = table[l0]
        rec = {'family_size': len(fam), 'by_size': _sizes(fam),
               'expected_size': want_size, 'expected_by_size': want_split}
        rec['ok'] = len(fam) == want_size and rec['by_size'] == want_split
        if frozen is not None and l0 == 4:
            rec['equals_frozen_1192'] = fam == frozen
            rec['frozen_missing'] = len(frozen - fam)
            rec['frozen_extra'] = len(fam - frozen)
            rec['ok'] = rec['ok'] and rec['equals_frozen_1192']
        out[str(l0)] = rec
    return out


def run(frozen_family=None):
    frozen = set(cm.basis_masks() if frozen_family is None else frozen_family)
    edge = _one_run(cm.derive_moves(), [2 * i for i in range(12)], 2, EDGE_L0, frozen)
    corner = _one_run(cn.corner_move_maps(), cn.twist0_states(), 3, CORNER_L0)
    ok = all(v['ok'] for v in list(edge.values()) + list(corner.values()))
    return {'edge12': edge, 'corner8': corner, 'frozen_family_size': len(frozen), 'all_ok': ok}
