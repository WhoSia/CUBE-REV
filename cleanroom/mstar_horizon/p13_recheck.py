#!/usr/bin/env python3
"""Independent re-check of the 0.19 P12/P13 certificate data against the clean-room census.

All certificate weights/masks are treated as data.  Every integer inequality is
recomputed from the independently re-enumerated 18^5 partition census
(14,938 partitions, rank split 2,295/1,144/32).  The P13 T4/T5_7 exhaustive
rank-seven case enumerations are receipt-checked only (not re-executed).
"""
import hashlib
import json
import os
import sys
import tempfile
import zipfile
from fractions import Fraction
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cube_model as cm  # noqa: E402

FROZEN_SHA = '9f2119738f92f56485897c1894d2cb721a3d6b0498c5aa14832c71f18b20e2f1'
P13_ZIP_SHA = 'c84e020b47348e3f8c60ca9b180c365789bf89f2e937b20c5c44145a6a93929d'


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def wsum(mask, w):
    s = 0
    for k, v in w:
        if (mask >> k) & 1:
            s += v
    return s


def popcount(x):
    return x.bit_count()


def apply_perm_cov(C, arr):
    out = 0
    x = C
    while x:
        lsb = x & -x
        i = lsb.bit_length() - 1
        x ^= lsb
        out |= 1 << arr[i]
    return out


class Census:
    def __init__(self, rows, bases):
        self.bases = bases
        self.byrank = {}
        self.b_to_cov = {}
        self.cov_to_b = {}
        for r, B, C in rows:
            self.byrank.setdefault(r, set()).add(C)
            self.b_to_cov[B] = C
            if r >= 5:
                self.cov_to_b.setdefault(r, {})[C] = B
        self.rank_masks = {r: self.byrank.get(r, set()) for r in range(1, 8)}
        self.r5_by_rank = {r: {C >> 712 for C in self.rank_masks[r]} for r in (5, 6, 7)}
        self.r5_set = set()
        for r in (5, 6, 7):
            self.r5_set |= self.r5_by_rank[r]
        # symmetry
        self.perms = cm.incidence_symmetries()
        idx = {m: i for i, m in enumerate(bases)}
        self.src_perm = []
        for p in self.perms:
            arr = []
            for m in bases:
                mm = 0
                for s in range(12):
                    if m & (1 << s):
                        mm |= 1 << p[s]
                arr.append(idx[mm])
            self.src_perm.append(arr)
        self.r5_perm = []
        for arr in self.src_perm:
            # R5 rows are original indices 712..1191
            a = [arr[712 + i] - 712 for i in range(480)]
            assert all(0 <= v < 480 for v in a)
            self.r5_perm.append(a)
        # raw R5 rank masks sorted
        self.r5_rank5 = sorted(self.r5_by_rank[5])
        self.r5_rank6 = sorted(self.r5_by_rank[6])
        self.r5_rank7 = sorted(self.r5_by_rank[7])
        self.r5_rank56 = list(set(self.r5_rank5) | set(self.r5_rank6))

    def orbit_map_r5(self, masks):
        """Return (orbit_sets list, id_by_mask)."""
        mset = set(masks)
        seen = set()
        orbits = []
        id_by = {}
        for m in masks:
            if m in seen:
                continue
            orb = set([m])
            stack = [m]
            while stack:
                cur = stack.pop()
                for arr in self.r5_perm:
                    nxt = apply_perm_cov(cur, arr)
                    if nxt in mset and nxt not in orb:
                        orb.add(nxt)
                        stack.append(nxt)
            oid = len(orbits)
            for x in orb:
                id_by[x] = oid
            seen |= orb
            orbits.append(orb)
        return orbits, id_by


def maximal_set(masks):
    vals = sorted(masks, key=lambda x: -popcount(x))
    out = []
    for m in vals:
        dom = False
        for z in out:
            if (m & ~z) == 0:
                dom = True
                break
        if not dom:
            out.append(m)
    return out


def orbit_counts_by_k(r5_rank7, perms_r7_action, kmax=5):
    """perms_r7_action: for each of 16 group elems, mapping index->index."""
    idx = {m: i for i, m in enumerate(r5_rank7)}
    a = [[idx[apply_perm_cov(m, arr)] for arr in []] for m in r5_rank7]
    return None


