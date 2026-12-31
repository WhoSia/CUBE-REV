"""Acyclic deletion ledger: test dominance -> pinned x_t=0 -> pair deletion.

The ledger is a list of events in proof order (instance adjacencies in hood):
  ('pin', t, tp)   test dominance: derive D_t: x_t = 0 (requires Sep(t) subset Sep(tp)).
  ('del', p, q)    pair dominance deletion of row constraint C_p, justified by C_q.

Enforced rules
  R1 order    all 'pin' events complete before the first 'del' event;
  R2 sound    a 'del' needs q != p and Sep(p)\\Pins subset Sep(q)\\Pins, where
              Sep(p) = columns covering row p (after the pins x_t = 0, C_q implies C_p);
  R3 alive    q must not have been deleted by an earlier 'del';
  R4 acyclic  q must not be deleted by a later 'del': a justification chain must
              end in a keeper, so mutual deletion p<-q<-p is rejected.
"""
import col_dom


def verify_ledger(inst, events, hood=None):
    if hood is None:
        import hs_instance
        hood = hs_instance.row_neighbourhoods(inst)
    failures = []
    pins, pin_mask = [], 0
    first_del = None
    for i, ev in enumerate(events):
        if ev[0] == 'del' and first_del is None:
            first_del = i
        if ev[0] == 'pin':
            t, tp = ev[1], ev[2]
            if not col_dom.is_dominated(inst, t, tp):
                failures.append((i, 'pin: Sep(%d) not a strict subset of Sep(%d)' % (t, tp)))
            pins.append(t)
            pin_mask |= 1 << t
    if first_del is not None:
        for i, ev in enumerate(events[first_del:], first_del):
            if ev[0] == 'pin':
                failures.append((i, 'reversed order: pin after a pair deletion'))
    dels = [ev for ev in events if ev[0] == 'del']
    all_deleted = {ev[1] for ev in dels}
    deleted = set()
    for i, ev in enumerate(events):
        if ev[0] != 'del':
            continue
        p, q = ev[1], ev[2]
        if q == p:
            failures.append((i, 'self-justified deletion of row %d' % p))
        elif q in deleted:
            failures.append((i, 'cyclic deletion: justifier row %d already deleted' % q))
        elif q in all_deleted:
            failures.append((i, 'cyclic deletion: justifier row %d is deleted later' % q))
        elif ((hood[p] & ~pin_mask) & ~(hood[q] & ~pin_mask)) != 0:
            failures.append((i, 'unsound: Sep(%d)\\Pins not subset Sep(%d)\\Pins' % (p, q)))
        deleted.add(p)
    return {'ok': not failures, 'pins': len(pins), 'deletions': len(deleted),
            'n_failures': len(failures), 'failures': failures[:12]}
