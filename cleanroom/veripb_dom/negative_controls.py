#!/usr/bin/env python3
"""Negative controls: every control must be rejected by dom_check / deletion_order.

A weak witness {x_t->0} only | B Sep(t) not subset Sep(tp) | C reversed ledger
order | D mutual deletion p<-q, q<-p | E deletion citing an already deleted row
| F unsound deletion Sep(p)\\Pins not subset Sep(q)\\Pins | G tiny semantic check.
"""
import itertools
import sys

import col_dom
import deletion_order
import dom_check
import dom_pbp
import hs_instance
import pb


def tiny_semantic():
    """rows: r0 = x_t + x_tp >= 1, r1 = x_tp + x_u >= 1, r2 = x_u >= 1; C = ~x_t >= 1."""
    db = [({(0, 1): 1, (1, 1): 1}, 1), ({(1, 1): 1, (2, 1): 1}, 1), ({(2, 1): 1}, 1)]
    c = ({(0, -1): 1}, 1)
    out = {}
    for name, sig in (('weak', {0: 0}), ('full', {0: 0, 1: 1})):
        bad = 0
        for vals in itertools.product((0, 1), repeat=3):
            a = dict(enumerate(vals))
            if not (all(pb.holds(d, a) for d in db) and not pb.holds(c, a)):
                continue
            b = dict(a)
            b.update(sig)
            if not (all(pb.holds(d, b) for d in db) and pb.holds(c, b)):
                bad += 1
        out[name] = bad
    return out


def main():
    inst = hs_instance.build()
    hood = hs_instance.row_neighbourhoods(inst)
    pairs = col_dom.pairs(inst)
    k = 33
    t, tp = next(p for p in pairs if inst['cols'][p[0]].bit_count() > 0)
    out, ok = [], True

    def rec(name, rejected, detail):
        nonlocal ok
        ok = ok and rejected
        out.append('%s %s %s' % (name, 'REJECTED' if rejected else 'NOT_REJECTED', detail))

    w = dom_pbp.sigma_weak(t)
    r = dom_check.check_step(inst, k, t, tp, w, dom_pbp.script(inst, t, tp, w), hood)
    rec('A_weak_witness', (not r['ok']) and r['n_failures'] == inst['cols'][t].bit_count(),
        'pair=(%d,%d) failures=%d |Sep(t)|=%d' % (t, tp, r['n_failures'], inst['cols'][t].bit_count()))
    u = next(j for j in range(len(inst['cols'])) if not col_dom.is_dominated(inst, t, j))
    s = dom_pbp.sigma_full(t, u)
    r = dom_check.check_step(inst, k, t, u, s, dom_pbp.script(inst, t, u, s), hood)
    rec('B_non_dominating_pair', not r['ok'], 'pair=(%d,%d) failures=%d' % (t, u, r['n_failures']))
    events = [('pin', a, b) for a, b in pairs]
    pin_mask = 0
    for a, _b in pairs:
        pin_mask |= 1 << a
    groups = {}
    for p, h in enumerate(hood):
        groups.setdefault(h & ~pin_mask, []).append(p)
    grp = max(groups.values(), key=len)
    led = deletion_order.verify_ledger(inst, [('del', grp[1], grp[0])] + events, hood)
    rec('C_reversed_order', not led['ok'], 'failures=%d' % led['n_failures'])
    cyc = events + [('del', grp[1], grp[0]), ('del', grp[0], grp[1])]
    led = deletion_order.verify_ledger(inst, cyc, hood)
    rec('D_mutual_deletion', not led['ok'], 'failures=%d' % led['n_failures'])
    led = deletion_order.verify_ledger(inst, events + [('del', grp[1], grp[0]), ('del', grp[2], grp[1])], hood)
    rec('E_deleted_justifier', not led['ok'], 'group=%s failures=%d' % (grp, led['n_failures']))
    p = grp[1]
    q = next(q for q in range(len(hood)) if ((hood[p] & ~pin_mask) & ~(hood[q] & ~pin_mask)) != 0)
    led = deletion_order.verify_ledger(inst, events + [('del', p, q)], hood)
    rec('F_unsound_deletion', not led['ok'], 'row %d by row %d failures=%d' % (p, q, led['n_failures']))
    sem = tiny_semantic()
    rec('G_tiny_semantic', sem['weak'] > 0 and sem['full'] == 0, str(sem))
    print('\n'.join(out))
    all_rej = ok and all(' REJECTED ' in l for l in out)
    print('CUBE_REV_VERIPB_DOM_NEGATIVE_CONTROLS_ALL_REJECTED' if all_rej
          else 'CUBE_REV_VERIPB_DOM_NEGATIVE_CONTROLS_FAIL')
    return 0 if all_rej else 1


if __name__ == '__main__':
    sys.exit(main())