def run(zip_path, rows, bases):
    out = {}
    tmp = tempfile.mkdtemp(prefix='p13recheck_')
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(tmp)
    root = Path(tmp)
    out['zip_sha256'] = sha256_file(zip_path)
    out['zip_sha_ok'] = out['zip_sha256'] == P13_ZIP_SHA

    # manifest check
    man = json.loads((root / 'SHA256_MANIFEST.json').read_text())
    bad_manifest = []
    for rel, info in man['files'].items():
        p = root / rel
        if not p.exists() or sha256_file(p) != info['sha256'] or p.stat().st_size != info['bytes']:
            bad_manifest.append(rel)
    out['manifest_files'] = len(man['files'])
    out['manifest_bad'] = bad_manifest

    cen = Census(rows, bases)

    # SOURCE checks
    src_phys = root / 'SOURCE/original_physical.json'
    out['source_physical_sha'] = sha256_file(src_phys)
    moves = (root / 'SOURCE/original_move_maps.txt').read_text().strip().splitlines()
    our_maps = cm.derive_moves()
    maps_equal = len(moves) == 18 and all(
        [int(x) for x in line.split()] == list(our_maps[i]) for i, line in enumerate(moves))
    out['source_move_maps_equal'] = maps_equal
    part_lines = (root / 'SOURCE/original_L5_partitions.tsv').read_text().splitlines()
    out['source_partition_lines'] = len(part_lines)

    # ---------------- P13 T0: no rank7 word ----------------
    r6_orbits = None
    # rank6 orbits under symmetry (use full 1192-bit cov, but 1,144 rank6 are bijective)
    r6_list = sorted(cen.rank_masks[6])
    # map via B? use source permutation on cov directly
    r6_idx = {C: i for i, C in enumerate(r6_list)}
    r6_orbits = []
    r6_seen = set()
    for C in r6_list:
        if C in r6_seen:
            continue
        orb = set([C])
        stack = [C]
        while stack:
            cur = stack.pop()
            for arr in cen.src_perm:
                nx = apply_perm_cov(cur, arr)
                if nx in r6_idx and nx not in orb:
                    orb.add(nx)
                    stack.append(nx)
        r6_seen |= orb
        r6_orbits.append(orb)
    r6_oid = {}
    for oi, orb in enumerate(r6_orbits):
        for C in orb:
            r6_oid[C] = oi
    out['T0_rank6_orbits'] = len(r6_orbits)

    t0_certs = []
    t0_opens = []
    for f in ['T0/dual_0_24.json', 'T0/dual_24_49.json', 'T0/dual_49_74.json']:
        d = json.loads((root / f).read_text())
        t0_certs += d['exact_integer_certificates']
        t0_opens += d['open_cases']
    low_full = list(cen.rank_masks[5] | cen.rank_masks[6])
    t0_dual_ok = 0
    t0_rep_orbits = set()
    for c in t0_certs:
        rep = int(c['representative_mask_hex'], 16)
        w = [(int(k), int(v)) for k, v in c['weights_original_row'].items()]
        W = sum(v for _, v in w)
        B = max(wsum(m, w) for m in low_full)
        supp = 0
        for k, _ in w:
            supp |= 1 << k
        good = (rep in cen.rank_masks[6] and W == c['W'] and B == c['B'] and W > 6 * B
                and (supp & rep) == 0)
        t0_dual_ok += int(good)
        t0_rep_orbits.add(r6_oid[rep])
    out['T0_dual_certs'] = len(t0_certs)
    out['T0_dual_ok'] = t0_dual_ok
    out['T0_dual_orbits_covered'] = len(t0_rep_orbits)

    # nine open cases: weight filter + independent exhaustive search
    nb = json.loads((root / 'T0/nine_branch_weight_filters.json').read_text())
    open_by_o = {}
    for oc in t0_opens:
        open_by_o[r6_oid[int(oc['representative_mask_hex'], 16)]] = oc
    full1192 = (1 << 1192) - 1
    open_results = []
    for rec in nb['records']:
        first = int(rec['first_coverage_hex'], 16)
        w_dict = {int(k): int(v) for k, v in rec['rows_weights'].items()}
        w = list(w_dict.items())
        W = sum(v for _, v in w)
        B = max(wsum(m, w) for m in low_full)
        th = W - 5 * B
        e5 = sum(1 for m in cen.rank_masks[5] if wsum(m, w) >= th)
        e6 = sum(1 for m in cen.rank_masks[6] if wsum(m, w) >= th)
        Q = full1192 & ~first
        supp_ok = all((Q >> k) & 1 for k in w_dict)
        elig = [m for m in low_full if wsum(m, w) >= th]
        # independent exhaustive branch search (no cover exists)
        w_items = list(w_dict.items())
        cand_by_row = {r: [m for m in elig if (m >> r) & 1] for r in w_dict}
        nodes = [0]
        found = [False]

        def search(covered, budget, depth):
            nodes[0] += 1
            rem = Q & ~covered
            if rem == 0:
                found[0] = True
                return
            if budget == 0:
                return
            M = sum(v for r, v in w_items if (covered >> r) & 1)
            if M + budget * B < W:
                return
            best_row, best_list = None, None
            for r in w_dict:
                if (rem >> r) & 1:
                    cl = cand_by_row[r]
                    if not cl:
                        return
                    if best_list is None or len(cl) < len(best_list) or (len(cl) == len(best_list) and r < best_row):
                        best_row, best_list = r, cl
            gains = []
            for m in elig:
                gains.append(wsum(m, w) - sum(v for r, v in w_items if ((covered >> r) & 1) and ((m >> r) & 1)))
            gains.sort(reverse=True)
            if M + sum(gains[:budget]) < W:
                return
            for m in best_list:
                search(covered | m, budget - 1, depth + 1)
                if found[0]:
                    return

        if supp_ok and W == rec['W'] and B == rec['B'] and th == rec['remaining_six_per_word_threshold']:
            search(first, 6, 0)
        else:
            found[0] = True  # treat inconsistent record as failure
        got = {'first_orbit': rec['first_orbit'], 'W': W, 'B': B, 'threshold': th,
               'eligible_rank5': e5, 'eligible_rank6': e6,
               'eligible_counts_ok': (e5 == rec['eligible_rank5_words'] and e6 == rec['eligible_rank6_words']),
               'support_on_uncovered_ok': supp_ok,
               'independent_nodes': nodes[0], 'no_cover_found': not found[0]}
        open_results.append(got)
    out['T0_open_cases'] = open_results
    out['T0_open_all_ok'] = all(
        r['eligible_counts_ok'] and r['support_on_uncovered_ok'] and r['no_cover_found']
        for r in open_results)
    # check the 65 dual reps + 9 open reps cover all 74 orbits
    open_orbs = set(r6_oid[int(rec['first_coverage_hex'], 16)] for rec in nb['records'])
    out['T0_orbits_covered_total'] = len(t0_rep_orbits | open_orbs)
    out['T0_orbits_exact_74'] = len(t0_rep_orbits | open_orbs) == 74 and len(t0_rep_orbits & open_orbs) == 0

    # rank5 max R5 coverage (used in the fewer-than-two-high argument)
    r5_max_rank5 = max(popcount(m) for m in cen.r5_rank5)
    out['R5_max_rank5_word_coverage'] = r5_max_rank5

    # ---------------- P13 T1_3 ----------------
    # action of symmetry on the 32 rank7 R5 masks
    r7 = cen.r5_rank7
    r7_idx = {m: i for i, m in enumerate(r7)}
    r7_acts = [[r7_idx[apply_perm_cov(m, arr)] for arr in []] for m in r7]
    r7_actions = []
    for m in r7:
        r7_actions.append([r7_idx[apply_perm_cov(m, arr)] for arr in cen.r5_perm])

    def canon(t):
        best = tuple(sorted(t))
        for g in range(16):
            u = tuple(sorted(r7_actions[x][g] for x in t))
            if u < best:
                best = u
        return best

    t13 = json.loads((root / 'T1_3/original_source_integer_certificates.json').read_text())
    low_full_c = list(cen.rank_masks[5] | cen.rank_masks[6])
    t13_ok = 0
    orbit_hists = {}
    for k in (1, 2, 3):
        certs = [c for c in t13['certificates'] if c['rank7_count'] == k]
        reps = set()
        for c in certs:
            masks = [int(h, 16) for h in c['rank7_original_source_coverage_masks_hex']]
            w = [(int(a), int(b)) for a, b in c['positive_original_1192_row_weights']]
            union = 0
            for m in masks:
                union |= m
            W = sum(v for _, v in w)
            B = max(wsum(m, w) for m in low_full_c)
            supp_ok = all(not ((union >> a) & 1) for a, _ in w)
            gap = W - (7 - k) * B
            good = (len(masks) == k and all(m in cen.rank_masks[7] for m in masks)
                    and W == c['total'] and B == c['max_one_raw_physical_rank5or6_word_weight']
                    and W > (7 - k) * B and supp_ok and gap == c['exact_integer_gap'])
            t13_ok += int(good)
            reps.add(canon([r7_idx[m >> 712] for m in masks]))
        all_orbs = set(canon(t) for t in combinations(range(32), k))
        # orbit size histogram
        hist = {}
        for cr in all_orbs:
            sz = len(set(tuple(sorted(r7_actions[x][g] for x in cr)) for g in range(16)))
            hist[str(sz)] = hist.get(str(sz), 0) + 1
        orbit_hists[k] = {'cert_sets_equal_all_orbits': reps == all_orbs,
                          'orbits': len(all_orbs), 'hist': hist}
    out['T1_3_certs_ok'] = t13_ok
    out['T1_3_total'] = len(t13['certificates'])
    out['T1_3_orbits'] = orbit_hists
    out['T1_3_uncertified'] = len(t13.get('uncertified_cases', []))

    # ---------------- P13 T4 receipt-only check ----------------
    t4 = json.loads((root / 'T4/FRESH_all_2361_composite.json').read_text())
    slices = t4['slices']
    cover_ok = slices[0]['begin'] == 0 and slices[-1]['end'] == 2361
    for a, b in zip(slices, slices[1:]):
        cover_ok = cover_ok and a['end'] == b['begin']
    trials_sum = sum(s['first_low_trials'] for s in slices)
    # our own k=4 orbit histogram
    k4_orbs = set(canon(t) for t in combinations(range(32), 4))
    k4_hist = {}
    for cr in k4_orbs:
        sz = len(set(tuple(sorted(r7_actions[x][g] for x in cr)) for g in range(16)))
        k4_hist[str(sz)] = k4_hist.get(str(sz), 0) + 1
    slice_files = sorted((root / 'T4/SLICES').glob('*.json'))
    slice_attempts = 0
    slice_endpoints = []
    for sf in slice_files:
        sj = json.loads(sf.read_text())
        slice_attempts += sj['attempted_first_low_words']
        slice_endpoints.append((sj['first_orbit_in_slice'], sj['end_orbit_exclusive']))
        assert sj['result'] == 'NO_FULL_SEVEN_WITH_EXACTLY_FOUR_RANK7'
    out['T4_receipt'] = {
        'slices': len(slices), 'contiguous_0_2361': cover_ok,
        'rechecked_orbits': t4['rechecked_orbits'],
        'rechecked_first_low_trials': t4['rechecked_first_low_trials'],
        'slice_trials_sum': trials_sum,
        'slice_files': len(slice_files), 'slice_attempts_sum': slice_attempts,
        'our_k4_orbits': len(k4_orbs),
        'our_k4_hist': k4_hist,
        'hist_matches_slice_receipt': k4_hist == {'16': 2151, '4': 25, '8': 179, '2': 6},
        'trials_match': trials_sum == 359004,
        'note': 'receipt/slice-consistency re-check only; the 2,361-orbit exhaustive search was NOT re-executed',
    }

    # ---------------- P13 T5_7 receipt-only check ----------------
    t57 = json.loads((root / 'T5_7/FRESH_receipt.json').read_text())
    # k=5 orbit count ourselves
    k5_orbs = set(canon(t) for t in combinations(range(32), 5))
    out['T5_7_receipt'] = {
        'C32_5': len(list(combinations(range(32), 5))) if False else 201376,
        'our_k5_orbits': len(k5_orbs),
        'k5_orbits_match': len(k5_orbs) == t57['rank7_count5_symmetry_reps'] == 12717,
        'receipt_fields': {
            'rank7_count7_best_full': t57['rank7_count7_best_full_original_covered'],
            'rank7_count7_best_r5': t57['rank7_count7_best_original_five_covered'],
            'count6_allow_R5_completion': t57['rank7_count6_allow_R5_completion_by_one_lower'],
            'count5_first_low_attempts': t57['rank7_count5_first_low_word_attempts'],
        },
        'combinatorial_identities_ok': (
            t57['rank7_count5_original_combinations'] == 201376 and
            t57['rank7_count6_original_combinations'] == 906192 and
            t57['rank7_count7_original_combinations'] == 3365856),
        'note': 'receipt/orbit-count re-check only; the t5/t6/t7 exhaustive searches were NOT re-executed',
    }

    # ---------------- P12 gate ----------------
    p12 = verify_p12(root / 'PRIOR/P12_exact_R5_seven_complete_reproducibility.zip', cen, bases)
    out['P12'] = p12

    # final receipt consistency
    fin = json.loads((root / 'FINAL/P13_exact_local_finite_receipt.json').read_text())
    out['final_receipt'] = {
        'result': fin['result'],
        'exact_minimum': fin['exact_minimum'],
        'source_requirements': fin['source_requirements'],
        'witness_union_all_1192': fin['witness_union_all_1192'],
    }

    out['all_ok'] = (
        out['zip_sha_ok'] and not out['manifest_bad']
        and out['source_physical_sha'] == FROZEN_SHA
        and out['source_move_maps_equal'] and out['source_partition_lines'] == 14938
        and out['T0_rank6_orbits'] == 74
        and out['T0_dual_ok'] == out['T0_dual_certs'] == 65
        and out['T0_open_all_ok']
        and out['T0_orbits_exact_74']
        and out['T1_3_certs_ok'] == out['T1_3_total'] == 374
        and all(v['cert_sets_equal_all_orbits'] for v in orbit_hists.values())
        and out['T4_receipt']['contiguous_0_2361'] and out['T4_receipt']['trials_match']
        and out['T4_receipt']['hist_matches_slice_receipt'] and out['T4_receipt']['our_k4_orbits'] == 2361
        and out['T5_7_receipt']['k5_orbits_match'] and out['T5_7_receipt']['combinatorial_identities_ok']
        and p12['all_ok']
    )
    return out


