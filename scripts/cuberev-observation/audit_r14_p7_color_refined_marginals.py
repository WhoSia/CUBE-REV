#!/usr/bin/env python3
"""R14-P7: color-refined marginal DP successor partitions.

Pure Python/stdlib. Small finite controls only; not a full-cube policy proof.
The two channels are coupled only by equality of permutation parity.
"""
from itertools import permutations, product
from functools import lru_cache
import random, json, time

COLORS = "URFDLB"

def parity(p):
    return sum(p[i] > p[j] for i in range(len(p)) for j in range(i + 1, len(p))) & 1

def explicit_words(types, mod):
    out = [[], []]
    n = len(types)
    for p in permutations(range(n)):
        for x in product(range(mod), repeat=n - 1):
            ori = x + ((-sum(x)) % mod,)
            word = ''.join(types[p[i]][(j + ori[i]) % mod]
                           for i in range(n) for j in range(mod))
            out[parity(p)].append(word)
    return out

def legal_states(E, C):
    ew, cw = explicit_words(E, 2), explicit_words(C, 3)
    return tuple((e, c) for p in (0, 1) for e in ew[p] for c in cw[p])

def factor_counts(types, mod, observations, metric, forced):
    """Counts assignments by (permutation parity, exact error signature)."""
    n = len(types)
    seq = list(observations) + [forced]
    by_slot = {}
    for t, (slot, color) in enumerate(seq):
        by_slot.setdefault(slot, []).append((t, color))
    allowed = []
    for i in range(n):
        opts = []
        for label, word in enumerate(types):
            for shift in range(mod):
                mismatches = []
                for side in range(mod):
                    for t, color in by_slot.get(i * mod + side, ()):
                        if word[(side + shift) % mod] != color:
                            mismatches.append(t)
                if metric == "sticker":
                    sig = len(mismatches)
                elif metric == "frame":
                    sig = 0
                    for t in mismatches:
                        sig |= 1 << t
                else:
                    raise ValueError(metric)
                opts.append((label, shift, sig))
        allowed.append(opts)

    @lru_cache(None)
    def dp(used, sign, residue, sig):
        i = used.bit_count()
        if i == n:
            return (((sign, sig), 1),) if residue == 0 else ()
        acc = {}
        for label, shift, delta in allowed[i]:
            if used >> label & 1:
                continue
            next_sign = sign ^ ((used >> (label + 1)).bit_count() & 1)
            next_sig = sig + delta if metric == "sticker" else sig | delta
            for (p, s), count in dp(used | (1 << label), next_sign,
                                    (residue + shift) % mod, next_sig):
                acc[(p, s)] = acc.get((p, s), 0) + count
        return tuple(acc.items())
    return dict(dp(0, 0, 0, 0))

def all_marginals(types, mod, observations, metric):
    return {(slot, color): factor_counts(types, mod, observations, metric,
                                         (slot, color))
            for slot in range(len(types) * mod) for color in COLORS}

def successor_profiles(edge_marginals, corner_marginals, metric, budget,
                        edge_slots, corner_slots):
    """All paired-query successor partitions from channel marginals."""
    profiles = {}
    for i in range(edge_slots):
        for j in range(corner_slots):
            branches = {}
            for a, b in product(COLORS, repeat=2):
                count = 0
                for (pe, se), ne in edge_marginals[i, a].items():
                    for (pc, sc), nc in corner_marginals[j, b].items():
                        if pe != pc:
                            continue
                        cost = se + sc if metric == "sticker" else (se | sc).bit_count()
                        if cost <= budget:
                            count += ne * nc
                if count:
                    branches[(a, b)] = count
            profiles[(i, j)] = branches
    return profiles

