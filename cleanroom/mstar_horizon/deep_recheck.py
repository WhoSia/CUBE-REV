"""Deep re-execution of the P13 T4 / T5_7 and P12 high-rank finite searches.

The first clean-room verifier re-checked these three sub-stages from their
receipts only.  Here they
are executed on the freshly enumerated 18^5 census with independent code
(rank7_sets / rank7_search / rank7_scans): no 0.19 script is imported.
"""
import os
import sys
import time
from multiprocessing import get_context
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import cube_model as cm  # noqa: E402
import rank7_claims as rc  # noqa: E402
import rank7_compare as cmp  # noqa: E402
import rank7_scans as sc  # noqa: E402
import rank7_search as sr  # noqa: E402
import rank7_sets as rs  # noqa: E402
import rank7_support as sp  # noqa: E402


def _t4_chunk(args):
    reps, hi, low, full = args
    return sr.t4_search(reps, hi, sp.Universe(low, full))


def t4_all(reps, hi, low, full):
    workers = min(4, os.cpu_count() or 1)
    if workers == 1 or len(reps) < 8:
        return _t4_chunk((reps, hi, low, full))
    chunks = [reps[i::workers] for i in range(workers)]
    try:
        with get_context('fork').Pool(workers) as pool:
            out = pool.map(_t4_chunk, [(c, hi, low, full) for c in chunks])
    except Exception:
        return _t4_chunk((reps, hi, low, full))
    return sum(o[0] for o in out), next((o[1] for o in out if o[1]), None)


def _orbits(sets):
    reps4, hist4 = rs.orbit_reps(len(sets['hi']), sets['hi_maps'], 4)
    reps5, hist5 = rs.orbit_reps(len(sets['hi']), sets['hi_maps'], 5)
    return reps4, hist4, reps5, hist5


def structure_check(rows, bases, p13_root, p12_root):
    """Fast: census sizes, symmetry orbits and receipt-internal consistency."""
    sets = rs.build(rows, bases, cm.incidence_symmetries())
    reps4, hist4, reps5, _ = _orbits(sets)
    mism = cmp.structure(sets, reps4, hist4, reps5,
                         rc.p13_claims(p13_root), rc.p12_claims(p12_root))
    return {'mismatches': mism, 'ok': not mism}


def deep_run(rows, bases, p13_root, p12_root):
    """Full re-execution of P13 T4, P13 T5_7 and the P12 high-rank finite cases."""
    t0 = time.monotonic()
    sets = rs.build(rows, bases, cm.incidence_symmetries())
    reps4, hist4, reps5, hist5 = _orbits(sets)
    claims13, claims12 = rc.p13_claims(p13_root), rc.p12_claims(p12_root)
    struct_mism = cmp.structure(sets, reps4, hist4, reps5, claims13, claims12)
    hi = sets['hi']
    t1 = time.monotonic()
    t4_trials, t4_sat = t4_all(reps4, hi, sets['low'], rs.FULL1192)
    t4_secs = round(time.monotonic() - t1, 2)
    t2 = time.monotonic()
    uni = sp.Universe(sets['low'], rs.FULL1192)
    t5_trials, t5_sat = sr.t5_search(reps5, hi, uni)
    t7 = sc.t7_scan(hi, rs.FIVEMASK)
    t6 = sc.t6_scan(hi, uni, rs.FIVEMASK)
    t57_secs = round(time.monotonic() - t2, 2)
    t3 = time.monotonic()
    p12 = sc.p12_search(sets['hi_r5'], sp.Universe(sets['low_r5'], rs.FULL480))
    p12_secs = round(time.monotonic() - t3, 2)
    computed = {
        'T4': {'orbits': len(reps4), 'hist': {str(k): v for k, v in hist4.items()},
               'trials': t4_trials, 'sat': t4_sat, 'seconds': t4_secs},
        'T5': {'orbits': len(reps5), 'hist': {str(k): v for k, v in hist5.items()},
               'trials': t5_trials, 'sat': t5_sat},
        'T7': t7, 'T6': t6, 'P12': p12,
    }
    mism = struct_mism + cmp.deep(computed, claims13, claims12)
    keep = ('low_closed', 'low5_closed', 'hi_closed', 'hi5_closed', 'group_order',
            'rank_sizes', 'r5_rank_sizes')
    return {'sets': {k: sets[k] for k in keep},
            'mask_counts': {'low': len(sets['low']), 'hi': len(hi),
                            'low_r5': len(sets['low_r5']), 'hi_r5': len(sets['hi_r5'])},
            'computed': computed, 'mismatches': mism, 'ok': not mism,
            'seconds': {'t4': t4_secs, 't5_7': t57_secs, 'p12': p12_secs,
                        'total': round(time.monotonic() - t0, 2)}}