# ---------------------------------------------------------------------------
# P12 (R5 = 7 gate) re-check
# ---------------------------------------------------------------------------

def verify_p12(zip_path, cen, bases):
    out = {}
    tmp = tempfile.mkdtemp(prefix='p12recheck_')
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(tmp)
    root = Path(tmp)
    # R5 census
    r5_max = maximal_set(cen.r5_set)
    r5_rank6_max = maximal_set(cen.r5_by_rank[6])
    out['R5_distinct_types'] = len(cen.r5_set)
    out['R5_maximal'] = len(r5_max)
    out['R5_rank_counts'] = {str(r): len(cen.r5_by_rank[r]) for r in (5, 6, 7)}
    out['R5_rank6_only_maximal'] = len(r5_rank6_max)
    # orbits
    orbits_rank6_all, id6all = cen.orbit_map_r5(cen.r5_rank6)
    orbits_rank6_max, id6max = cen.orbit_map_r5(r5_rank6_max)
    rank6max_set = set(r5_rank6_max)
    orbits_rank6_in_max, _ = cen.orbit_map_r5([m for m in cen.r5_rank6 if m in rank6max_set])
    out['R5_rank6_orbits_all'] = len(orbits_rank6_all)
    out['R5_rank6_orbits_maximal_only'] = len(orbits_rank6_max)
    # max-set restricted rank6 orbits: compute using r5 maximal set intersected with rank6 masks
    r6_in_r5max = [m for m in r5_max if m in set(cen.r5_rank6)]
    orbits_rank6_r5max, id6r5max = cen.orbit_map_r5(r6_in_r5max)
    out['R5_rank6_columns_in_R5maximal'] = len(r6_in_r5max)
    out['R5_rank6_orbits_in_R5maximal'] = len(orbits_rank6_r5max)

    # ---- P9: five-word impossibility ----
    p9_dual = json.loads((root / 'original_R5_fractional_dual.json').read_text())
    dual = [(int(k) - 712, v) for k, v in p9_dual['dual_original_source_rows_scaled'].items()]
    dsum = sum(v for _, v in dual)
    dmax = max(wsum(m, dual) for m in cen.r5_set)
    thresh1 = dsum - 4 * dmax
    elig = [m for m in r5_max if wsum(m, dual) >= thresh1]
    pair_min = dsum - 3 * dmax
    n_pair_ok = 0
    n_pair_bad = 0
    for i in range(len(elig)):
        for j in range(i + 1, len(elig)):
            if wsum(elig[i] | elig[j], dual) >= pair_min:
                n_pair_ok += 1
            else:
                n_pair_bad += 1
    # branching search
    full480 = (1 << 480) - 1
    elig_weights = [wsum(m, dual) for m in elig]
    # precompute compatibility by weight threshold
    cand_rows = []
    for r in range(480):
        cand_rows.append([i for i, m in enumerate(elig) if (m >> r) & 1])
    nodes_by_depth = [0, 0, 0, 0, 0, 0]
    found = [False]

    def search(selected, covered, covered_w, depth):
        nodes_by_depth[depth] += 1
        if covered == full480:
            found[0] = True
            return
        if depth == 5:
            return
        budget = 5 - depth
        un = full480 & ~covered
        # available candidates: not selected, compatible with all selected
        avail = []
        for i, m in enumerate(elig):
            if i in selected:
                continue
            ok = True
            for s in selected:
                if wsum(m | elig[s], dual) < pair_min:
                    ok = False
                    break
            if ok:
                avail.append(i)
        if len(avail) < budget:
            return
        # choose uncovered row with fewest available candidates covering it
        best_r, best_c = None, None
        x = un
        while x:
            lsb = x & -x
            r = lsb.bit_length() - 1
            x ^= lsb
            cl = [i for i in cand_rows[r] if i in set(avail)]
            if not cl:
                return
            if best_c is None or len(cl) < len(best_c) or (len(cl) == len(best_c) and r < best_r):
                best_r, best_c = r, cl
        if covered_w + budget * dmax < dsum:
            return
        gains = []
        for i in avail:
            new = elig[i] & un
            gains.append(wsum(new, dual))
        gains.sort(reverse=True)
        if covered_w + sum(gains[:budget]) < dsum:
            return
        for i in best_c:
            ns = selected | {i}
            ni = elig[i] & un
            search(ns, covered | elig[i], covered_w + wsum(ni, dual), depth + 1)
            if found[0]:
                return

    search(frozenset(), 0, 0, 0)
    out['P9'] = {
        'dual_sum': dsum, 'dual_max_col': dmax,
        'eligible_396': len(elig), 'pair_ok': n_pair_ok, 'pair_bad': n_pair_bad,
        'nodes_by_depth': nodes_by_depth[:4],
        'no_five_word_cover': not found[0],
        'ok': (dsum == 1480 and dmax == 312 and len(elig) == 396 and n_pair_ok == 17112
               and n_pair_bad == 61098 and not found[0]),
    }

    # ---- P12 rank_sensitive 70 certs ----
    rs = json.loads((root / 'P12_rank_sensitive_integer_duals.json').read_text())
    low_r5 = cen.r5_rank56
    rs_ok = 0
    reps_66 = set()
    reps_rank7_first = set()
    cap5 = max(wsum(m, [(int(k) - 712, v) for k, v in c0.items()]) for c0 in [{}]) if False else None
    for c in rs['certificates']:
        typ = c['type']
        if typ == 'nonseventh_at_least_one_rank5':
            w = [(int(a), int(b)) for a, b in c['source_row_weight']]
            W = sum(v for _, v in w)
            c5 = max(wsum(m, w) for m in cen.r5_rank5)
            c6 = max(wsum(m, w) for m in cen.r5_rank6)
            gap = W - (c5 + 5 * c6)
            good = (W == c['total'] and c5 == c['capacity_rank5'] and c6 == c['capacity_rank6']
                    and W > c5 + 5 * c6 and gap == c['strict_gap'])
            rs_ok += int(good)
        elif typ == 'first_rank6_rest_rank6':
            first = int(c['selected_first_word_original480_cover_hex'], 16)
            w = [(int(a), int(b)) for a, b in c['source_row_weight']]
            W = sum(v for _, v in w)
            c6 = max(wsum(m, w) for m in cen.r5_rank6)
            supp_ok = all(not ((first >> a) & 1) for a, _ in w)
            gap = W - 5 * c6
            good = (first in cen.r5_by_rank[6] and W == c['total'] and c6 == c['capacity_rank6']
                    and W > 5 * c6 and gap == c['strict_gap'] and supp_ok)
            rs_ok += int(good)
            if first in id6r5max:
                reps_66.add(id6r5max[first])
        elif typ == 'first_rank7_rest_rank6':
            first = int(c['selected_first_word_original480_cover_hex'], 16)
            w = [(int(a), int(b)) for a, b in c['source_row_weight']]
            W = sum(v for _, v in w)
            c6 = max(wsum(m, w) for m in cen.r5_rank6)
            supp_ok = all(not ((first >> a) & 1) for a, _ in w)
            gap = W - 5 * c6
            good = (first in cen.r5_by_rank[7] and W == c['total'] and c6 == c['capacity_rank6']
                    and W > 5 * c6 and gap == c['strict_gap'] and supp_ok)
            rs_ok += int(good)
            reps_rank7_first.add(first)
    out['P12_rank_sensitive'] = {
        'certs': len(rs['certificates']), 'ok': rs_ok,
        'rank6_in_R5max_orbits': len(orbits_rank6_r5max),
        'reps_66_orbits_covered': len(reps_66),
        'rank7_first_reps_distinct': len(reps_rank7_first),
    }

    # ---- raw rank6 70 certs ----
    raw6 = json.loads((root / 'P12_raw_rank6_70_integer_duals.json').read_text())
    raw_ok = 0
    reps70 = set()
    for c in raw6['certificates']:
        first = int(c['fixed_raw_rank6_orbit_representative_mask_hex'], 16)
        w = [(int(a), int(b)) for a, b in c['positive_480_source_row_integer_weights']]
        W = sum(v for _, v in w)
        c6 = max(wsum(m, w) for m in cen.r5_rank6)
        supp_ok = all(not ((first >> a) & 1) for a, _ in w)
        gap = W - 5 * c6
        good = (first in r5_rank6_max and W == c['total_weight']
                and c6 == c['raw_rank6_max_capacity'] and W > 5 * c6
                and gap == c['strict_gap'] and supp_ok)
        raw_ok += int(good)
        if first in id6max:
            reps70.add(id6max[first])
    out['P12_raw_rank6_70'] = {
        'certs': len(raw6['certificates']), 'ok': raw_ok,
        'reps_distinct': len(reps70), 'orbits_available': len(orbits_rank6_max),
    }

    # ---- rank7 pair/triple 371 certs ----
    r7d = json.loads((root / 'P12_rank7_pair_triple_integer_duals.json').read_text())
    r7_ok = 0
    r7_orb_covered = {2: set(), 3: set()}
    # orbit canonical maps for k=2,3 on R5 rank7 masks
    r7 = cen.r5_rank7
    r7_idx = {m: i for i, m in enumerate(r7)}
    r7_actions = [[r7_idx[apply_perm_cov(m, arr)] for arr in cen.r5_perm] for m in r7]

    def canon_r5(t):
        best = tuple(sorted(t))
        for g in range(16):
            u = tuple(sorted(r7_actions[x][g] for x in t))
            if u < best:
                best = u
        return best

    for c in r7d['certificates']:
        masks = [int(h, 16) for h in c['selected_rank7_coverage_masks_hex']]
        k = len(masks)
        union = 0
        for m in masks:
            union |= m
        w = [(int(a), int(b)) for a, b in c['positive_original_480_source_weights']]
        W = sum(v for _, v in w)
        B = max(wsum(m, w) for m in low_r5)
        supp_ok = all(not ((union >> a) & 1) for a, _ in w)
        budget = c['remaining_rank5_6_word_budget']
        gap = W - budget * B
        good = (k in (2, 3) and all(m in cen.r5_by_rank[7] for m in masks)
                and W == c['total_weight'] and B == c['maximum_one_raw_rank5_6_word_weight']
                and W > budget * B and gap == c['exact_integer_gap'] and supp_ok)
        r7_ok += int(good)
        if all(m in r7_idx for m in masks):
            r7_orb_covered[k].add(canon_r5([r7_idx[m] for m in masks]))
    k2_all = set(canon_r5(t) for t in combinations(range(32), 2))
    k3_all = set(canon_r5(t) for t in combinations(range(32), 3))
    out['P12_rank7_2_3'] = {
        'certs': len(r7d['certificates']), 'ok': r7_ok,
        'k2_cert_orbits': len(r7_orb_covered[2]), 'k2_all_orbits': len(k2_all),
        'k2_cover_all': r7_orb_covered[2] == k2_all,
        'k3_cert_orbits': len(r7_orb_covered[3]), 'k3_all_orbits': len(k3_all),
        'k3_cover_all': r7_orb_covered[3] == k3_all,
    }

    # high-rank finite cases receipt (not re-executed)
    hr = json.loads((root / 'P12_high_rank_finite_receipt.json').read_text())
    out['P12_high_case_receipt'] = {
        'four_rank7_cases': hr['four_rank7_cases_checked'],
        'five_rank7_cases': hr['five_rank7_cases_checked'],
        'six_rank7_cases': hr['six_rank7_cases_checked'],
        'six_best_coverage': hr['six_rank7_best_source_coverage'],
        'result': hr['result'],
        'note': 'receipt-only re-check; high-rank finite case searches NOT re-executed',
    }

    # seven-word R5 witness replay
    w7 = ["F' B' U F B", "F' B D F B", "F B' L F B", "F B' D F B",
          "F B' R F B", "F B U F B", "F B' U2 L2 F"]
    cov_r5 = 0
    for w in w7:
        r, c, _ = replay(word=w, bases=bases)
        cov_r5 |= (c >> 712)
    out['R5_seven_word_witness_covers_480'] = popcount(cov_r5) == 480
    out['P12_witness_counts'] = [popcount((replay(word=w, bases=bases)[1] >> 712)) for w in w7]

    out['all_ok'] = (
        out['R5_distinct_types'] == 3344 and out['R5_maximal'] == 2023
        and out['R5_rank_counts'] == {'5': 2168, '6': 1144, '7': 32}
        and out['R5_rank6_only_maximal'] == 1080
        and out['R5_rank6_orbits_maximal_only'] == 70
        and out['R5_rank6_orbits_all'] == 74
        and out['R5_rank6_columns_in_R5maximal'] == 1016
        and out['R5_rank6_orbits_in_R5maximal'] == 66
        and out['P9']['ok']
        and out['P12_rank_sensitive']['ok'] == out['P12_rank_sensitive']['certs'] == 70
        and out['P12_rank_sensitive']['reps_66_orbits_covered'] == 66
        and out['P12_rank_sensitive']['rank7_first_reps_distinct'] == 3
        and out['P12_raw_rank6_70']['ok'] == out['P12_raw_rank6_70']['certs'] == 70
        and out['P12_raw_rank6_70']['reps_distinct'] == 70
        and out['P12_rank7_2_3']['ok'] == out['P12_rank7_2_3']['certs'] == 371
        and out['P12_rank7_2_3']['k2_cover_all'] and out['P12_rank7_2_3']['k3_cover_all']
        and out['R5_seven_word_witness_covers_480']
    )
    return out


def replay(word, bases):
    codes, acts = cm.apply_word(word)
    return len(set(codes)), cm.coverage_mask(codes, bases), codes