def direct_branch(states, edge_obs, corner_obs, query, metric, budget):
    """Independent direct state enumeration, including the next reported pair."""
    i, j = query
    out = {}
    for e, c in states:
        em0 = [e[x] != y for x, y in edge_obs]
        cm0 = [c[x] != y for x, y in corner_obs]
        base = sum(em0) + sum(cm0) if metric == "sticker" else sum(x or y for x, y in zip(em0, cm0))
        if base > budget:
            continue
        for a, b in product(COLORS, repeat=2):
            de, dc = (e[i] != a), (c[j] != b)
            cost = base + int(de) + int(dc) if metric == "sticker" else base + int(de or dc)
            if cost <= budget:
                out[(a, b)] = out.get((a, b), 0) + 1
    return out

def sample_history(states, edge_slots, corner_slots, metric, budget, seed):
    rng = random.Random(seed)
    state = rng.choice(states)
    er, cr = [], []
    for _ in range(3):
        i, j = rng.randrange(edge_slots), rng.randrange(corner_slots)
        er.append((i, state[0][i])); cr.append((j, state[1][j]))
    if metric == "sticker":
        positions = [("e", t) for t in range(3)] + [("c", t) for t in range(3)]
        for channel, t in rng.sample(positions, k=budget):
            target = er if channel == "e" else cr
            i, color = target[t]
            target[t] = (i, next(x for x in COLORS if x != color))
    else:
        for t in rng.sample(range(3), k=budget):
            target = er if rng.random() < .5 else cr
            i, color = target[t]
            target[t] = (i, next(x for x in COLORS if x != color))
    return tuple(er), tuple(cr)

def run_small_court():
    E, C = ('UR', 'UF', 'UL'), ('URF', 'UFL', 'ULB')
    states = legal_states(E, C)
    assert len(states) == 648
    cases, checked, marginal_calls = 0, 0, 0
    for metric in ('sticker', 'frame'):
        for budget in (1, 2):
            for k in range(3):
                er, cr = sample_history(states, 6, 9, metric, budget,
                                        20261214 + 100 * (metric == 'frame') + 10 * budget + k)
                em = all_marginals(E, 2, er, metric)
                cm = all_marginals(C, 3, cr, metric)
                marginal_calls += len(em) + len(cm)
                profiles = successor_profiles(em, cm, metric, budget, 6, 9)
                for q in product(range(6), range(9)):
                    assert profiles[q] == direct_branch(states, er, cr, q, metric, budget), (metric, budget, q)
                    checked += 1
                cases += 1
    return {"legal_states": 648, "histories": cases,
            "successor_partitions_directly_checked": checked,
            "marginal_dp_calls": marginal_calls,
            "naive_dp_calls": cases * 54 * 36 * 2,
            "dp_call_reduction_factor": round(cases * 54 * 36 * 2 / marginal_calls, 2)}

def run_larger_court():
    E, C = ('UR', 'UF', 'UL', 'UB'), ('URF', 'UFL', 'ULB', 'UBR')
    states = legal_states(E, C)
    assert len(states) == 62208
    results = {}
    for metric, seed in (("sticker", 47), ("frame", 48)):
        er, cr = sample_history(states, 8, 12, metric, 1, seed)
        em = all_marginals(E, 2, er, metric)
        cm = all_marginals(C, 3, cr, metric)
        profiles = successor_profiles(em, cm, metric, 1, 8, 12)
        rng = random.Random(seed + 1000)
        checks = rng.sample(list(profiles), 3)
        for q in checks:
            assert profiles[q] == direct_branch(states, er, cr, q, metric, 1), (metric, q)
        results[metric] = {"query_profiles_generated": len(profiles),
                           "direct_full_state_checks": len(checks),
                           "marginal_dp_calls": len(em) + len(cm)}
    return {"legal_states": 62208, "results": results}

def main():
    small = run_small_court()
    larger = run_larger_court()
    print(json.dumps({"result": "R14_P7_COLOR_REFINED_MARGINAL_DP_PASS",
                      "small_court": small, "larger_court": larger,
                      "scope": "exact finite controls; not a full 3x3 cube Bellman policy or optimality theorem",
                      "claim_ceiling": "marginal factorization preserves exact successor partitions in tested sticker/frame micro-models; full-cube geometry and adaptive policy remain separate obligations"}, indent=2, sort_keys=True))

if __name__ == '__main__':
    main()
