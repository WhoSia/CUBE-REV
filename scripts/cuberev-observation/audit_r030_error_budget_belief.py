#!/usr/bin/env python3
"""CUBE-REV 0.30: exact error-budget belief factorization audit.

The micro-court is an exhaustive 3-edge/3-corner parity-coupled model (648
complete states). It checks both individual-sticker and paired-frame error
budgets, adaptive query histories, exact successor partitions, and sector-DP
counts against direct complete-state filtering.

A separate full 3x3 cubie-sector DP computes exact posterior counts for one
24-frame one-pass transcript and one 46-frame fixed e=2 code schedule. It does
not enumerate the full cube state space and does not claim an adaptive policy.
"""
from __future__ import annotations
from collections import Counter, defaultdict
from itertools import permutations, product
import json, random

COLORS = "URFDLB"
MICRO_E = ("UR", "UF", "UL")
MICRO_C = ("URF", "UFL", "ULB")
FULL_E = ("UR", "UF", "UL", "UB", "DR", "DF", "DL", "DB", "FR", "FL", "BL", "BR")
FULL_C = ("URF", "UFL", "ULB", "UBR", "DFR", "DLF", "DBL", "DRB")


def parity(p):
    z = 0
    for i in range(len(p)):
        for j in range(i + 1, len(p)):
            z ^= int(p[i] > p[j])
    return z


def sector_words(types, mod):
    n = len(types)
    out = [[], []]
    for p in permutations(range(n)):
        for prefix in product(range(mod), repeat=n - 1):
            ori = prefix + ((-sum(prefix)) % mod,)
            word = "".join(types[p[i]][(side + ori[i]) % mod]
                           for i in range(n) for side in range(mod))
            out[parity(p)].append(word)
    return tuple(tuple(x) for x in out)


def make_history(state, frames, e_budget, metric, rng):
    """Generate a response-adaptive query path, then corrupt its replies."""
    edge, corner = state
    history = []
    for t in range(frames):
        # Query choices depend on the replies already seen (not on the hidden state).
        edge_slot = (sum(ord(x[2]) for x in history) + 3 * t) % len(edge)
        corner_slot = (sum(ord(x[3]) for x in history) + 5 * t) % len(corner)
        history.append([edge_slot, corner_slot, edge[edge_slot], corner[corner_slot]])
    if not e_budget:
        return tuple(tuple(x) for x in history)
    if metric == "sticker":
        slots = [(t, s) for t in range(frames) for s in (2, 3)]
        for t, s in rng.sample(slots, e_budget):
            old = history[t][s]
            history[t][s] = rng.choice([c for c in COLORS if c != old])
    elif metric == "frame":
        for t in rng.sample(range(frames), e_budget):
            # A paired-frame substitution may corrupt one or both components.
            which = rng.choice(("edge", "corner", "both"))
            if which in ("edge", "both"):
                old = history[t][2]
                history[t][2] = rng.choice([c for c in COLORS if c != old])
            if which in ("corner", "both"):
                old = history[t][3]
                history[t][3] = rng.choice([c for c in COLORS if c != old])
    else:
        raise ValueError(metric)
    return tuple(tuple(x) for x in history)


def sector_reqs(history, which):
    k = 0 if which == "edge" else 1
    return tuple((t, row_slot, reply) for t, row_slot, reply in
                 ((t, h[k], h[2 + k]) for t, h in enumerate(history)))


def mismatch_signature(word, reqs, metric):
    bad = [t for t, slot, reply in reqs if word[slot] != reply]
    if metric == "sticker":
        return len(bad)
    mask = 0
    for t in bad:
        mask |= 1 << t
    return mask


def signature_ok(a, b, budget, metric):
    if metric == "sticker":
        return a + b <= budget
    return (a | b).bit_count() <= budget


