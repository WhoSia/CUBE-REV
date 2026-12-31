#!/usr/bin/env python3
"""Clean-room verifier for the VeriPB 3.0 dominance witness of column dominance.

Builds the edge12 L=4 hitting-set instance from cube geometry (hs_instance),
computes every column-dominance pair Sep(t) subset Sep(tp), generates the dom
step with witness sigma = {x_t -> 0, x_tp -> 1} and checks it independently
(dom_check).  The rejected weak witness {x_t -> 0} must fail on exactly |Sep(t)|
row goals.  The acyclic deletion ledger (pins first, then pair-dominance row
deletions) is verified too.

UNVERIFIED: the official veripb binary is not installed or run here.
"""
import argparse
import json
import os
import sys
import time

import col_dom
import deletion_order
import dom_check
import dom_pbp
import hs_instance


def build_ledger(inst, pairs, hood):
    pin_mask = 0
    events = []
    for t, tp in pairs:
        events.append(('pin', t, tp))
        pin_mask |= 1 << t
    groups = {}
    for p, h in enumerate(hood):
        groups.setdefault(h & ~pin_mask, []).append(p)
    for members in groups.values():
        if len(members) > 1:
            keeper = members[0]
            events.extend(('del', p, keeper) for p in members[1:])
    return events, groups


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--k', type=int, default=33, help='dictionary bound in the cardinality row K')
    ap.add_argument('--pbp-dir', default=None)
    ap.add_argument('--out', default=None)
    args = ap.parse_args()
    t0 = time.time()
    inst = hs_instance.build()
    hood = hs_instance.row_neighbourhoods(inst)
    pairs = col_dom.pairs(inst)
    ok_pairs, weak_rejected, empty_col, bad = 0, 0, 0, []
    for t, tp in pairs:
        step = dom_pbp.generate_col_dom_pbp(inst, t, tp)
        sig = step['sigma']
        r = dom_check.check_step(inst, args.k, t, tp, sig, step['script'], hood)
        if r['ok'] and r['autoproven'] == len(inst['rows']):
            ok_pairs += 1
        else:
            bad.append({'t': t, 'tp': tp, 'kind': 'full', 'r': r['failures']})
        w = dom_pbp.sigma_weak(t)
        rw = dom_check.check_step(inst, args.k, t, tp, w, dom_pbp.script(inst, t, tp, w), hood)
        nsep = inst['cols'][t].bit_count()
        if nsep == 0:
            # Sep(t) = empty: the weak witness charges no row and is vacuously legal
            empty_col += 1
            if not rw['ok']:
                bad.append({'t': t, 'tp': tp, 'kind': 'weak-empty', 'r': rw['failures']})
        elif (not rw['ok']) and rw['n_failures'] == nsep:
            weak_rejected += 1
        else:
            bad.append({'t': t, 'tp': tp, 'kind': 'weak', 'r': rw['failures']})
        if args.pbp_dir:
            os.makedirs(args.pbp_dir, exist_ok=True)
            name = 'dom_x%d_x%d.pbp' % (t, tp)
            with open(os.path.join(args.pbp_dir, name), 'w') as f:
                f.write(step['text'])
    events, groups = build_ledger(inst, pairs, hood)
    led = deletion_order.verify_ledger(inst, events, hood)
    rep = {'instance': {'rows': len(inst['rows']), 'columns': len(inst['cols']),
                        'partitions': inst['partitions'], 'L': inst['L']},
           'k': args.k, 'dominance_pairs': len(pairs), 'full_witness_ok': ok_pairs,
           'weak_witness_rejected': weak_rejected, 'empty_sep_columns': empty_col, 'ledger': led,
           'ledger_events': len(events), 'bad': bad[:10], 'sec': round(time.time() - t0, 1)}
    if args.out:
        with open(args.out, 'w') as f:
            json.dump(rep, f, indent=1)
    print('CUBE_REV_VERIPB_DOM pairs=%d full_ok=%d weak_rejected=%d empty_sep=%d ledger_ok=%s deletions=%d sec=%s'
          % (len(pairs), ok_pairs, weak_rejected, empty_col, led['ok'], led['deletions'], rep['sec']))
    ok = (len(pairs) > 0 and ok_pairs == len(pairs) and weak_rejected + empty_col == len(pairs)
          and led['ok'] and not bad)
    print('CUBE_REV_VERIPB_DOM_VERIFY_PASS' if ok else 'CUBE_REV_VERIPB_DOM_VERIFY_FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
