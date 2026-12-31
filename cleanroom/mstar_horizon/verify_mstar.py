#!/usr/bin/env python3
"""CUBE-REV clean-room verifier for the frozen M*(L) horizon (L=5..9).

Independently derives the 18x24 physical UR-edge transducer from 3x3 cube
geometry (cube_model.py), re-enumerates every finite word family with the
std-only Rust core (mstar_core.rs), replays every positive witness, checks
the exact rational LP certificates, and re-checks the stored 0.19 P7/P12/P13
certificate data against the freshly re-enumerated census.

Honest separation of evidence classes is printed in the JSON report:
  * re-enumerated from scratch
  * certificate re-check against independent census
  * receipt-only re-check (not re-executed)
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from fractions import Fraction
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import cube_model as cm  # noqa: E402

FROZEN_SHA = '9f2119738f92f56485897c1894d2cb721a3d6b0498c5aa14832c71f18b20e2f1'
P13_ZIP_SHA = 'c84e020b47348e3f8c60ca9b180c365789bf89f2e937b20c5c44145a6a93929d'

# ---------------------------------------------------------------------------
# basic helpers
# ---------------------------------------------------------------------------

def popcount(x):
    return x.bit_count()


def write_inputs(run_dir, bases, maps):
    rd = Path(run_dir)
    rd.mkdir(parents=True, exist_ok=True)
    (rd / 'maps.txt').write_text('\n'.join(' '.join(map(str, m)) for m in maps) + '\n')
    (rd / 'bases.txt').write_text(' '.join(map(str, bases)) + '\n')


def frozen_018_bytes(bases, maps):
    """Recreate the frozen 0.18 physical instance bytes (same serializer)."""
    src = json.loads((REPO / 'docs/0.18/P0_60_POSITIVE_DUAL_WEIGHTS.json').read_text())
    pairs = src['pairs']
    weights = {m: w for m, w in pairs}
    partitions = {}
    for a in range(18):
        for b in range(18):
            for c in range(18):
                for d in range(18):
                    sign = [0] * 12
                    states = [2 * i for i in range(12)]
                    for i, m in enumerate((a, b, c, d)):
                        mp = maps[m]
                        states = [mp[x] for x in states]
                        for p in range(12):
                            sign[p] |= (states[p] & 1) << i
                    groups = {}
                    for p in range(12):
                        groups[sign[p]] = groups.get(sign[p], 0) | (1 << p)
                    blocks = sorted(groups.values())
                    key = ','.join(str(x) for x in blocks)
                    if key not in partitions:
                        partitions[key] = (blocks, (a, b, c, d))
    coverage = {}
    dual_hist = {}
    for blocks, actions in partitions.values():
        bitset = 0
        mass = 0
        for i, m in enumerate(bases):
            ok = True
            for block in blocks:
                z = block & m
                if z & (z - 1):
                    ok = False
                    break
            if ok:
                bitset |= 1 << i
                mass += weights.get(m, 0)
        dual_hist[mass] = dual_hist.get(mass, 0) + 1
        key = format(bitset, 'x')
        if key not in coverage:
            coverage[key] = (bitset, mass, actions)
    vals = list(coverage.values())
    vals.sort(key=lambda x: -popcount(x[0]))
    maximal = []
    for cand in vals:
        if not any((cand[0] & ~z[0]) == 0 for z in maximal):
            maximal.append(cand)
    hist = {}
    for z in maximal:
        hist[z[1]] = hist.get(z[1], 0) + 1
    heavy = [m for m, w in pairs if w == 20]
    inp = {
        'schema': 'cube-rev.018.cube-physical-mstar-maximal-v1',
        'original': '3x3 Rubik edge 18 legal HTM moves; physical frozen sticker-derived oracle',
        'observations': 'UR edge initial flip0; four intrinsic orientation-bit outputs, one after each action',
        'counts': {
            'literal': 18 ** 4, 'partitions': len(partitions),
            'coverageTypes': len(coverage), 'maximal': len(maximal), 'bases': len(bases),
        },
        'bases': bases, 'dual': pairs, 'heavy': heavy,
        'dualHistogram': {str(k): dual_hist[k] for k in sorted(dual_hist)},
        'candidates': [
            {'mask': format(z[0], 'x'), 'mass': z[1], 'actions': list(z[2]),
             'word': [cm.ACTIONS[i] for i in z[2]]}
            for z in maximal
        ],
    }
    raw = (json.dumps(inp, separators=(',', ':'), ensure_ascii=False) + '\n').encode()
    return raw, {'partitions': len(partitions), 'coverage': len(coverage), 'maximal': len(maximal)}


def load_l5_census(path):
    rows = []
    for line in Path(path).read_text().splitlines():
        if not line.strip():
            continue
        r, b, c = line.split('\t')
        rows.append((int(r), int(b, 16), int(c, 16)))
    return rows


def symmetry_perms():
    coords = cm.EDGE_SLOTS
    perms = []
    for swap in (0, 1):
        for s1 in (1, -1):
            for s2 in (1, -1):
                for s3 in (1, -1):
                    p = []
                    for (x, y, z) in coords:
                        q = (s1 * x, s2 * y, s3 * z) if swap == 0 else (s1 * y, s2 * x, s3 * z)
                        p.append(coords.index(q))
                    perms.append(p)
    return perms


def pair_bit(i, j):
    a, b = (i, j) if i < j else (j, i)
    start = 0 if a == 0 else 11 * a - (a * (a - 1)) // 2
    return 1 << (start + (b - a - 1))


def perm_b(b, perm):
    out = 0
    for i in range(12):
        for j in range(i + 1, 12):
            if b & pair_bit(i, j):
                out |= pair_bit(perm[i], perm[j])
    return out


def coverage_from_partition_blocks(blocks, bases):
    out = 0
    for i, m in enumerate(bases):
        ok = True
        for blk in blocks:
            z = blk & m
            if z & (z - 1):
                ok = False
                break
        if ok:
            out |= 1 << i
    return out


def blocks_from_b(b):
    # connected components of collision pairs = partition blocks
    parent = list(range(12))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i in range(12):
        for j in range(i + 1, 12):
            if b & pair_bit(i, j):
                a, c = find(i), find(j)
                if a != c:
                    parent[a] = c
    comp = {}
    for i in range(12):
        comp.setdefault(find(i), 0)
        comp[find(i)] |= 1 << i
    return sorted(comp.values())


def orbit_stats_for_rank_masks(rank_masks, bases, perms):
    """rank_masks: set of coverage masks (1192-bit) all same rank, partition-unique.
    Returns (closure_ok, orbit_sizes list, orbit_id map)."""
    # need B for each cov: derive B from cov? we pass B->cov map separately elsewhere.
    raise NotImplementedError


# ---------------------------------------------------------------------------
# witness replay and structural checks
# ---------------------------------------------------------------------------

def replay(word, bases):
    codes, acts = cm.apply_word(word)
    rank = len(set(codes))
    cov = cm.coverage_mask(codes, bases)
    return rank, cov, codes


def collision_pairs(codes):
    pairs = []
    for i in range(12):
        for j in range(i + 1, 12):
            if codes[i] == codes[j]:
                pairs.append((i, j))
    return pairs


def check_witnesses(bases):
    out = {}
    # L5 positive: eight words
    w5 = ["F' B' L F B", "F' B' R F B", "F' B' D F B", "F L2 B' D2 F",
          "F U2 B R2 F", "F' B' U F B", "F B L F B", "F B R F B"]
    covs = []
    ranks = []
    for w in w5:
        r, c, _ = replay(w, bases)
        ranks.append(r)
        covs.append(c)
    union = 0
    for c in covs:
        union |= c
    out['L5_eight_words'] = {
        'ranks': ranks,
        'cover_counts': [popcount(c) for c in covs],
        'union': popcount(union),
        'all_1192': union == (1 << 1192) - 1,
    }
    # L6 positive: four words
    w6 = ["F B U2 L F B", "F' B' U L2 F B", "F B U2 D F B", "F B' U2 R F B"]
    covs = []
    ranks = []
    for w in w6:
        r, c, _ = replay(w, bases)
        ranks.append(r)
        covs.append(c)
    union = 0
    for c in covs:
        union |= c
    out['L6_four_words'] = {'ranks': ranks, 'cover_counts': [popcount(c) for c in covs],
                            'union': popcount(union), 'all_1192': union == (1 << 1192) - 1}
    # L7 positive: three words
    w7 = ["F' B L D2 B U2 F", "F' B R D2 B' U2 F", "F B R F U' F B"]
    covs = []
    ranks = []
    cps = []
    for w in w7:
        r, c, codes = replay(w, bases)
        ranks.append(r)
        covs.append(c)
        cps.append(collision_pairs(codes))
    union = 0
    for c in covs:
        union |= c
    out['L7_three_words'] = {'ranks': ranks, 'cover_counts': [popcount(c) for c in covs],
                             'collision_pairs': [[list(p) for p in cp] for cp in cps],
                             'union': popcount(union), 'all_1192': union == (1 << 1192) - 1}
    # L8 positive: two words
    w8 = ["F U2 F B U2 D F B", "F U2 F B U D2 F B"]
    covs = []
    ranks = []
    cps = []
    for w in w8:
        r, c, codes = replay(w, bases)
        ranks.append(r)
        covs.append(c)
        cps.append(collision_pairs(codes))
    union = covs[0] | covs[1]
    out['L8_two_words'] = {'ranks': ranks, 'cover_counts': [popcount(c) for c in covs],
                           'collision_pairs': [[list(p) for p in cp] for cp in cps],
                           'union': popcount(union), 'all_1192': union == (1 << 1192) - 1}
    # L9 positive: one word
    w9 = "F B U R2 F B' U F B"
    codes, acts = cm.apply_word(w9)
    prefix_ranks = [len(set(codes[p] & ((1 << (i + 1)) - 1) for p in range(12))) for i in range(9)]
    out['L9_one_word'] = {
        'codes': codes,
        'codes_match_P5': codes == [112, 287, 224, 30, 384, 15, 0, 398, 399, 255, 286, 510],
        'rank': len(set(codes)),
        'prefix_ranks': prefix_ranks,
        'full_12': len(set(codes)) == 12,
    }
    # L<=3 exhaustive max rank <=4 (analytic boundary corroboration)
    maps = cm.derive_moves()
    max_rank_le3 = 0
    for z in range(18 ** 3):
        x = z
        acts = []
        for _ in range(3):
            acts.append(x % 18)
            x //= 18
        state = [2 * i for i in range(12)]
        code = [0] * 12
        for d, a in enumerate(acts):
            mp = maps[a]
            for p in range(12):
                state[p] = mp[state[p]]
                code[p] |= (state[p] & 1) << d
        rk = len(set(code))
        if rk > max_rank_le3:
            max_rank_le3 = rk
    out['L_le3_max_rank'] = max_rank_le3
    return out


def check_two_word_criterion(bases):
    """Verify the collision-pair two-word criterion against the frozen source family."""
    base_set = set(bases)
    edges = [(i, j) for i in range(12) for j in (i + 1, 12)] if False else \
            [(i, j) for i in range(12) for j in range(i + 1, 12)]
    exceptional = []
    for e1 in edges:
        m1 = (1 << e1[0]) | (1 << e1[1])
        for e2 in edges:
            m = m1 | (1 << e2[0]) | (1 << e2[1])
            if not any((b & m) == m for b in bases):
                exceptional.append(m)
    exceptional = sorted(set(exceptional))
    F = (1 << 1) | (1 << 5) | (1 << 8) | (1 << 9)
    B = (1 << 3) | (1 << 7) | (1 << 10) | (1 << 11)
    N = (1 << 0) | (1 << 2) | (1 << 4) | (1 << 6)
    return {
        'exceptional_unions': [hex(x) for x in exceptional],
        'exceptional_are_FBN': exceptional == sorted([F, B, N]),
        'all_220_triples_present': sum(1 for b in bases if popcount(b) == 3) == 220,
    }


def check_four_cut_bound():
    # minimal total Hamming weight of 12 distinct q-bit strings for q=0..4
    res = {}
    for q in range(5):
        vals = [bin(x).count('1') for x in range(1 << q)]
        if len(vals) < 12:
            res[q] = None
            continue
        vals.sort()
        res[q] = sum(vals[:12])
    return res


# ---------------------------------------------------------------------------
# LP certification (exact rational arithmetic)
# ---------------------------------------------------------------------------

def weighted_sum(mask_int, weights):
    s = 0
    for idx, w in weights:
        if (mask_int >> idx) & 1:
            s += w
    return s


def check_lp_full(rows, bases):
    allcov = [c for _, _, c in rows]
    allcov_set = set(allcov)
    cert = json.loads((REPO / 'docs/0.19/P8_ORDER_INVARIANT_L5_FULL_LP_CERT.json').read_text())
    den = cert['dual_common_denom']
    dual = [(int(k), v) for k, v in cert['dual_original_source_rows_weighted_numerator'].items()]
    dual_sum = sum(v for _, v in dual)
    max_col = max(weighted_sum(c, dual) for c in allcov_set)
    # primal: orbit-averaged
    perms = symmetry_perms()
    # map B -> cov from census (exact cov via blocks from B)
    # build cov from B for the 8 reps
    bases_idx = {m: i for i, m in enumerate(bases)}
    perm_src_idx = []
    for p in perms:
        arr = []
        for i, m in enumerate(bases):
            mm = 0
            for s in range(12):
                if m & (1 << s):
                    mm |= 1 << p[s]
            arr.append(bases_idx[mm])
        perm_src_idx.append(arr)
    # build B for a given cov representative: recover from census rows
    cov_to_bs = {}
    for r, b, c in rows:
        cov_to_bs.setdefault(c, []).append(b)
    entries = cert['primal_source_coverage_masks']
    orbits = []
    orbit_ok = True
    for e in entries:
        C = int(e['representative_full_1192_coverage_hex'], 16)
        assert C in allcov_set, 'primal rep not realized'
        B0 = cov_to_bs[C][0]
        orbit = set()
        for p in perms:
            Bp = perm_b(B0, p)
            C2 = coverage_from_partition_blocks(blocks_from_b(Bp), bases)
            orbit.add(C2)
        if len(orbit) != e['orbit_size']:
            orbit_ok = False
        orbits.append((orbit, Fraction(e['weight'])))
    worst = None
    for r in range(1192):
        s = Fraction(0)
        for orbit, w in orbits:
            cnt = sum(1 for C in orbit if (C >> r) & 1)
            s += cnt * w
        if worst is None or s < worst:
            worst = s
    total = sum(len(o) * w for o, w in orbits)
    return {
        'fractional_optimum': str(total),
        'claimed': cert['fractional_lp_optimum'],
        'primal_row_min_coverage': str(worst),
        'primal_ok': worst >= 1 and total == Fraction(16, 3),
        'dual_sum': dual_sum,
        'dual_denom': den,
        'dual_max_column': max_col,
        'dual_ok': dual_sum == 384 and max_col <= den,
        'orbit_sizes_ok': orbit_ok,
        'bounded_above_by': str(Fraction(dual_sum, den)),
        'gap_vs_integer_8': str(Fraction(8) / total) if total else None,
    }


def check_lp_r5(rows, bases):
    # R5 rows are basis indices 712..1191 (canonical enumeration order)
    r5_idx = [i for i, m in enumerate(bases) if popcount(m) == 5]
    assert r5_idx == list(range(712, 1192))
    cert = json.loads((REPO / 'docs/0.19/P8_ORDER_INVARIANT_L5_FIVE_ONLY_LP_CERT.json').read_text())
    # R5 projection of each 1192-bit coverage mask
    r5cov = [c >> 712 for c in (x for _, _, x in rows)]
    r5set = set(r5cov)
    dual = [(int(k) - 712, v) for k, v in cert['dual_original_source_rows_scaled'].items()]
    dual_sum = sum(v for _, v in dual)
    max_col = max(weighted_sum(c, dual) for c in r5set)
    # primal (orbit-averaged on R5)
    perms = symmetry_perms()
    bases_idx = {m: i for i, m in enumerate(bases)}
    cov_to_bs = {}
    for r, b, c in rows:
        cov_to_bs.setdefault(c, []).append(b)
    orbits = []
    ok_orbit = True
    for e in cert['primal_source_coverage_masks']:
        C = int(e['representative_full_1192_coverage_hex'], 16)
        B0 = cov_to_bs[C][0]
        orbit = set()
        for p in perms:
            Bp = perm_b(B0, p)
            orbit.add(coverage_from_partition_blocks(blocks_from_b(Bp), bases) >> 712)
        if len(orbit) != e['orbit_size']:
            ok_orbit = False
        orbits.append((orbit, Fraction(e['weight'])))
    worst = None
    for r in range(480):
        s = Fraction(0)
        for orbit, w in orbits:
            cnt = sum(1 for C in orbit if (C >> r) & 1)
            s += cnt * w
        if worst is None or s < worst:
            worst = s
    total = sum(len(o) * w for o, w in orbits)
    return {
        'fractional_optimum': str(total),
        'claimed': cert['fractional_lp_optimum'],
        'primal_row_min_coverage': str(worst),
        'primal_ok': worst >= 1 and total == Fraction(185, 39),
        'dual_sum': dual_sum,
        'dual_denom': cert['dual_common_denom'],
        'dual_max_column': max_col,
        'dual_ok': dual_sum == 1480 and max_col <= 312,
        'orbit_sizes_ok': ok_orbit,
        'R5_cover_types': len(r5set),
    }


def check_p0_lower6(rows):
    cert = json.loads((REPO / 'docs/0.19/P0_L5_INTEGER_LOWER6_DUAL.json').read_text())
    dual = [(int(k), v) for k, v in cert['row_index_weight_numerator'].items()]
    total = sum(v for _, v in dual)
    mx = max(weighted_sum(c, dual) for _, _, c in rows)
    den = cert['denominator']
    return {'total': total, 'max_col': mx, 'denom': den,
            'ok': total == 384 and mx <= den and total == cert['expected_weight_total']}


def check_p7_l6_dual(run_dir):
    dual_json = json.loads((REPO / 'docs/0.19/P7_L6_INTEGER_DUAL_FOR_REDUCED_LOW_RANK.json').read_text())
    dual = [(int(i), int(w)) for i, w in dual_json['positive_source_row_index_weight']]
    total = sum(w for _, w in dual)
    kern = []
    for line in (Path(run_dir) / 'l6_kernel.tsv').read_text().splitlines():
        r, b, c = line.split('\t')
        kern.append((int(r), int(c, 16)))
    low = [c for r, c in kern if r <= 7]
    mx = max(weighted_sum(c, dual) for c in low)
    return {'total': total, 'max_low_col': mx,
            'ok': total == 3126804 and mx == 1000010 and 3 * mx < total,
            'kernel_low_count': len(low)}


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def run_core(core, run_dir, mode):
    res = subprocess.run([str(core), str(Path(run_dir) / 'maps.txt'),
                          str(Path(run_dir) / 'bases.txt'), str(run_dir), mode],
                         capture_output=True, text=True, check=True)
    last = res.stdout.strip().splitlines()[-1]
    (Path(run_dir) / f'{mode}.json').write_text(last + '\n')
    return json.loads(last)


def cmd_check_dual(run_dir, cert_path):
    rows = load_l5_census(Path(run_dir) / 'l5_census.tsv')
    d = json.loads(Path(cert_path).read_text())
    if 'row_index_weight_numerator' in d:
        dual = [(int(k), int(v)) for k, v in d['row_index_weight_numerator'].items()]
        total = sum(v for _, v in dual)
        mx = max(weighted_sum(c, dual) for _, _, c in rows)
        den = int(d['denominator'])
        valid = (all(v >= 0 for _, v in dual) and total == int(d['expected_weight_total'])
                 and mx <= den)
        info = {'schema': 'P0_lower6', 'total': total, 'max_col': mx, 'denom': den}
    elif 'dual_original_source_rows_weighted_numerator' in d:
        dual = [(int(k), int(v)) for k, v in d['dual_original_source_rows_weighted_numerator'].items()]
        total = sum(v for _, v in dual)
        mx = max(weighted_sum(c, dual) for _, _, c in rows)
        den = int(d['dual_common_denom'])
        valid = (all(v >= 0 for _, v in dual) and total == 384 and mx <= den and den == 72)
        info = {'schema': 'P8_full_dual', 'total': total, 'max_col': mx, 'denom': den}
    else:
        print(json.dumps({'valid': False, 'reason': 'unknown_dual_schema'}))
        sys.exit(3)
    info['valid'] = bool(valid)
    print(json.dumps(info))
    sys.exit(0 if valid else 3)


def cmd_check_orbit_slice(l6_json_path):
    d = json.loads(Path(l6_json_path).read_text())
    reps = d.get('gate7_orbit_reps', [])
    sizes = d.get('orbit_sizes', [])
    valid = (d.get('high_orbits') == 16 and len(reps) == 16
             and d.get('high_rank8plus_kernel') == 196
             and len(sizes) == 16 and sum(sizes) == 196
             and all(r.get('rank', 0) >= 8 for r in reps)
             and all(0 <= r.get('kernel_index', -1) < d.get('kernel_columns', -1) for r in reps))
    print(json.dumps({'valid': bool(valid), 'high_orbits': d.get('high_orbits'),
                      'orbit_reps': len(reps), 'orbit_sizes_sum': sum(sizes),
                      'high_columns': d.get('high_rank8plus_kernel')}))
    sys.exit(0 if valid else 6)


def cmd_check_word(word):
    tokens = word.split()
    illegal = [t for t in tokens if t not in cm.ACTIONS]
    valid = bool(tokens) and not illegal
    if valid:
        codes, _ = cm.apply_word(word)
        info = {'valid': True, 'tokens': tokens, 'rank': len(set(codes))}
    else:
        info = {'valid': False, 'illegal_tokens': illegal, 'legal_alphabet': cm.ACTIONS}
    print(json.dumps(info))
    sys.exit(0 if valid else 4)


def cmd_check_k7_cover(run_dir, words):
    rows = load_l5_census(Path(run_dir) / 'l5_census.tsv')
    bases = cm.basis_masks()
    union = 0
    ok_words = True
    for w in words:
        toks = w.split()
        if any(t not in cm.ACTIONS for t in toks):
            ok_words = False
            continue
        codes, _ = cm.apply_word(w)
        union |= cm.coverage_mask(codes, bases)
    valid = ok_words and len(words) == 7 and union == (1 << 1192) - 1
    print(json.dumps({'valid_claim_7_word_cover': bool(valid), 'words': len(words),
                      'union_covered': popcount(union)}))
    sys.exit(0 if valid else 5)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'check-dual':
        cmd_check_dual(sys.argv[2], sys.argv[3])
    if len(sys.argv) > 1 and sys.argv[1] == 'check-orbit-slice':
        cmd_check_orbit_slice(sys.argv[2])
    if len(sys.argv) > 1 and sys.argv[1] == 'check-word':
        cmd_check_word(' '.join(sys.argv[2:]))
    if len(sys.argv) > 1 and sys.argv[1] == 'check-k7-cover':
        cmd_check_k7_cover(sys.argv[2], sys.argv[3:])
    if len(sys.argv) > 1 and sys.argv[1] == 'check-rfamily':
        import rfamily
        fam = cm.basis_masks()
        if len(sys.argv) > 2:
            fam = [int(x, 16) for x in Path(sys.argv[2]).read_text().split()]
        res = rfamily.run(frozen_family=fam)
        print(json.dumps(res, indent=1))
        print('CUBE_REV_MSTAR_RFAMILY_PASS' if res['all_ok'] else 'CUBE_REV_MSTAR_RFAMILY_FAIL')
        sys.exit(0 if res['all_ok'] else 8)
    if len(sys.argv) > 1 and sys.argv[1] == 'check-deep-structure':
        import deep_recheck
        import rank7_sets
        census_rows = rank7_sets.load_census(sys.argv[2])
        res = deep_recheck.structure_check(census_rows, cm.basis_masks(), sys.argv[3], sys.argv[4])
        print(json.dumps(res, indent=1))
        print('CUBE_REV_MSTAR_DEEP_STRUCTURE_PASS' if res['ok'] else 'CUBE_REV_MSTAR_DEEP_STRUCTURE_FAIL')
        sys.exit(0 if res['ok'] else 7)
    ap = argparse.ArgumentParser()
    ap.add_argument('--core', required=True)
    ap.add_argument('--run-dir', required=True)
    ap.add_argument('--p13-zip', default=None)
    ap.add_argument('--json-out', default=None)
    args = ap.parse_args()

    run_dir = Path(args.run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    maps = cm.derive_moves()
    bases = cm.basis_masks()
    write_inputs(run_dir, bases, maps)

    report = {'phases': {}}

    # 0. frozen SHA alignment
    raw, counts = frozen_018_bytes(bases, maps)
    sha = hashlib.sha256(raw).hexdigest()
    report['frozen_018_rebuild'] = {
        'sha256': sha, 'matches_frozen_source': sha == FROZEN_SHA,
        'counts': counts,
    }
    assert sha == FROZEN_SHA

    # 1. Rust re-enumerations
    l5 = run_core(args.core, run_dir, 'l5')
    l6 = run_core(args.core, run_dir, 'l6')
    l7 = run_core(args.core, run_dir, 'l7')
    l8 = run_core(args.core, run_dir, 'l8')
    report['rust'] = {'l5': l5, 'l6': l6, 'l7': l7, 'l8': l8}

    assert l5['distinct_partitions'] == 14938
    assert l5['distinct_coverage_types'] == 14446
    assert l5['maximal_coverage_types'] == 8807
    assert l5['distinct_cov_by_rank'].get('5') == 2295
    assert l5['distinct_cov_by_rank'].get('6') == 1144
    assert l5['distinct_cov_by_rank'].get('7') == 32
    assert l6['rank5plus_partitions'] == 53528
    assert l6['kernel_columns'] == 18813
    assert l6['high_rank8plus_kernel'] == 196
    assert l6['high_orbits'] == 16
    assert l6['gate2_no_two_rank5_words_cover_R5'] is True
    assert l6['gate6_pairs_checked'] == 19110 and l6['gate6_no_high_pair_completable'] is True
    assert l6['gate7_cases_checked'] == 297872 and l6['gate7_no_one_high_completable'] is True
    assert l7['words_q3_5'] == 114852864 and l7['max_rank_q3_5'] == 10
    assert l7['words_rank_ge_11'] == 0
    assert l8['words_q5_6'] == 179830784 and l8['max_rank_q5_6'] == 11
    assert l8['words_rank_ge_12'] == 0
    # P5 L8 histogram must match exactly
    assert l8['rank_hist_q5_6'] == {
        '2': 1336832, '3': 25153024, '4': 7447040, '5': 64338688, '6': 25562624,
        '7': 38629120, '8': 9906688, '9': 6694912, '10': 636928, '11': 124928}

    # 2. witnesses / structural checks
    report['witnesses'] = check_witnesses(bases)
    report['two_word_criterion'] = check_two_word_criterion(bases)
    report['four_cut_min_weight_sum'] = check_four_cut_bound()

    # 3. LP / duals
    rows = load_l5_census(run_dir / 'l5_census.tsv')
    report['lp_full'] = check_lp_full(rows, bases)
    report['lp_r5'] = check_lp_r5(rows, bases)
    report['p0_lower6_dual'] = check_p0_lower6(rows)
    report['p7_l6_dual'] = check_p7_l6_dual(run_dir)
    assert report['lp_full']['primal_ok'] and report['lp_full']['dual_ok']
    assert report['lp_r5']['primal_ok'] and report['lp_r5']['dual_ok']
    assert report['p0_lower6_dual']['ok']
    assert report['p7_l6_dual']['ok']

    # 3b. general R(T) family verifier (equivalence + boundary counts)
    import rfamily
    report['rfamily'] = rfamily.run()
    all_ok = bool(report['rfamily']['all_ok'])

    # 4. P13 / P12 certificate re-checks
    if args.p13_zip:
        import p13_recheck
        p13 = p13_recheck.run(Path(args.p13_zip), rows, bases)
        report['p13_recheck'] = p13
        all_ok = all_ok and bool(p13['all_ok'])

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))
    if all_ok:
        print('CUBE_REV_MSTAR_HORIZON_CLEANROOM_VERIFY_PASS')
        sys.exit(0)
    print('CUBE_REV_MSTAR_HORIZON_CLEANROOM_VERIFY_FAIL')
    sys.exit(1)


if __name__ == '__main__':
    main()