def explicit_fibers(words_by_parity, reqs, metric, budget):
    out = [defaultdict(list), defaultdict(list)]
    for p in (0, 1):
        for word in words_by_parity[p]:
            sig = mismatch_signature(word, reqs, metric)
            cost = sig if metric == "sticker" else sig.bit_count()
            if cost <= budget:
                out[p][sig].append(word)
    return out


def factor_candidates(Efib, Cfib, budget, metric):
    out = set()
    for p in (0, 1):
        for esig, ewords in Efib[p].items():
            for csig, cwords in Cfib[p].items():
                if signature_ok(esig, csig, budget, metric):
                    out.update(product(ewords, cwords))
    return out


def direct_candidates(states, history, budget, metric):
    out = set()
    for e, c in states:
        em = 0
        cm = 0
        for t, h in enumerate(history):
            if e[h[0]] != h[2]: em |= 1 << t
            if c[h[1]] != h[3]: cm |= 1 << t
        if metric == "sticker":
            survives = em.bit_count() + cm.bit_count() <= budget
        else:
            survives = (em | cm).bit_count() <= budget
        if survives:
            out.add((e, c))
    return out


def direct_partition(candidates, q):
    ei, ci = q
    out = Counter((e[ei], c[ci]) for e, c in candidates)
    return dict(out)


def factored_partition(Efib, Cfib, q, budget, metric):
    ei, ci = q
    out = Counter()
    for p in (0, 1):
        for esig, ewords in Efib[p].items():
            for csig, cwords in Cfib[p].items():
                if not signature_ok(esig, csig, budget, metric):
                    continue
                for e in ewords:
                    for c in cwords:
                        out[(e[ei], c[ci])] += 1
    return dict(out)


def sector_dp(types, mod, reqs, metric, budget):
    """Sparse exact matching DP by parity and sector error signature."""
    n = len(types)
    local = []
    for row in range(n):
        rowobs = [(t, slot % mod, reply) for t, slot, reply in reqs if slot // mod == row]
        choices = []
        for label in range(n):
            for ori in range(mod):
                bad = [t for t, side, reply in rowobs
                       if types[label][(side + ori) % mod] != reply]
                if metric == "sticker":
                    sig = len(bad)
                    if sig > budget: sig = budget + 1
                else:
                    sig = 0
                    for t in bad: sig |= 1 << t
                    if sig.bit_count() > budget: sig = -1
                choices.append((label, ori, sig))
        local.append(choices)

    dp = {(0, 0, 0, 0): 1}
    for row in range(n):
        nd = defaultdict(int)
        for (used, p, residue, sig), count in dp.items():
            for label, ori, local_sig in local[row]:
                bit = 1 << label
                if used & bit: continue
                if metric == "sticker":
                    nsig = sig + local_sig
                    if nsig > budget: continue
                else:
                    if local_sig < 0: continue
                    nsig = sig | local_sig
                    if nsig.bit_count() > budget: continue
                np = p ^ ((used >> (label + 1)).bit_count() & 1)
                nd[(used | bit, np, (residue + ori) % mod, nsig)] += count
        dp = nd
    full = (1 << n) - 1
    out = [defaultdict(int), defaultdict(int)]
    for (used, p, residue, sig), count in dp.items():
        if used == full and residue == 0:
            out[p][sig] += count
    return out


def combine_counts(Efib, Cfib, budget, metric):
    total = 0
    for p in (0, 1):
        for esig, ec in Efib[p].items():
            for csig, cc in Cfib[p].items():
                if signature_ok(esig, csig, budget, metric):
                    total += ec * cc
    return total


def micro_court():
    E = sector_words(MICRO_E, 2)
    C = sector_words(MICRO_C, 3)
    states = tuple((e, c) for p in (0, 1) for e in E[p] for c in C[p])
    assert len(states) == 648
    rng = random.Random(20261213)
    scenarios = 0
    sector_dp_checks = 0
    candidate_checks = 0
    branch_checks = 0
    for metric in ("sticker", "frame"):
        for budget in (0, 1, 2):
            for _ in range(12):
                state = rng.choice(states)
                history = make_history(state, 4, budget, metric, rng)
                er = sector_reqs(history, "edge")
                cr = sector_reqs(history, "corner")
                ef = explicit_fibers(E, er, metric, budget)
                cf = explicit_fibers(C, cr, metric, budget)
                edp = sector_dp(MICRO_E, 2, er, metric, budget)
                cdp = sector_dp(MICRO_C, 3, cr, metric, budget)
                for p in (0, 1):
                    assert {k:len(v) for k,v in ef[p].items()} == dict(edp[p])
                    assert {k:len(v) for k,v in cf[p].items()} == dict(cdp[p])
                sector_dp_checks += 1
                direct = direct_candidates(states, history, budget, metric)
                factored = factor_candidates(ef, cf, budget, metric)
                assert direct == factored
                assert len(direct) == combine_counts(edp, cdp, budget, metric)
                candidate_checks += 1
                for q in product(range(len(MICRO_E)*2), range(len(MICRO_C)*3)):
                    a = direct_partition(direct, q)
                    b = factored_partition(ef, cf, q, budget, metric)
                    assert a == b, (metric, budget, q, a, b)
                    assert sum(a.values()) == len(direct)
                    branch_checks += 1
                scenarios += 1
    alias = cardinality_alias_court(E, C, states)
    return {
        "legal_states": len(states), "scenarios": scenarios,
        "sector_dp_checks": sector_dp_checks,
        "candidate_set_checks": candidate_checks,
        "successor_query_partition_checks": branch_checks,
        "query_pairs_per_history": len(MICRO_E)*2*len(MICRO_C)*3,
        "error_fiber_cardinality_aliases": alias,
    }


def cardinality_alias_court(E, C, states):
    """Equal complete error-fiber cardinalities can still have different children."""
    examples = {}
    cases = [
        ("sticker", 1,
         ((0, 0, "U", "U"), (1, 1, "U", "F")),
         ((0, 0, "U", "U"), (1, 1, "U", "L"))),
        ("frame", 1,
         ((0, 0, "U", "U"), (1, 1, "R", "F")),
         ((0, 0, "U", "U"), (1, 1, "R", "L"))),
    ]
    for metric, budget, h1, h2 in cases:
        signatures = []
        profiles = []
        counts = []
        q = (0, 3)
        for h in (h1, h2):
            er = sector_reqs(h, "edge")
            cr = sector_reqs(h, "corner")
            ef = explicit_fibers(E, er, metric, budget)
            cf = explicit_fibers(C, cr, metric, budget)
            sig = (
                tuple((p, tuple(sorted((k, len(v)) for k, v in ef[p].items()))) for p in (0, 1)),
                tuple((p, tuple(sorted((k, len(v)) for k, v in cf[p].items()))) for p in (0, 1)),
            )
            cand = direct_candidates(states, h, budget, metric)
            part = direct_partition(cand, q)
            signatures.append(sig)
            profiles.append(tuple(sorted(part.values(), reverse=True)))
            counts.append(len(cand))
        assert signatures[0] == signatures[1]
        assert counts[0] == counts[1]
        assert profiles[0] != profiles[1]
        examples[metric] = {
            "budget": budget,
            "candidate_count": counts[0],
            "same_sector_error_fiber_cardinalities": True,
            "next_query": q,
            "branch_profile_a": profiles[0],
            "branch_profile_b": profiles[1],
        }
    return examples



def full_cube_dp_court():
    # Solved edge/corner assignment A and a legal same-corner edge 3-cycle B.
    # Rows UR, UF, UL retain U on side 0 while their other colors cycle.
    A = (
        "".join(x for row in FULL_E for x in row),
        "".join(x for row in FULL_C for x in row),
    )
    be = list(A[0])
    be[1], be[3], be[5] = A[0][3], A[0][5], A[0][1]
    B = ("".join(be), A[1])
    assert A != B
    assert sum(A[0][i] != B[0][i] for i in range(24)) == 3
    assert A[1] == B[1]
    # Verify both edge sectors are even permutations with even flip sum.
    def edge_sector(word):
        perm, flip = [], 0
        for i in range(12):
            pair = word[2*i:2*i+2]
            if pair in FULL_E: perm.append(FULL_E.index(pair))
            elif pair[::-1] in FULL_E:
                perm.append(FULL_E.index(pair[::-1])); flip ^= 1
            else: return False
        return len(set(perm)) == 12 and flip == 0 and parity(perm) == 0
    assert edge_sector(A[0]) and edge_sector(B[0])

    # 24-frame one-pass schedule: every edge and corner sticker once.
    hist24 = [[i, i, A[0][i], A[1][i]] for i in range(24)]
    # The phantom transcript agrees with A at address 1 and with B at 3 and 5.
    hist24[3][2] = B[0][3]
    hist24[5][2] = B[0][5]
    assert sum(A[0][h[0]] != h[2] for h in hist24) == 2
    assert sum(B[0][h[0]] != h[2] for h in hist24) == 1

    # 46-frame fixed e=2 schedule: every address twice except the two stickers
    # of one edge row and one corner row, which are read once.
    e_reads = [i for i in range(24) for _ in range(1 if i < 2 else 2)]
    c_reads = [i for i in range(24) for _ in range(1 if i < 2 else 2)]
    assert len(e_reads) == len(c_reads) == 46
    hist46 = [[ei, ci, A[0][ei], A[1][ci]] for ei, ci in zip(e_reads, c_reads)]
    first_e3 = e_reads.index(3)
    first_e5 = e_reads.index(5)
    hist46[first_e3][2] = B[0][3]
    hist46[first_e5][2] = B[0][5]
    assert sum(A[0][h[0]] != h[2] for h in hist46) == 2
    assert sum(B[0][h[0]] != h[2] for h in hist46) == 3

    def count_history(history, budget):
        er = sector_reqs(history, "edge")
        cr = sector_reqs(history, "corner")
        edp = sector_dp(FULL_E, 2, er, "sticker", budget)
        cdp = sector_dp(FULL_C, 3, cr, "sticker", budget)
        return combine_counts(edp, cdp, budget, "sticker")

    counts24 = {e: count_history(hist24, e) for e in (0, 1, 2)}
    assert counts24[0] == 0 and counts24[1] == 1 and counts24[2] >= 2
    counts46 = {e: count_history(hist46, e) for e in (0, 1, 2)}
    assert counts46[0] == 0 and counts46[1] == 0 and counts46[2] == 1
    return {
        "edge_states_per_sign": 490497638400,
        "corner_states_per_sign": 44089920,
        "pair_witness": {
            "legal_states": 2,
            "differing_edge_stickers": 3,
            "corner_state_identical": True,
            "24_frame_transcript_distance_to_A_and_B": [2, 1],
            "46_frame_transcript_distance_to_A_and_B": [2, 3],
        },
        "24_frame_one_pass_two_sticker_errors": counts24,
        "46_frame_fixed_schedule_two_sticker_errors": counts46,
        "schedule": "all 24 addresses once; then fixed multiplicity 2 except one edge/corner row at 1",
        "scope": "exact parity-factored sector-DP posterior counts; no full-state enumeration and no adaptive policy claim",
    }


def main():
    micro = micro_court()
    full = full_cube_dp_court()
    payload = {
        "result": "R030_ERROR_BUDGET_PARITY_FACTORIZATION_PASS",
        "micro_court": micro,
        "full_cube_court": full,
        "limits": [
            "micro model is exhaustive but only 3-edge/3-corner, not physical P48 geometry",
            "full-cube DP computes counts, not an adaptive minimax policy",
            "the SBFE paper's independent Bernoulli/Boolean-output model is not transferred",
            "no Lean, GitHub CI, physical sensor or human-cognition claim",
        ],
    }
    print(json.dumps(payload, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
